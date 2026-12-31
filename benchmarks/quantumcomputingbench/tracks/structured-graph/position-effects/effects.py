"""Measure displayed slot use in an existing four-view option-order journal."""
import argparse
from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "option-order"))
import positions
from positions import LABELS, pilot, require, study


@dataclass(frozen=True)
class Profile:
    counts: tuple
    fixed: bool
    partly_fixed: bool
    nonuniform: bool


def profile(kind, choices):
    """One inclusion row for sets, one row per returned rank for orders."""
    require(len(choices) == 4 and all(len(set(c)) == len(c) and set(c) <= set(LABELS)
                                      for c in choices), "expected four valid responses")
    visible = {positions.canonical(kind, c) for c in choices}
    if kind == "order":
        require(all(len(c) == 4 for c in choices), "expected full orders")
        rows = zip(*choices, strict=True)
    else:
        rows = [[k for c in choices for k in c]]
    counts = tuple(tuple(row.count(k) for k in LABELS) for row in rows)
    fixed = len(visible) == 1
    return Profile(counts, fixed, not fixed and any(4 in row for row in counts),
                   any(len(set(row)) > 1 for row in counts))


def inspect_panel(kind, rows):
    """Keep the parent report's source comparison and availability rules."""
    category, same_positions = positions.panel(kind, rows)
    if category == "incomplete":
        return "incomplete", None
    choices = [a["response"]["choice"] for _, a, _ in rows]
    if kind == "order" and any(len(c) != 4 for c in choices):
        return "short_order", None
    result = profile(kind, choices)
    invariant = category in ("invariant_correct", "invariant_wrong")
    require(not invariant or not result.nonuniform, "invariant source lost display balance")
    require(same_positions == (result.fixed and not invariant), "display comparison drift")
    return "eligible", (result, invariant)


def summarize(panels):
    """Count within-panel patterns before pooling the displayed slots."""
    totals = dict(eligible=len(panels), views=4 * len(panels),
                  invariant_source=sum(inv for _, inv in panels),
                  fixed_changed_source=sum(p.fixed and not inv for p, inv in panels),
                  partly_fixed=sum(p.partly_fixed for p, _ in panels),
                  nonuniform=sum(p.nonuniform for p, _ in panels))
    if not panels:
        return dict(totals, counts=None, centered=None)
    counts = [[sum(column) for column in zip(*rows, strict=True)]
              for rows in zip(*(p.counts for p, _ in panels), strict=True)]
    centered = [[4 * x - sum(row) for x in row] for row in counts]
    return dict(totals, counts=counts, centered=centered)


def report(config, journal, assignment_sha256):
    groups, items = pilot.load()
    reqs = positions.assignment(config, groups, items)
    require(assignment_sha256 == study.digest(sorted(reqs)), "assignment mismatch")
    attempts, scores = study.collect(reqs, items, journal, config)
    conditions = pilot.CONDITIONS
    rows = {(u, c): [] for u in items for c in conditions}
    for key, view in reqs.items():
        rows[view["uid"], view["condition"]].append(
            (view["labels"], attempts[key], scores["outcomes"][key]))

    kinds = {uid: item["problem"]["response_type"] for uid, item in items.items()}
    result = {c: {} for c in conditions}
    for kind in sorted(set(kinds.values())):
        uids = [u for u in items if kinds[u] == kind]
        eligible = {c: {} for c in conditions}
        for c in conditions:
            status = Counter()
            for uid in uids:
                reason, panel = inspect_panel(kind, rows[uid, c])
                status[reason] += 1
                if panel is not None:
                    eligible[c][uid] = panel
            invalid = sum(any(a["status"] == "invalid" for _, a, _ in rows[u, c]) for u in uids)
            result[c][kind] = dict(assigned_panels=len(uids), incomplete=status["incomplete"],
                                   panels_with_invalid=invalid, short_order=status["short_order"],
                                   available=summarize(list(eligible[c].values())))
        common = [u for u in uids if all(u in eligible[c] for c in conditions)]
        for c in conditions:
            result[c][kind]["matched"] = summarize([eligible[c][u] for u in common])
    return dict(scope="public calibration only", new_admissions=0, assigned=len(reqs),
                assignment_sha256=assignment_sha256, by_condition=result,
                attempt_status=study.telemetry(list(attempts.values()))["status"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("journal", type=Path)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--assignment-sha256", required=True)
    args = parser.parse_args()
    try:
        config = study.parse(args.config.read_text(encoding="utf-8"))
        print(json.dumps(report(config, args.journal, args.assignment_sha256), indent=2))
    except Exception:
        sys.exit("Slot analysis failed. Check the assignment, configuration and journal.")


if __name__ == "__main__":
    main()
