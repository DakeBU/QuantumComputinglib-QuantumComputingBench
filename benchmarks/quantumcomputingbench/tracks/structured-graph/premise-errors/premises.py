"""Count omitted and unnecessary labels in the public graph pilot offline."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "paired-review"))
from study import encode, parse, pilot, require


def differences(item, choice):
    """Compare a validated response in source coordinates with whole alternatives."""
    kind = item["problem"]["response_type"]
    valid = item["reference"]["valid_choices"]
    chosen = set(choice)
    if kind == "order":
        # An incomplete order may still contradict every possible completion.
        compatible = any([x for x in order if x in chosen] == choice for order in valid)
        return dict(omitted=len(item["problem"]["choices"]) - len(choice),
                    order_conflict=not compatible)

    require(kind in ("set", "minimal_set"), "unsupported response type")
    targets = {frozenset(route) for route in valid}
    sizes = {len(route) for route in targets}
    require(len(sizes) == 1, "expected equally sized alternatives in this pilot")
    # For fixed target size, maximum overlap minimizes additions and removals
    # simultaneously. All tied routes have the same two counts.
    overlaps = [len(chosen & route) for route in targets]
    best = max(overlaps)
    size, = sizes
    return dict(omitted=size - best, unnecessary=len(choice) - best,
                tied_nearest=overlaps.count(best) > 1)


def summarize(kind, rows):
    observed = [r["difference"] for r in rows if r["difference"] is not None]
    other = "order_conflict" if kind == "order" else "unnecessary"
    cells = Counter((bool(d["omitted"]), bool(d[other])) for d in observed)
    counts = dict(assigned=len(rows), families=len({r["family"] for r in rows}),
                  missing=len(rows) - len(observed), correct=cells[False, False],
                  omitted_only=cells[True, False], both=cells[True, True],
                  omitted_labels=sum(d["omitted"] for d in observed))
    counts[other + "_only"] = cells[False, True]
    if kind != "order":
        counts.update(unnecessary_labels=sum(d["unnecessary"] for d in observed),
                      tied_nearest=sum(d["tied_nearest"] for d in observed))
    return counts


def families(rows):
    joint = defaultdict(list)
    for row in rows:
        joint[row["family"]].append(row["correct"])
    require(all(len(pair) == 2 for pair in joint.values()), "expected two members per family")
    completed = Counter(sum(pair) for pair in joint.values() if None not in pair)
    return dict(assigned=len(joint), incomplete=len(joint) - completed.total(),
                neither_correct=completed[0], one_correct=completed[1], both_correct=completed[2])


def report(reqs, items, lines):
    """Retain the pilot's exact grades and incomplete comparisons."""
    responses = []
    for line in lines:
        require(len(responses) < len(reqs), "too many submissions")
        responses.append(parse(line))
    scores = pilot.score(reqs, items, map(encode, responses))
    submitted = {r["id"]: r["choice"] for r in responses}
    records = {}
    for key, row in reqs.items():
        item = items[row["uid"]]
        correct = scores["outcomes"][key]
        delta = None
        if key in submitted:
            delta = differences(item, [row["labels"][x] for x in submitted[key]])
            exact = not (delta["omitted"] or delta.get("unnecessary") or delta.get("order_conflict"))
            require(exact == correct, "diagnosis disagrees with the pilot scorer")
        records[key] = dict(condition=row["condition"], family=item["family"], pair=item["pair"],
                            response_type=item["problem"]["response_type"], correct=correct,
                            difference=delta)

    # The pilot compares pairs. Only describe them as families for a one-to-one mapping.
    mapping = {(r["pair"], r["family"]) for r in records.values()}
    require(len(mapping) == len({p for p, _ in mapping}) == len({f for _, f in mapping}),
            "expected one pair per family")
    by_condition = {}
    for condition in pilot.CONDITIONS:
        rows = [r for r in records.values() if r["condition"] == condition]
        kinds = defaultdict(list)
        for row in rows:
            kinds[row["response_type"]].append(row)
        totals = scores["by_condition"][condition]
        by_condition[condition] = dict(
            assigned=totals["assigned"], correct=totals["correct"], missing=totals["missing"],
            families=families(rows),
            by_response_type={kind: summarize(kind, members) for kind, members in sorted(kinds.items())})
    return dict(schema="qcb.public_graph_label_errors.v1", scope="public_calibration_only",
                new_admissions=0, mathematical_review="ungraded", complete=scores["complete"],
                manifest_sha256=scores["manifest_sha256"], request_set_sha256=scores["request_set_sha256"],
                by_condition=by_condition, paired_family_counts=scores["paired_family_counts"],
                by_id=records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("responses", type=Path)
    parser.add_argument("--seed", type=int, default=20261228)
    args = parser.parse_args()
    try:
        groups, items = pilot.load()
        requests = pilot.requests(groups, items, args.seed)
        with args.responses.open(encoding="utf-8") as lines:
            result = report(requests, items, lines)
        print(json.dumps(dict(seed=args.seed, **result), indent=2))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
