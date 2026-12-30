"""Counterbalance the four displayed options of the public graph pilot offline."""
import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "paired-review"))
import study
from study import digest, pilot, require

LABELS = "1234"
DESIGN = ("1234", "2413", "4321", "3142")


def balanced(orders):
    require(len(orders) == 4 and orders[0] == LABELS and
            all(sorted(line) == list(LABELS) for line in (*orders, *zip(*orders))) and
            {pair for row in orders for pair in zip(row, row[1:])} == set(permutations(LABELS, 2)),
            "positions or directed adjacencies are unbalanced")


def reorder(row, order, item):
    """Map the displayed step citation along with the option it names."""
    old = row["prompt"]
    move = dict(zip(order, LABELS, strict=True))
    labels = {move[k]: row["labels"][k] for k in order}
    choices = {move[k]: old["choices"][k] for k in order}
    question = re.sub(r"\bStep ([1-4])\b", lambda m: "Step " + move[m[1]], old["question"])
    prompt = dict(old, choices=choices, question=question)

    # Independently recover the wording and source coordinates from the sealed task.
    problem = item["problem"]
    expected = problem["question"]
    for display, source in labels.items():
        expected = expected.replace(f"Step {source} ", f"Step {display} ")
    require(set(labels) == set(LABELS) and set(labels.values()) == problem["choices"].keys()
            and all(choices[k] == problem["choices"][v] for k, v in labels.items())
            and question == expected and len(study.encode(prompt).encode()) == len(study.encode(old).encode()),
            "option, step or byte length drift")
    return dict(row, labels=labels, prompt=prompt)


def assignment(config, groups, items):
    balanced(DESIGN)
    parent, base, _ = study.assignment(config, groups, items)
    require(len(items) == 10 and set(Counter(i["pair"] for i in items.values()).values()) == {2}
            and {(r["uid"], r["condition"]) for r in base.values()} == set(product(items, pilot.CONDITIONS)),
            "incomplete pilot")
    program = sha256(Path(__file__).read_bytes()).hexdigest()
    plan = digest(["qcb.graph_option_order.v1", parent, program, DESIGN])
    reqs = {}
    for row in base.values():
        for order in DESIGN:
            view = reorder(row, order, items[row["uid"]])
            require(order != LABELS or study.encode(view) == study.encode(row), "baseline changed")
            reqs[digest([plan, study.encode(view)])] = view
    require(len(reqs) == 120, "incomplete assignment")
    return dict(sorted(reqs.items()))


def prompts(config):
    """Local harness interface. Keep the key outside the respondent session."""
    for key, row in assignment(config, *pilot.load()).items():
        yield key, deepcopy(row["prompt"])


def canonical(kind, choice):
    require(kind in ("order", "set", "minimal_set"), "unsupported response type")
    return tuple(choice if kind == "order" else sorted(choice))


def validate(seed):
    """Check every display permutation against the independent acceptance sets."""
    groups, items = pilot.load()
    config = dict(seed=seed, model="offline", decoding="none", max_output_tokens=1,
                  timeout_seconds=1, attempts=1)
    reqs = assignment(config, groups, items)
    domain, accepted = {}, {}
    for row in pilot.requests(groups, items, seed).values():
        item = items[row["uid"]]
        kind = item["problem"]["response_type"]
        accepted[row["uid"]] = {canonical(kind, v) for v in item["reference"]["valid_choices"]}
        for order in permutations(LABELS):
            view = reorder(row, order, item)
            domain[digest(view)] = view
    require(len(domain) == 720 and all(digest(r) in domain for r in reqs.values()), "missing view")

    # Include partial orders and the empty response. Only the per-ID outcomes apply
    # because the pilot's normal condition totals collapse repeated presentations.
    checks = 0
    for n in range(5):
        for choice in permutations(LABELS, n):
            lines = (study.encode(dict(id=k, choice=choice, argument="synthetic")) for k in domain)
            marks = pilot.score(domain, items, lines)["outcomes"]
            for key, row in domain.items():
                uid = row["uid"]
                source = [row["labels"][k] for k in choice]
                expected = canonical(items[uid]["problem"]["response_type"], source) in accepted[uid]
                require(marks[key] is expected, "score changed under relabeling")
                checks += 1
    return dict(assigned=len(reqs), presentations_checked=len(domain), scoring_checks=checks,
                new_admissions=0, model_calls=0)


def panel(kind, rows):
    """Partition one question's four responses in a single condition."""
    require(len(rows) == 4, "incomplete assignment")
    if any(attempt["status"] != "ok" for _, attempt, _ in rows):
        return "incomplete", False
    visible, source, passed = set(), set(), []
    for labels, attempt, mark in rows:
        choice = attempt["response"]["choice"]
        visible.add(canonical(kind, choice))
        source.add(canonical(kind, [labels[k] for k in choice]))
        passed.append(mark)
    if len(source) == 1:
        require(len(set(passed)) == 1, "inconsistent score")
        return ("invariant_correct" if all(passed) else "invariant_wrong"), False
    result = "changed_all_correct" if all(passed) else "changed_mixed" if any(passed) else "changed_all_wrong"
    return result, len(visible) == 1


def report(config, journal):
    groups, items = pilot.load()
    reqs = assignment(config, groups, items)
    attempts, scores = study.collect(reqs, items, journal, config)
    marks = scores["outcomes"]
    # Reuse the paired study's all-members rule on all eight marks per family.
    joint = study.summarize_manual(reqs, items, marks)
    summary = {}
    for condition in pilot.CONDITIONS:
        rows = {uid: [] for uid in items}
        for key, view in reqs.items():
            if view["condition"] == condition:
                rows[view["uid"]].append((view["labels"], attempts[key], marks[key]))
        categories = dict.fromkeys(("invariant_correct", "invariant_wrong", "changed_all_correct",
                                    "changed_mixed", "changed_all_wrong", "incomplete"), 0)
        invalid = positional = 0
        for uid, values in rows.items():
            category, same_positions = panel(items[uid]["problem"]["response_type"], values)
            categories[category] += 1
            positional += same_positions
            invalid += any(a["status"] == "invalid" for _, a, _ in values)
        totals = joint["by_condition"][condition]
        summary[condition] = dict(responses={k: totals[k] for k in ("assigned", "passed", "failed", "missing")},
                                  families=totals["pairs"], families_all_correct=totals["both_passed"],
                                  panels=len(rows), outcomes=categories, panels_with_invalid=invalid,
                                  same_positions_changed_source=positional,
                                  all_correct=categories["invariant_correct"] + categories["changed_all_correct"])
    return dict(scope="public calibration only", new_admissions=0, assigned=len(reqs),
                assignment_sha256=digest(sorted(reqs)),
                by_condition=summary, paired_family_counts=joint["paired_family_counts"],
                telemetry=study.telemetry(list(attempts.values())), arguments="ungraded")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate").add_argument("--seed", type=int, default=20261228)
    run = commands.add_parser("report")
    run.add_argument("journal", type=Path)
    run.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "validate":
            result = validate(args.seed)
        else:
            result = report(study.parse(args.config.read_text(encoding="utf-8")), args.journal)
        print(json.dumps(result, indent=2))
    except Exception:
        sys.exit("Option-order check failed. Check the local evidence, configuration and journal.")


if __name__ == "__main__":
    main()
