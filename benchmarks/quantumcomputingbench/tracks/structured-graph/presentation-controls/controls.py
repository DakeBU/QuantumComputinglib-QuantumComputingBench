"""Offline card-order and serialized-length controls for the public graph pilot."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "paired-review"))
import study
from study import digest, pilot, require

ORDERS = ("original", "reversed")
WITH_CARDS = ("flat", "neutral", "structured")
ARMS = ("question", *(f"{kind}_{order}" for order in ORDERS for kind in WITH_CARDS))
# Left is the baseline. Each comparison uses the same ten proposals on both sides.
CONTRASTS = tuple(
    (a, b)
    for order in ORDERS
    for a, b in (("question", f"flat_{order}"),
                 (f"flat_{order}", f"structured_{order}"),
                 (f"flat_{order}", f"neutral_{order}"),
                 (f"neutral_{order}", f"structured_{order}"))
) + tuple((f"{kind}_original", f"{kind}_reversed") for kind in WITH_CARDS)


def size(prompt):
    return len(study.encode(prompt).encode("utf-8"))


def presentations(base):
    """Preserve every displayed option and every card ID, even on reversal."""
    by_task = {(r["uid"], r["condition"]): r for r in base.values()}
    for (uid, kind), row in by_task.items():
        if kind == "question":
            yield dict(row, card_order="none", arm="question")
            continue
        if kind != "flat":
            continue
        flat = row["prompt"]
        structured = by_task[uid, "structured"]["prompt"]
        require({**flat, "relations": structured["relations"]} == structured
                and len(flat["cards"]) >= 2, "expected matched pilot cards")
        gap = size(structured) - size(dict(flat, padding=""))
        require(gap > 0, "insufficient room for neutral metadata")
        neutral = dict(flat, padding=(" ." * ((gap + 1) // 2))[:gap])
        require(size(neutral) == size(structured), "padding length mismatch")
        for condition, prompt in zip(WITH_CARDS, (flat, neutral, structured), strict=True):
            for order in ORDERS:
                cards = prompt["cards"] if order == "original" else prompt["cards"][::-1]
                yield dict(row, condition=condition, card_order=order,
                           arm=f"{condition}_{order}", prompt=dict(prompt, cards=cards))


def assignment(config, groups, items):
    # Bind the reviewed pilot, configuration, response protocol and both parent scripts.
    parent, base, files = study.assignment(config, groups, items)
    ordered = sorted(presentations(base), key=lambda r: digest([parent, r["uid"], r["arm"]]))
    require(len(ordered) == 70 and len({(r["uid"], r["arm"]) for r in ordered}) == 70,
            "expected seven presentations of each pilot question")
    plan = dict(schema="qcb.graph_presentation_controls.v1", scope="public_calibration_only",
                config=study.parse(files["plan.json"])["config"], parent_plan_sha256=parent,
                manifest_sha256=pilot.REVIEWED, controls_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                fresh_sessions=True, tools=False, repetitions=1, arms=ARMS, contrasts=CONTRASTS,
                padding="repeat space and dot, truncate to compact UTF-8 byte target",
                ordered_rows_sha256=hashlib.sha256(study.jsonl(ordered)).hexdigest())
    plan_id = digest(plan)
    reqs = {digest([plan_id, r["uid"], r["arm"]]): r for r in ordered}
    operator = []
    for pos, (key, r) in enumerate(reqs.items(), 1):
        item = items[r["uid"]]
        operator.append(dict(id=key, position=pos, proposal=r["uid"], pair=item["pair"],
                             family=item["family"], split=item["split"], condition=r["condition"],
                             card_order=r["card_order"], displayed_to_source=r["labels"],
                             prompt_utf8_bytes=size(r["prompt"])))
    return plan_id, reqs, {
        "plan.json": study.jsonl([dict(plan, plan_sha256=plan_id)]),
        "requests.jsonl": study.jsonl(dict(id=k, prompt=r["prompt"]) for k, r in reqs.items()),
        "operator.jsonl": study.jsonl(operator),
    }


def paired_counts(left, right):
    """Count complete families. Bound the full net gain over all missing values."""
    counts = dict(win=0, loss=0, tie=0, incomplete=0)
    low = high = 0
    for pair in left:
        a, b = left[pair], right[pair]
        if None in a or None in b:
            counts["incomplete"] += 1
        else:
            delta = int(all(b)) - int(all(a))
            counts[{-1: "loss", 0: "tie", 1: "win"}[delta]] += 1
        # Conjunction can pass iff no failure is known, must pass iff all are true.
        low += int(all(b)) - int(False not in a)
        high += int(False not in b) - int(all(a))
    return dict(counts, net_win_bounds=[low, high])


def summarize(index, items, outcomes):
    joint, by_arm = {}, {}
    for arm, tasks in index.items():
        cells = {i["pair"]: [] for i in items.values()}
        for uid, key in tasks.items():
            cells[items[uid]["pair"]].append(outcomes.get(key))
        joint[arm] = cells
        values = [v for pair in cells.values() for v in pair]
        by_arm[arm] = dict(assigned=len(values), passed=values.count(True), failed=values.count(False),
                           missing=values.count(None), pairs=len(cells), both_passed=sum(map(all, cells.values())),
                           incomplete_pairs=sum(None in pair for pair in cells.values()))
    comparisons = {f"{b}_vs_{a}": paired_counts(joint[a], joint[b]) for a, b in CONTRASTS}
    return dict(by_condition=by_arm, paired_family_counts=comparisons)


def token_matches(left, right, attempts):
    """Compare reported input usage, independently of the response or review."""
    deltas = {}
    for uid, key in left.items():
        a, b = attempts[key]["input_tokens"], attempts[right[uid]]["input_tokens"]
        deltas[uid] = None if None in (a, b) else b - a
    equal = sum(v == 0 for v in deltas.values())
    unknown = sum(v is None for v in deltas.values())
    different = len(deltas) - equal - unknown
    return dict(equal=equal, different=different, unknown=unknown,
                all_equal=False if different else None if unknown else True,
                delta_by_proposal=deltas)


def report(plan_id, config, reqs, items, attempts, choices, reviews):
    index = {arm: {} for arm in ARMS}
    records = {}
    for key, row in reqs.items():
        index[row["arm"]][row["uid"]] = key
        a, review = attempts[key], reviews.get(key)
        records[key] = dict(condition=row["condition"], card_order=row["card_order"],
                            proposal=row["uid"], pair=items[row["uid"]]["pair"], status=a["status"],
                            **{f: a[f] for f in study.USAGE}, choice_correct=choices["outcomes"][key],
                            criteria_met=review["criteria_met"] if review else None,
                            review_sha256=digest(review) if review else None,
                            response_sha256=digest([key, a["response"]]) if a["response"] else None)
    manual = {}
    for name, evaluate in (("criterion_1", lambda v: v[0]), ("criterion_2", lambda v: v[1]),
                           ("both_criteria", all)):
        values = {k: evaluate(r["criteria_met"]) for k, r in reviews.items()}
        manual[name] = summarize(index, items, values)
    # Only the original scorer's per-ID results apply. Its three-arm aggregates
    # collapse card orders and cannot represent this seven-presentation design.
    choice = summarize(index, items, choices["outcomes"])
    usage = {arm: study.telemetry([attempts[k] for k in tasks.values()]) for arm, tasks in index.items()}
    matches = {f"{b}_vs_{a}": token_matches(index[a], index[b], attempts) for a, b in CONTRASTS}
    return dict(scope="public calibration only", new_admissions=0, plan_sha256=plan_id,
                manifest_sha256=pilot.REVIEWED, config=config, assigned=len(reqs), reviewed=len(reviews),
                choice=dict(choice, complete=choices["complete"]), human_rubric=manual,
                telemetry=usage, input_matches=matches, by_id=records)


def run(args):
    groups, items = pilot.load()
    root = args.directory
    if args.command == "prepare":
        config = study.parse(args.config.read_text(encoding="utf-8"))
        plan_id, reqs, files = assignment(config, groups, items)
        files["journal.jsonl"] = study.jsonl(study.unlogged(k) for k in reqs)
        study.write_new(root, files)
        return dict(plan_sha256=plan_id, assigned=len(reqs))

    plan = study.parse((root / "plan.json").read_text(encoding="utf-8"))
    require(isinstance(plan, dict) and "config" in plan, "invalid plan")
    plan_id, reqs, files = assignment(plan["config"], groups, items)
    for name, data in files.items():
        require(data == (root / name).read_bytes(), "assignment drift in " + name)
    attempts, choices = study.collect(reqs, items, args.journal, plan["config"])
    if args.command == "review-pack":
        study.write_new(args.out, study.review_pack(reqs, items, attempts))
        return dict(assigned=len(reqs), reviewable=sum(a["status"] == "ok" for a in attempts.values()))
    reviews = study.read_reviews(args.reviews, attempts) if args.reviews else {}
    return report(plan_id, plan["config"], reqs, items, attempts, choices, reviews)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("prepare", "review-pack", "report"):
        sub = commands.add_parser(command)
        sub.add_argument("directory", type=Path)
        if command == "prepare":
            sub.add_argument("--config", type=Path, required=True)
        else:
            sub.add_argument("journal", type=Path)
            if command == "review-pack":
                sub.add_argument("out", type=Path)
            else:
                sub.add_argument("--reviews", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args), indent=2))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
