"""Add reviewed public transfers to the historical intake without changing that intake."""
from collections import Counter
import argparse
import json

import cross_batch as base
from reconcile import HERE, PENDING, digest, read_json, require

REVIEW = "20872137e78c484bc557fb4a3b4c842dd44334c7220ecfba9faf3e76f82129ed"


def append_intake(original, packet):
    extra, links, review = packet["intake"], packet["comparisons"], packet["review"]
    require(digest(review) == REVIEW and review["human_approval"] is False
            and review["author"] != review["reviewer"] and review["verdict"] == "accept"
            and review["comparisons_digest"] == digest(links) and review["checked"] == len(links)
            and review["intake_digest"] == digest(extra) and extra["base_intake"] == digest(original),
            "unreviewed addition or wrong base")
    manifest = read_json(HERE.parent / "packages" / extra["package_id"] / "manifest.json")
    incoming = extra["non-lean"]
    require(digest(manifest) == extra["package_digest"] and manifest["split"] == PENDING
            and {v["id"]: v["digest"] for v in manifest["packets"].values()} == incoming,
            "package changed or incomplete")
    inboxes = original["inboxes"]
    require(all(not incoming.keys() & old.keys() for old in inboxes.values()),
            "existing proposal cannot be overwritten")
    merged = {**inboxes, "non-lean": {**inboxes["non-lean"], **incoming}}
    return {**original, "inboxes": merged, "commit": extra["commit"]}


def run(strict=False, verify_reserved=False):
    # First verify every parent group with its own original evidence and policy.
    result = base.run(verify_reserved=verify_reserved)
    packet = read_json(HERE / "diagonal_addition.json")
    updated = append_intake(read_json(HERE / "intake.json"), packet)
    index, extras, graph = base.inventory(base.workbook.load_history(), updated, strict)
    require(result["graph_snapshot_digest"] == graph, "snapshot changed between passes")
    for name, prior in result["index"].items():
        require(index[name] == {k: v for k, v in prior.items()
                                if k not in ("workbook_review", "related_handles")},
                "existing identity changed")
    fresh = index.keys() - result["index"].keys()
    require({index[n]["proposal_id"] for n in fresh} == packet["intake"]["non-lean"].keys()
            and all(index[n]["role"] == "candidate" and index[n]["split"] == PENDING for n in fresh),
            "supplement must contain exactly the new unassigned candidates")
    index.update(result["index"])
    groups = read_json(HERE / "transfers.json")
    require("diagonal" not in groups and all({r["source"], r["target"]} & fresh
            for r in packet["comparisons"]), "unexpected comparison scope")
    links = base.compare(index, {**groups, "diagonal": packet["comparisons"]})
    require([r for r in links if r["group"] != "diagonal"] == result["comparisons"],
            "parent comparisons changed")
    families = base.group_candidates(index)
    summary = dict(result["summary"], roles=dict(Counter(r["role"] for r in index.values())),
                   candidate_families=len(families), outside_review=extras,
                   candidate_splits=dict(Counter(r["split"] for r in index.values()
                                                 if r["role"] == "candidate")),
                   contacts=len(links), actions=dict(Counter(r["action"] for r in links)),
                   source_material=dict(Counter(r["material"] for r in links)))
    return dict(result, schema_version="qcb.public_transfer_supplement.v1",
                parent_intake_commit=result["intake_commit"], intake_commit=updated["commit"],
                supplement_digest=digest(packet), summary=summary, families=families,
                index=index, comparisons=links)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-complete", action="store_true")
    parser.add_argument("--verify-reserved", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--json", action="store_true")
    mode.add_argument("--focus")
    args = parser.parse_args()
    output = run(args.require_complete, args.verify_reserved)
    if args.focus is not None:
        output = base.focus(output, args.focus)
    elif not args.json:
        output = output["summary"]
    print(json.dumps(output, indent=2, ensure_ascii=False, sort_keys=True))
