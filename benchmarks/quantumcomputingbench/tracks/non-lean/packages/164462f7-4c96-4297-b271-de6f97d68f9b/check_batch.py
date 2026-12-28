"""Audit public test candidates and export just the mathematical inputs to solvers."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[3]
ROOT = BENCH.parents[1]
sys.path.insert(0, str(BENCH / "src"))
from qcb_core import digest, read_json
from qcb_curriculum import core_contract, validate_proposals
from qcb_runtime_inputs import load_history

PIN = "eca7ecdda69ab4d699a637062d8c7da1d463fd9c800e094ac0ccd133a1202f3d"
FIELDS = ("assumptions", "conventions", "question")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read():
    manifest = read_json(HERE / "manifest.json")
    require(digest(manifest) == PIN and manifest["package_id"] == HERE.name, "stale manifest")
    catalog = load_history()["catalog"]
    graph = read_json(BENCH / "manifests/release-v3/snapshot.json")
    require(digest(graph) == manifest["graph_hash"] and catalog["catalog_hash"] == manifest["catalog_hash"]
            and catalog["snapshot_id"] == graph["snapshot_id"] == manifest["snapshot_id"]
            and graph["commit"] == manifest["graph_source_commit"], "edition mismatch")
    nodes = {n["id"]: n for n in graph["nodes"]}
    edges = {e["id"]: e for e in graph["edges"]}
    frozen = {}
    # Inclusive end lines, inspected for this graph commit only. Include the
    # complete definition or the theorem statement through the proof opener.
    ends = dict(assignment=38, block=49, entry=63, ry=20, add=30, compile=212,
                eval=266, rycount=375, cxcount=391, distance=65, contract=42,
                slice=21, chain=26, word=31, gram=23, sum=28)
    require(ends.keys() == manifest["source_cards"].keys(), "unexpected declaration set")
    authoring = {}
    for name, card in manifest["source_cards"].items():
        node = nodes[card["node_id"]]
        edge = edges[card["relation"]["id"]]
        path = card["source"]
        if path not in frozen:
            frozen[path] = subprocess.check_output(["git", "show", graph["commit"]+":"+path], cwd=ROOT)
            authoring[path] = subprocess.check_output(
                ["git", "show", manifest["base_commit"]+":"+path], cwd=ROOT)
        span = b"".join(frozen[path].splitlines(keepends=True)[card["line"]-1:ends[name]])
        require(span and authoring[path].count(span) == 1, "declaration text changed at authoring base")
        require(edge == card["relation"] and edge["type"] == "module-declares-leaf"
                and edge["target"] == node["id"] and graph["commit"] == card["source_commit"]
                and path == node["source"] and node["line"] == card["line"]
                and node["label"] in frozen[path].decode().splitlines()[card["line"]-1]
                and sha256(frozen[path]).hexdigest() == card["sha256"], "source mismatch")
    all_rows = []
    for track in ("lean", "non-lean"):
        for path in (BENCH / "tracks" / track / "proposals").glob("*.json"):
            row = read_json(path)
            require(row["proposal_id"] == path.stem and row["track"] == track, "proposal path")
            all_rows.append(row)
    counts = validate_proposals(catalog, all_rows)
    cores = {c["core_id"]: c for c in catalog["cores"]}
    pilot = read_json(BENCH / "tracks/structured-graph/manifest.json")["packets"]
    # Some prior batches share slot names. Compare both slot and digest.
    neighbors = {(r.get("slot"), r.get("item_digest")) for r in all_rows
                 if r["track"] == "non-lean" and r.get("package_id") != HERE.name}
    for group in manifest["groups"].values():
        require(set(group["public_workbook_neighbors"].items()) <= neighbors, "related draft changed")
        for cid, facts in group["shared_core_neighbors"].items():
            require(facts.items() <= cores[cid].items(), "related core changed")
        for name, value in group["graph_pilot_neighbors"].items():
            require(pilot[name]["digest"] == value, "pilot changed")
    own = [r for r in all_rows if r.get("package_id") == HERE.name]
    rows = {r["slot"]: r for r in own}
    require(len(own) == len(rows), "repeated slot")
    verify(manifest, rows)
    return manifest, rows, counts


def verify(manifest, rows):
    require(rows.keys() == manifest["packets"].keys(), "incomplete batch")
    inputs = {k: {} for k in manifest["reviewed_digests"]}
    for slot, row in rows.items():
        ref = manifest["packets"][slot]
        group = manifest["groups"][slot[0]]
        contract, key, review = row["proposed_contract"], row["reference"], row["review"]
        require(row["proposal_id"] == ref["id"] and row["core_id"] == "candidate:"+ref["id"]
                and row["family"] == contract["family"] == group["family"]
                and row["split"] == contract["split"] == group["split"] == "test_public"
                and row["exposure"] == "public_proposal_only" and row["admission"] == "candidate_not_counted"
                and row["dedup_review_required"] is True and review["human_approval"] is False
                and review["comparison"]["verdict"] == "accept", "changed disposition")
        require(core_contract(contract) == contract and digest(contract) == row["contract_hash"]
                and contract["graph_version"] == row["snapshot_id"] == manifest["snapshot_id"],
                "contract changed")
        cards = manifest["source_cards"]
        require(contract["target_nodes"]+contract["supporting_nodes"] == row["source_nodes"]
                == [s["node_id"] for s in contract["source_refs"]], "source list")
        require(len(row["step_nodes"]) == len(key["steps"]) == 2, "missing rubric")
        for step, ids in zip(key["steps"], row["step_nodes"]):
            require(ids and ids == [cards[k]["node_id"] for k in step["source_keys"]]
                    and set(ids) <= set(row["source_nodes"]) and step["criterion"].strip()
                    and step["derivation"].strip(), "step evidence")
        prompt = {k: contract[k] for k in FIELDS}
        payload = {k: row[k] for k in ("proposed_contract", "reference", "step_nodes")}
        require(digest(row) == ref["digest"] and digest(payload) == row["item_digest"] == review["item_digest"]
                and digest(prompt) == review["question_digest"] and digest(key) == review["author_key_digest"],
                "unreviewed packet")
        for kind, value in (("questions", prompt), ("author_key", key), ("reconstructions", review["reconstruction"]),
                            ("source_checks", review["source_checks"]), ("comparisons", review["comparison"])):
            inputs[kind][slot] = value
    require({k: digest(v) for k, v in inputs.items()} == manifest["reviewed_digests"], "review drift")


def export(out, rows):
    out.mkdir(parents=True, exist_ok=False)
    with (out / "questions.jsonl").open("x", encoding="utf8") as prompts, \
            (out / "operator.jsonl").open("x", encoding="utf8") as keys:
        for slot, row in sorted(rows.items()):
            task = digest([PIN, row["proposal_id"]])
            prompts.write(json.dumps(dict(id=task, **{k: row["proposed_contract"][k] for k in FIELDS}),
                                     ensure_ascii=False) + "\n")
            keys.write(json.dumps(dict(id=task, slot=slot, record=row), ensure_ascii=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", type=Path)
    args = parser.parse_args()
    manifest, rows, counts = read()
    if args.export:
        export(args.export, rows)
    print(json.dumps(dict(inbox=counts, public_test_candidates=len(rows),
                          distinct_sources=len({n for row in rows.values() for n in row["source_nodes"]}),
                          approved_for_training=False)))
