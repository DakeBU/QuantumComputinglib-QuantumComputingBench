"""Offline repeated paired comparisons for the public graph pilot."""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path
import secrets
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "paired-review"))
import study
from study import CONDITIONS, digest, pilot, require

PAIRS = ("product", "lift", "branch", "envelope", "merge")
SHARED = frozenset(("branch", "envelope"))
CONTRASTS = tuple(zip(CONDITIONS, CONDITIONS[1:]))


def resample(totals, repeats, combine):
    """Exact distribution on ordered cluster draws, conditional on the repeats."""
    clusters = [(value, repeats) for pair, value in totals.items()
                if not combine or pair not in SHARED]
    if combine:
        clusters.append((sum(totals[p] for p in SHARED), len(SHARED) * repeats))
    # Keep each draw weighted by the number of families it contains.
    n = len(clusters)
    means = sorted(Fraction(sum(x for x, _ in draw), sum(w for _, w in draw))
                   for draw in product(clusters, repeat=n))
    # Inverse empirical CDF at 1/40 and 39/40, with no interpolation.
    return dict(clusters=n, draws=len(means),
                percentiles_95=[float(means[(k * len(means) - 1) // 40]) for k in (1, 39)])


def contrast(panel):
    """One family contains a list of (two left marks, two right marks) per run."""
    require(set(panel) == set(PAIRS), "wrong family panel")
    repeats = len(panel[PAIRS[0]])
    require(repeats >= 2 and all(len(rows) == repeats for rows in panel.values()),
            "unequal or insufficient repetitions")
    counts = Counter()
    bounds = {}
    reversals = 0
    for pair, rows in panel.items():
        low = high = 0
        observed = set()
        for left, right in rows:
            for arm in (left, right):
                require(len(arm) == 2 and all(v is None or type(v) is bool for v in arm),
                        "expected two boolean or missing marks")
            if None in left or None in right:
                counts["incomplete"] += 1
            else:
                delta = int(all(right)) - int(all(left))
                observed.add(delta)
                counts[{-1: "loss", 0: "tie", 1: "win"}[delta]] += 1
            # Necessarily passes iff both true. Can pass iff no known failure.
            low += int(all(right)) - int(False not in left)
            high += int(False not in right) - int(all(left))
        bounds[pair] = (low, high)
        reversals += {-1, 1} <= observed

    def net(excluded=()):
        return [sum(bound[i] for p, bound in bounds.items() if p not in excluded)
                for i in (0, 1)]

    result = {key: counts[key] for key in ("win", "loss", "tie", "incomplete")}
    result.update(assigned=len(PAIRS) * repeats, net_bounds=net(),
                  families_with_observed_win_and_loss=reversals,
                  without_shared=dict(assigned=(len(PAIRS) - len(SHARED)) * repeats,
                                      net_bounds=net(SHARED)),
                  mean_delta=None, leave_one_family_out=None,
                  family_bootstrap=None, grouped_bootstrap=None)
    if not counts["incomplete"]:
        totals = {p: low for p, (low, _) in bounds.items()}
        leave_one_out = [net([p])[0] / ((len(PAIRS) - 1) * repeats) for p in PAIRS]
        result.update(mean_delta=sum(totals.values()) / result["assigned"],
                      leave_one_family_out=[min(leave_one_out), max(leave_one_out)],
                      family_bootstrap=resample(totals, repeats, False),
                      grouped_bootstrap=resample(totals, repeats, True))
    return result


def design(config, nonce, groups, items):
    study.fields(config, (set(study.CONFIG) - {"seed"}) | {"seeds"})
    seeds = config["seeds"]
    require(isinstance(seeds, list) and len(seeds) >= 2 and all(map(study.number, seeds)),
            "supply at least two seeds")
    require(len(set(seeds)) in (1, len(seeds)), "use fixed or distinct seeds")
    require(isinstance(nonce, str) and len(nonce) == 32 and
            all(c in "0123456789abcdef" for c in nonce), "invalid series identity")
    require(set(groups) == set(PAIRS) and len({g["family"] for g in groups.values()}) == len(PAIRS),
            "revisit family grouping")
    common = {k: config[k] for k in study.CONFIG if k != "seed"}
    parents, runs, request_hashes = [], [], []
    for seed in seeds:
        parent, reqs, _ = study.assignment(dict(common, seed=seed), groups, items)
        parents.append(parent)
        # The canonical parent digest sorts keys. Freeze display order as bytes too.
        request_hashes.append(hashlib.sha256(prompts(reqs)).hexdigest())
        runs.append(reqs)
    plan = dict(schema="qcb.repeated_pairs.v1", nonce=nonce, config=dict(common, seeds=seeds),
                presentation="fixed" if len(set(seeds)) == 1 else "varied",
                parents=parents, request_sha256=request_hashes,
                analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    plan_id = digest(plan)
    # Bind the whole series and the repeat ordinal even for byte-identical prompts.
    keyed = [{digest([plan_id, i, key]): row for key, row in reqs.items()}
             for i, reqs in enumerate(runs, 1)]
    return dict(plan, plan_sha256=plan_id), keyed


def run_name(i):
    return f"run-{i:03d}"


def prompts(reqs):
    return study.jsonl(dict(id=k, prompt=row["prompt"]) for k, row in reqs.items())


def prepare(root, config, groups, items):
    plan, runs = design(config, secrets.token_hex(16), groups, items)
    study.write_new(root, {"series.json": study.jsonl([plan])})
    for i, reqs in enumerate(runs, 1):
        study.write_new(root / run_name(i), {
            "requests.ndjson": prompts(reqs),
            "journal.ndjson": study.jsonl(study.unlogged(k) for k in reqs),
        })
    return dict(plan_sha256=plan["plan_sha256"], repetitions=len(runs), assigned=30 * len(runs))


def restore(root, expected, groups, items):
    data = (root / "series.json").read_bytes()
    saved = study.parse(data.decode("utf-8"))
    plan, runs = design(saved["config"], saved["nonce"], groups, items)
    require(plan["plan_sha256"] == expected and data == study.jsonl([plan]), "changed plan")
    check_names(root, len(runs))
    for i, reqs in enumerate(runs, 1):
        path = root / run_name(i) / "requests.ndjson"
        require(path.read_bytes() == prompts(reqs), "changed requests")
    return plan, runs


def check_names(root, count):
    expected = {run_name(i) for i in range(1, count + 1)}
    require({p.name for p in root.glob("run-*")} == expected, "different run roster")


def read_runs(root, plan, runs, items):
    for i, reqs in enumerate(runs, 1):
        journal = root / run_name(i) / "journal.ndjson"
        attempts, choices = study.collect(reqs, items, journal, plan["config"])
        yield i, reqs, attempts, choices["outcomes"]


def pack(root, plan, runs, items, out):
    packets = []
    total = 0
    for i, reqs, attempts, _ in read_runs(root, plan, runs, items):
        packets.append(study.review_pack(reqs, items, attempts))
        total += sum(a["status"] == "ok" for a in attempts.values())
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    for i, files in enumerate(packets, 1):
        study.write_new(out / run_name(i), files)
    return dict(reviewable=total, plan_sha256=plan["plan_sha256"])


def arm_counts(by_pair):
    cells = [cell for rows in by_pair.values() for cell in rows]
    marks = [mark for cell in cells for mark in cell]
    return dict(assigned=len(marks), passed=marks.count(True), failed=marks.count(False),
                missing=marks.count(None), family_repeats=len(cells),
                both_passed=sum(map(all, cells)), incomplete=sum(None in cell for cell in cells))


def summary(root, plan, runs, items, reviews=None):
    if reviews is not None:
        check_names(reviews, len(runs))
    panels = {metric: {c: {p: [] for p in PAIRS} for c in CONDITIONS}
              for metric in ("choice", "criterion_1", "criterion_2", "both_criteria")}
    telemetry = {c: [] for c in CONDITIONS}
    reviewed = 0
    members = {p: sorted(u for u in items if items[u]["pair"] == p) for p in PAIRS}
    for i, reqs, attempts, choices in read_runs(root, plan, runs, items):
        marks = (study.read_reviews(reviews / run_name(i) / "reviews.jsonl", attempts)
                 if reviews is not None else {})
        reviewed += len(marks)
        index = {(r["condition"], r["uid"]): k for k, r in reqs.items()}
        outcomes = {"choice": choices, "both_criteria": {k: all(m["criteria_met"]) for k, m in marks.items()}}
        for j in range(2):
            outcomes[f"criterion_{j+1}"] = {k: m["criteria_met"][j] for k, m in marks.items()}
        for c in CONDITIONS:
            for p, uids in members.items():
                keys = [index[c, u] for u in uids]
                telemetry[c].extend(attempts[k] for k in keys)
                for metric, values in outcomes.items():
                    panels[metric][c][p].append([values.get(k) for k in keys])
    results = {}
    for name, arms in panels.items():
        results[name] = dict(by_condition={c: arm_counts(arms[c]) for c in CONDITIONS})
        for a, b in CONTRASTS:
            panel = {p: list(zip(arms[a][p], arms[b][p], strict=True)) for p in PAIRS}
            results[name][f"{b}_vs_{a}"] = contrast(panel)
    return dict(scope="public calibration only", new_admissions=0, plan_sha256=plan["plan_sha256"],
                presentation=plan["presentation"], repetitions=len(runs), families=len(PAIRS),
                assigned=30 * len(runs), reviewed=reviewed, metrics=results,
                telemetry={c: study.telemetry(rows) for c, rows in telemetry.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("prepare", "review-pack", "report"):
        cmd = sub.add_parser(name)
        cmd.add_argument("directory", type=Path)
        if name == "prepare":
            cmd.add_argument("--config", type=Path, required=True)
        else:
            cmd.add_argument("--plan", required=True)
            if name == "review-pack":
                cmd.add_argument("out", type=Path)
            else:
                cmd.add_argument("--reviews", type=Path)
    args = parser.parse_args()
    try:
        groups, items = pilot.load()
        if args.command == "prepare":
            result = prepare(args.directory, study.parse(args.config.read_text(encoding="utf-8")), groups, items)
        else:
            plan, runs = restore(args.directory, args.plan, groups, items)
            if args.command == "review-pack":
                result = pack(args.directory, plan, runs, items, args.out)
            else:
                result = summary(args.directory, plan, runs, items, args.reviews)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError, RecursionError, TypeError, KeyError):
        parser.error("Series validation failed. Check the plan, assignments, journals and reviews.")


if __name__ == "__main__":
    main()
