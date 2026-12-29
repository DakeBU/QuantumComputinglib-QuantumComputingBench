"""Maintainer-only cumulative public review through the parity exercises."""
import argparse
from collections import Counter
import json

from check_parity import HERE, PIN
from packet_audit import read
import supplement
from supplement import base, digest, read_json, require

REVIEW = "985e64689dec10766625a7b31beb53420c417ce7501dc209bed4fcd5a89e7fb7"


def binding(packet, parent):
    links, review = packet["comparisons"], packet["review"]
    require(digest(review) == REVIEW and review["author"] != review["reviewer"]
            and review["human_approval"] is False and review["verdict"] == "accept"
            and review["manifest"] == PIN and review["parent"] == digest(parent)
            and review["checked"] == len(links) and review["transfers"] == digest(links),
            "exposure review changed")
    return links


def audit(strict=False, verify_reserved=False):
    report = supplement.run(verify_reserved=verify_reserved)
    diagonal = read_json(base.HERE / "diagonal_addition.json")
    parent = supplement.append_intake(read_json(base.HERE / "intake.json"), diagonal)
    links = binding(read_json(HERE / "exposure.json"), parent)
    manifest, records, _ = read(HERE, PIN)
    index = dict(report["index"])
    extras = set(report["summary"]["outside_review"])
    existing = {r["proposal_id"] for r in index.values() if "proposal_id" in r}
    added = set()
    for slot, row in records.items():
        uid = row["proposal_id"]
        name = manifest["package_id"][:8]+"/"+slot
        key = "non-lean/"+uid
        require(key in extras and uid not in existing and name not in index, "wrong intake")
        extras.remove(key)
        added.add(name)
        index[name] = dict(role="candidate", proposal_id=uid, **{k: row[k] for k in base.FIELDS})

    require(not strict or not extras, "outside reviewed intake " + repr(sorted(extras)))
    require(all({c["source"], c["target"]} & added for c in links), "unrelated comparison")
    groups = read_json(base.HERE / "transfers.json")
    require(not groups.keys() & {"diagonal", "parity"}, "duplicate comparison group")
    groups.update(diagonal=diagonal["comparisons"], parity=links)
    contacts = base.compare(index, groups)
    require([c for c in contacts if c["group"] != "parity"] == report["comparisons"],
            "parent transfers changed")
    families = base.group_candidates(index)
    summary = dict(report["summary"], outside_review=sorted(extras), contacts=len(contacts),
                   candidate_families=len(families), roles=dict(Counter(r["role"] for r in index.values())),
                   candidate_splits=dict(Counter(r["split"] for r in index.values()
                                                 if r["role"] == "candidate")),
                   actions=dict(Counter(c["action"] for c in contacts)),
                   source_material=dict(Counter(c["material"] for c in contacts)))
    # The new input is content-bound by manifest, without a self-referential commit.
    prior_commit = report.pop("intake_commit")
    return dict(report, schema_version="qcb.public_parity_review.v1",
                prior_intake_commit=prior_commit, parity_manifest_digest=PIN,
                exposure_review_digest=REVIEW, summary=summary, families=families,
                index=index, comparisons=contacts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-complete", action="store_true")
    parser.add_argument("--verify-reserved", action="store_true")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true")
    output.add_argument("--focus")
    args = parser.parse_args()
    result = audit(args.require_complete, args.verify_reserved)
    if args.focus is not None:
        result = base.focus(result, args.focus)
    elif not args.json:
        result = result["summary"]
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
