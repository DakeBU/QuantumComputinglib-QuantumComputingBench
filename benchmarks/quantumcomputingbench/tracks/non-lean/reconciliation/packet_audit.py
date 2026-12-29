"""Verify reviewed two-step proposal packages with pending split reconciliation."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[2]
ROOT = BENCH.parents[1]
sys.path.insert(0, str(BENCH / "src"))
from qcb_core import digest, read_json
from qcb_curriculum import core_contract, validate_proposals
from qcb_runtime_inputs import load_history

PUBLIC = ("assumptions", "conventions", "question")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def source_check(m, graph):
    require(m["graph_hash"] == digest(graph) and graph["commit"] == m["graph_source_commit"]
            and graph["snapshot_id"] == m["snapshot_id"], "frozen graph changed")
    nodes = {n["id"]: n for n in graph["nodes"]}
    edges = {e["id"]: e for e in graph["edges"]}
    frozen, current = {}, {}
    for card in m["source_cards"].values():
        n, e = nodes[card["node_id"]], card["relation"]
        path = card["source"]
        require(path == n["source"] and n["line"] == card["line"] and e == edges[e["id"]]
                and e["type"] == "module-declares-leaf" and e["target"] == n["id"]
                and card["source_commit"] == graph["commit"], "incorrect source or ownership")
        if path not in frozen:
            for store, rev in ((frozen, graph["commit"]), (current, m["base_commit"])):
                store[path] = subprocess.check_output(["git", "show", rev+":"+path], cwd=ROOT)
        source = frozen[path]
        lines = source.splitlines(keepends=True)
        span = b"".join(lines[card["line"]-1:card["end_line"]])
        require(sha256(source).hexdigest() == card["sha256"] and span
                and n["label"].encode() in span.splitlines()[0]
                and sha256(span).hexdigest() == card["span_sha256"] and current[path].count(span) == 1,
                "declaration span drift")


def prompts(rows):
    return {slot: {key: row["proposed_contract"][key] for key in PUBLIC}
            for slot, row in rows.items()}


def verify(m, rows, package, pin):
    require(digest(m) == pin and m["package_id"] == package.name, "unreviewed manifest")
    require(rows.keys() == m["packets"].keys(), "partial batch")
    cards = m["source_cards"]
    refs = {c["node_id"]: {k: v for k, v in c.items() if k not in ("end_line", "span_sha256", "relation")}
            for c in cards.values()}
    work = dict(questions=prompts(rows), author_key={}, solutions={}, reviews={})
    for slot, row in rows.items():
        packet = m["packets"][slot]
        c, key, review = row["proposed_contract"], row["reference"], row["review"]
        require(row["proposal_id"] == packet["id"] and row["slot"] == slot
                and row["core_id"] == "candidate:"+packet["id"] and row["package_id"] == package.name
                and row["admission"] == "candidate_not_counted" and row["dedup_review_required"] is True
                and row["split"] == c["split"] == m["split"] == "unassigned_pending_reconciliation"
                and row["family"] == c["family"] == m["family"]
                and row["exposure"] == "public_proposal_only" and review["human_approval"] is False
                and review["comparison"]["verdict"] == "accept", "candidate disposition")
        require(row["author"] not in m["reviewer_scope"].values()
                and review["reconstruction"].strip()
                and all(review["comparison"][field].strip() for field in
                        ("reasoning", "rubric", "overlap", "uncertainty"))
                and all(review["source_checks"][field].strip() for field in
                        ("source_relationship", "scope")), "incomplete independent review")
        require(c == core_contract(c) and c["graph_version"] == row["snapshot_id"] == m["snapshot_id"]
                and row["base_commit"] == m["base_commit"] and digest(c) == row["contract_hash"],
                "contract drift")
        require(c["target_nodes"] + c["supporting_nodes"] == row["source_nodes"]
                and c["source_refs"] == [refs[n] for n in row["source_nodes"]], "source list drift")
        require(len(row["step_nodes"]) == len(key["steps"]) == 2, "rubric length")
        for step, nodes in zip(key["steps"], row["step_nodes"]):
            require(nodes and nodes == [cards[k]["node_id"] for k in step["source_keys"]]
                    and set(nodes) <= set(row["source_nodes"]) and step["criterion"].strip()
                    and step["derivation"].strip(), "rubric or source mismatch")
        payload = {k: row[k] for k in ("proposed_contract", "reference", "step_nodes")}
        require(digest(payload) == row["item_digest"] == review["item_digest"]
                and digest(work["questions"][slot]) == review["question_digest"]
                and digest(key) == review["author_key_digest"] and digest(row) == packet["digest"],
                "answer, review or packet drift")
        work["author_key"][slot] = key
        work["solutions"][slot] = review["reconstruction"]
        work["reviews"][slot] = {k: review[k] for k in ("source_checks", "comparison")}
    require({k: digest(v) for k, v in work.items()} == m["reviewed_digests"], "review batch drift")


def read(package, pin):
    m = read_json(package / "manifest.json")
    require(digest(m) == pin and package.name == m["package_id"], "manifest drift")
    roles = m["reviewer_scope"]
    require(roles["question_first"] and roles["key_comparison"]
            and roles["question_first"] != roles["key_comparison"], "missing role separation")
    catalog = load_history()["catalog"]
    require(catalog["catalog_hash"] == m["catalog_hash"] and catalog["snapshot_id"] == m["snapshot_id"],
            "catalog drift")
    source_check(m, read_json(BENCH / "manifests/release-v3/snapshot.json"))
    inbox = {}
    for track in ("lean", "non-lean"):
        for path in (BENCH / "tracks" / track / "proposals").glob("*.json"):
            row = read_json(path)
            require(row["track"] == track and row["proposal_id"] == path.stem
                    and path.stem not in inbox, "duplicate or misplaced proposal")
            inbox[path.stem] = row
    result = validate_proposals(catalog, list(inbox.values()))
    cores = {c["core_id"]: c for c in catalog["cores"]}
    for cid, evidence in m["core_neighbors"].items():
        require(evidence.items() <= cores[cid].items(), "neighboring core changed")
    for uid, evidence in m["proposal_neighbors"].items():
        require(digest(inbox[uid]) == evidence["proposal_digest"]
                and all(inbox[uid][k] == evidence[k] for k in ("split", "family", "item_digest")),
                "related proposal changed")
    batch = [r for r in inbox.values() if r.get("package_id") == package.name]
    rows = {r["slot"]: r for r in batch}
    require(len(rows) == len(batch), "duplicate slot")
    verify(m, rows, package, pin)
    return m, rows, result


def export(out, rows, pin):
    out.mkdir(parents=True, exist_ok=False)
    with (out / "questions.jsonl").open("x", encoding="utf-8") as f:
        for slot, prompt in sorted(prompts(rows).items()):
            key = digest([pin, rows[slot]["proposal_id"]])
            f.write(json.dumps(dict(id=key, **prompt), ensure_ascii=False)+"\n")


def run(package, pin, description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--export", type=Path)
    args = parser.parse_args()
    manifest, batch, summary = read(package, pin)
    if args.export:
        export(args.export, batch, pin)
    print(json.dumps(dict(summary, public_questions=len(batch), human_approval=False,
                          distinct_declarations=len(manifest["source_cards"]))))
