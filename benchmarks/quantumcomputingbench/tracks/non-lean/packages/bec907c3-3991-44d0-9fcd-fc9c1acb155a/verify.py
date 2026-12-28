"""Verify this reviewed batch and export separate public questions and operator keys."""
from __future__ import annotations

import argparse
from collections import Counter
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

REVIEWED = "3df337f0fa55e4759369b7c6607710565c2e5de4f122969573af847dfbec15c1"
PUBLIC = ("assumptions", "conventions", "question")


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def sources(manifest, graph):
    check(digest(graph) == manifest["graph_hash"] and
          graph["commit"] == manifest["graph_source_commit"] and
          graph["snapshot_id"] == manifest["snapshot_id"], "graph or source epoch mismatch")
    nodes = {n["id"]: n for n in graph["nodes"]}
    edges = {e["id"]: e for e in graph["edges"]}
    cache = {}
    for card in manifest["source_cards"].values():
        node = nodes[card["node_id"]]
        edge = card["relation"]
        check(edge == edges[edge["id"]] and edge["target"] == node["id"]
              and edge["type"] == "module-declares-leaf", "wrong ownership edge")
        path = node["source"]
        check(card["source"] == path and node["line"] == card["line"]
              and card["source_commit"] == graph["commit"], "wrong declaration locator")
        if path not in cache:
            data = subprocess.check_output(["git", "show", graph["commit"] + ":" + path], cwd=ROOT)
            cache[path] = sha256(data).hexdigest(), data.decode("utf-8").splitlines()
        file_hash, lines = cache[path]
        check(file_hash == card["sha256"] and node["label"] in lines[node["line"]-1],
              "source bytes or declaration line differ")


def verify_items(manifest, items):
    check(set(items) == set(manifest["packets"]), "incomplete proposal batch")
    cards = manifest["source_cards"]
    evidence = {key: {} for key in manifest["reviewed_digests"]}
    for slot, row in items.items():
        binding = manifest["packets"][slot]
        group = manifest["groups"][slot[0]]
        uid = binding["id"]
        contract = row["proposed_contract"]
        check(row["proposal_id"] == uid and row["core_id"] == "candidate:" + uid
              and row["package_id"] == HERE.name and row["slot"] == slot
              and row["admission"] == "candidate_not_counted" and row["dedup_review_required"] is True
              and row["track"] == "non-lean" and row["exposure"] == "public_proposal_only",
              "proposal identity or admission differs")
        check(all(group[k] == row[k] == contract[k] for k in ("family", "split"))
              and row["snapshot_id"] == contract["graph_version"] == manifest["snapshot_id"],
              "family, split or snapshot differs")
        check(core_contract(contract) == contract and digest(contract) == row["contract_hash"],
              "contract differs")
        packet = {k: row[k] for k in ("proposed_contract", "reference", "step_nodes")}
        review = row["review"]
        check(digest(packet) == row["item_digest"] == review["item_digest"], "item changed")
        question = {k: contract[k] for k in PUBLIC}
        key = row["reference"]
        check(digest(question) == review["question_digest"] and digest(key) == review["author_key_digest"]
              and review["human_approval"] is False and review["comparison"]["verdict"] == "accept",
              "review scope or verdict differs")
        refs = contract["source_refs"]
        check(row["source_nodes"] == contract["target_nodes"] + contract["supporting_nodes"]
              == [r["node_id"] for r in refs], "source set differs")
        aliases = group["step_source_aliases"]
        check(len(key["steps"]) == len(row["step_nodes"]) > 0, "missing rubric step")
        for step, ids in zip(key["steps"], row["step_nodes"]):
            check(step["derivation"].strip() and step["criterion"].strip() and ids and
                  ids == [cards[aliases.get(k, k)]["node_id"] for k in step["source_keys"]]
                  and set(ids) <= set(row["source_nodes"]), "unbound derivation or rubric")
        check(digest(row) == binding["digest"], "reviewed proposal changed")
        evidence["questions"][slot] = question
        evidence["author_key"][slot] = key
        evidence["reconstructions"][slot] = review["reconstruction"]
        evidence["source_checks"][slot] = review["source_checks"]
        evidence["comparisons"][slot] = review["comparison"]
    check({k: digest(v) for k, v in evidence.items()} == manifest["reviewed_digests"],
          "review inputs changed")


def load():
    manifest = read_json(HERE / "manifest.json")
    check(digest(manifest) == REVIEWED and manifest["package_id"] == HERE.name, "manifest changed")
    catalog = load_history()["catalog"]
    check(catalog["catalog_hash"] == manifest["catalog_hash"]
          and catalog["snapshot_id"] == manifest["snapshot_id"], "catalog drift")
    sources(manifest, read_json(BENCH / "manifests/release-v3/snapshot.json"))
    proposals = []
    for track in ("non-lean", "lean"):
        for path in sorted((BENCH / "tracks" / track / "proposals").glob("*.json")):
            row = read_json(path)
            check(row["proposal_id"] == path.stem and row["track"] == track, "proposal path mismatch")
            proposals.append(row)
    counts = validate_proposals(catalog, proposals)
    by_id = {p["proposal_id"]: p for p in proposals}
    items = {s: by_id[b["id"]] for s, b in manifest["packets"].items()}
    verify_items(manifest, items)
    cores = {p["core_id"]: p for p in catalog["cores"]}
    prior = {(p.get("slot"), p.get("item_digest")) for p in proposals
             if p.get("track") == "non-lean" and p.get("package_id") != HERE.name}
    pilot = read_json(BENCH / "tracks/structured-graph/manifest.json")
    for group in manifest["groups"].values():
        for cid, binding in group["shared_core_neighbors"].items():
            check(all(cores[cid][k] == v for k, v in binding.items()), "related core drift")
        for slot, value in group["public_workbook_neighbors"].items():
            check((slot, value) in prior, "workbook comparison drift")
        for slot, value in group["graph_pilot_neighbors"].items():
            check(pilot["packets"][slot]["digest"] == value, "pilot comparison drift")
    return items, counts


def export(items, out):
    """Use only the question projection for respondents. Keep operator files split-specific."""
    out.mkdir(parents=True, exist_ok=False)
    for split in sorted({p["split"] for p in items.values()}):
        folder = out / split
        folder.mkdir()
        with (folder / "questions.jsonl").open("x", encoding="utf-8", newline="\n") as questions, \
                (folder / "operator.jsonl").open("x", encoding="utf-8", newline="\n") as operators:
            for row in items.values():
                if row["split"] != split:
                    continue
                task_id = digest([REVIEWED, row["proposal_id"]])
                prompt = {k: row["proposed_contract"][k] for k in PUBLIC}
                operator = {k: row[k] for k in ("proposal_id", "slot", "split", "item_digest",
                                                 "reference", "step_nodes", "review")}
                operator["sources"] = row["proposed_contract"]["source_refs"]
                questions.write(json.dumps(dict(id=task_id, **prompt), ensure_ascii=False) + "\n")
                operators.write(json.dumps(dict(id=task_id, **operator), ensure_ascii=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", type=Path)
    args = parser.parse_args()
    batch, counts = load()
    if args.export:
        export(batch, args.export)
    print(json.dumps(dict(total_inbox=counts, reviewed_questions=len(batch),
                          by_proposed_split=Counter(i["split"] for i in batch.values()),
                          distinct_source_nodes=len({s for i in batch.values() for s in i["source_nodes"]}),
                          approved_for_training=False, human_review=False)))
