"""Offline omission controls for the public graph pilot's ordinary set questions."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "paired-review"))
import study
from study import digest, pilot, require

REVIEW = "9c3b7d0b5c65f6582605a1329ce5f5199b45701a6b9577e2047c348412a8f23a"


def evidence(items):
    packet = study.parse((HERE / "review.json").read_text(encoding="utf-8"))
    selected = [i for i in items.values() if i["problem"]["response_type"] == "set"]
    require(digest(packet) == REVIEW and packet["parent"] == pilot.REVIEWED
            and len(selected) == 7
            and {i["slot"] for i in selected} == set(packet["question_first"])
            == set(packet["stem_criteria"]), "unsupported item or review drift")
    for item in selected:
        allowed = item["reference"]["valid_choices"]
        key = packet["question_first"][item["slot"]]["valid"]
        require(len(allowed) == 1 and sorted(allowed[0]) == key and len(set(key)) == 2
                and len(item["problem"]["choices"]) == 4
                and set(key) <= item["problem"]["choices"].keys(), "incompatible full key")
    return packet


def restrict(item, packet, omitted):
    slot = item["slot"]
    problem = item["problem"]
    options = {k: v for k, v in problem["choices"].items() if k != omitted}
    require(omitted is None or omitted in problem["choices"], "unknown omission")
    proof = packet["question_first"][slot]
    key = sorted(set(proof["valid"]) & options.keys())
    # An old negative control can turn correct after its discrepancy disappears.
    negative = sorted(set(key) ^ {min(options)})
    reference = dict(valid_choices=[key], reject_example=negative,
                     full_reasoning=proof["reasoning"], omission_scope=proof["omission"],
                     rubric=[packet["common_criterion"], packet["stem_criteria"][slot]])
    return dict(problem=dict(problem, choices=options), reference=reference, pair=item["pair"],
                proposal=item["proposal_id"], family=item["family"], split=item["split"],
                slot=slot, omitted=omitted)


def assignment(config, groups, items):
    parent, originals, _ = study.assignment(config, groups, items)
    packet = evidence(items)
    views, rows = {}, []
    for original, row in originals.items():
        item = items[row["uid"]]
        if item["problem"]["response_type"] != "set":
            continue
        for drop in [None, *row["labels"].values()]:
            uid = digest([REVIEW, row["uid"], drop])
            if uid not in views:
                views[uid] = restrict(item, packet, drop)
            visible = [v for v in row["labels"].values() if v != drop]
            labels = {str(i): v for i, v in enumerate(visible, 1)}
            options = views[uid]["problem"]["choices"]
            prompt = dict(row["prompt"], choices={i: options[k] for i, k in labels.items()})
            rows.append(dict(uid=uid, condition=row["condition"], parent_request=original,
                             prompt=prompt, labels=labels))
    require(len(views) == 35 and len(rows) == 105, "incomplete panels")
    plan = dict(schema="qcb.public_set_omissions.v1", config={k: config[k] for k in study.CONFIG},
                parent_plan=parent, review_sha256=REVIEW, views_sha256=digest(views),
                rows_sha256=digest(rows), program_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                scope="public_calibration_only", admitted=0, fresh_sessions=True, tools=False)
    pid = digest(plan)
    reqs = dict(sorted((digest([pid, row["uid"], row["condition"]]), row) for row in rows))
    operator = []
    for pos, (key, row) in enumerate(reqs.items(), 1):
        view = views[row["uid"]]
        operator.append(dict(id=key, position=pos, view=row["uid"], proposal=view["proposal"],
                             slot=view["slot"], omitted=view["omitted"], split=view["split"],
                             family=view["family"], condition=row["condition"],
                             displayed_to_source=row["labels"],
                             prompt_utf8_bytes=len(study.encode(row["prompt"]).encode("utf-8"))))
    return pid, reqs, views, {
        "plan.json": study.jsonl([dict(plan, plan_sha256=pid)]),
        "requests.jsonl": study.jsonl(dict(id=k, prompt=v["prompt"]) for k, v in reqs.items()),
        "operator.jsonl": study.jsonl(operator),
    }


def counts(values):
    return dict(assigned=len(values), passed=values.count(True), failed=values.count(False),
                missing=values.count(None))


def summarize(rows, marks):
    """Score all five presentations of one stem together, preserving unknown marks."""
    cohorts = {"full": [], "one_correct": [], "two_correct": []}
    together = []
    for panel in rows.values():
        flags = []
        for key, view in panel.values():
            truth = view["reference"]["valid_choices"][0]
            size = "one_correct" if len(truth) == 1 else "two_correct"
            cohorts["full" if view["omitted"] is None else size].append(marks.get(key))
            flags.append(marks.get(key))
        together.append(None if None in flags else all(flags))
    return dict(by_form={name: counts(flags) for name, flags in cohorts.items()},
                all_five=counts(together))


def comparison(full, reduced, visible, truth):
    """Compare only retained statements, in source coordinates."""
    if full is None or reduced is None:
        return None
    baseline = full & visible
    flips = baseline ^ reduced
    repaired = len(flips & (baseline ^ truth))
    return dict(restricted_full_correct=baseline == truth,
                flips=sorted(flips), repaired=repaired, introduced=len(flips)-repaired)


def contrasts(groups, marks):
    """Pair the same stem across arms. All five forms must be observed on both sides."""
    results = {}
    for left, right in zip(pilot.CONDITIONS, pilot.CONDITIONS[1:]):
        totals = dict(win=0, loss=0, tie=0, incomplete=0)
        for slot in groups[left]:
            a, b = ([marks.get(key) for key, _ in groups[arm][slot].values()] for arm in (left, right))
            if None in a or None in b:
                totals["incomplete"] += 1
            else:
                totals[{-1: "loss", 0: "tie", 1: "win"}[int(all(b))-int(all(a))]] += 1
        results[right+"_vs_"+left] = totals
    return results


def report(pid, reqs, views, attempts, choices, reviews):
    selected, records = {}, {}
    groups = {c: {} for c in pilot.CONDITIONS}
    for key, row in reqs.items():
        attempt, view, review = attempts[key], views[row["uid"]], reviews.get(key)
        groups[row["condition"]].setdefault(view["slot"], {})[view["omitted"]] = (key, view)
        response = attempt["response"]
        selected[key] = {row["labels"][i] for i in response["choice"]} if response else None
        records[key] = dict(slot=view["slot"], omitted=view["omitted"], condition=row["condition"],
                            status=attempt["status"], **{k: attempt[k] for k in study.USAGE},
                            choice_correct=choices["outcomes"][key],
                            response_sha256=digest([key, response]) if response else None,
                            criteria_met=review["criteria_met"] if review else None,
                            review_sha256=digest(review) if review else None)
    marks = {k: all(r["criteria_met"]) for k, r in reviews.items()}
    summaries = {}
    for cond, rows in groups.items():
        differences = []
        for panel in rows.values():
            full = panel[None][0]
            for drop, (key, view) in panel.items():
                if drop is None:
                    continue
                target = set(view["reference"]["valid_choices"][0])
                change = comparison(selected[full], selected[key], set(view["problem"]["choices"]), target)
                records[key]["retained"] = change
                differences.append(change)
        known = [v for v in differences if v is not None]
        adjustments = dict(assigned=len(differences), incomplete=differences.count(None),
                           unchanged=sum(not v["flips"] for v in known),
                           changed=sum(bool(v["flips"]) for v in known),
                           retained_decisions=3*len(known),
                           repaired=sum(v["repaired"] for v in known),
                           introduced=sum(v["introduced"] for v in known))
        summaries[cond] = dict(choice=summarize(rows, choices["outcomes"]),
                               both_rubric_criteria=summarize(rows, marks), retained=adjustments)
    return dict(scope="public_calibration_only", admitted=0, plan_sha256=pid,
                by_condition=summaries, paired_stems=contrasts(groups, choices["outcomes"]),
                paired_stems_manual=contrasts(groups, marks), telemetry=study.telemetry(records.values()), records=records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for action in ("prepare", "review-pack", "report"):
        command = sub.add_parser(action)
        command.add_argument("directory", type=Path)
        if action == "prepare":
            command.add_argument("--config", type=Path, required=True)
        else:
            command.add_argument("journal", type=Path)
            if action == "report":
                command.add_argument("--reviews", type=Path)
            else:
                command.add_argument("out", type=Path)
    args = parser.parse_args()
    try:
        groups, items = pilot.load()
        if args.command == "prepare":
            config = study.parse(args.config.read_text(encoding="utf-8"))
            pid, reqs, views, files = assignment(config, groups, items)
            files["journal.jsonl"] = study.jsonl(study.unlogged(k) for k in reqs)
            study.write_new(args.directory, files)
            result = dict(plan_sha256=pid, assigned=len(reqs))
        else:
            plan = study.parse((args.directory / "plan.json").read_text(encoding="utf-8"))
            require(isinstance(plan, dict) and "config" in plan, "invalid saved plan")
            config = plan["config"]
            pid, reqs, views, files = assignment(config, groups, items)
            for name, expected in files.items():
                require((args.directory / name).read_bytes() == expected, "assignment drift in "+name)
            attempts, choices = study.collect(reqs, views, args.journal, config)
            if args.command == "review-pack":
                study.write_new(args.out, study.review_pack(reqs, views, attempts))
                result = dict(reviewable=sum(v["status"] == "ok" for v in attempts.values()))
            else:
                reviews = study.read_reviews(args.reviews, attempts) if args.reviews else {}
                result = report(pid, reqs, views, attempts, choices, reviews)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, RecursionError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
