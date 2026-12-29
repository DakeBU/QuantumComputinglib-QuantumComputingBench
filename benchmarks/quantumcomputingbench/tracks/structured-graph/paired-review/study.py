"""Offline preassignment and blinded human review of the public graph pilot."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import pilot
from pilot import CONDITIONS, digest, require

USAGE = ("input_tokens", "output_tokens", "elapsed_ms")
STATUS = ("ok", "missed", "timeout", "error", "invalid", "unknown", "unlogged")
CONFIG = ("seed", "model", "decoding", "max_output_tokens", "timeout_seconds", "attempts")


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def reject_number(_):
    raise ValueError("expected integers, no floats or non-finite numbers")


def parse(text):
    value = json.loads(text, object_pairs_hook=pilot.unique_keys, parse_float=reject_number,
                       parse_constant=reject_number)
    encode(value).encode("utf-8")  # also reject escaped lone surrogates
    return value


def fields(row, names):
    require(isinstance(row, dict) and set(row) == set(names), "expected fields " + ", ".join(names))


def rows(path):
    with path.open(encoding="utf-8") as source:
        for i, line in enumerate(source, 1):
            try:
                yield parse(line)
            except ValueError as exc:
                raise ValueError(f"{path.name} line {i}: {exc}") from exc


def jsonl(values):
    return "".join(encode(value) + "\n" for value in values).encode("utf-8")


def number(value):
    return type(value) is int and 0 <= value < 2**63


def nonblank(value):
    return isinstance(value, str) and value.strip()


def assignment(config, groups, items):
    fields(config, CONFIG)
    config = {field: config[field] for field in CONFIG}
    require(nonblank(config["model"]) and nonblank(config["decoding"]), "pin model and decoding")
    require(number(config["seed"]) and number(config["attempts"]) and config["attempts"] == 1,
            "expected nonnegative seed and exactly one attempt")
    for field in ("max_output_tokens", "timeout_seconds"):
        require(number(config[field]) and config[field] > 0, "expected a positive integer for " + field)

    original = pilot.requests(groups, items, config["seed"])
    require(len(original) == 30 and all(len(i["reference"]["rubric"]) == 2 for i in items.values()),
            "expected the 30-presentation, two-criterion pilot")
    plan = dict(schema="qcb.graph_paired_review.v1", scope="public_calibration_only",
                config=config, fresh_sessions=True, tools=False, repetitions=1,
                manifest_sha256=pilot.REVIEWED, pilot_request_set_sha256=digest(sorted(original)),
                source_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in (Path(pilot.__file__), Path(__file__))})
    # Retain the pilot's seeded order, but reject responses from other plans.
    plan_id = digest(plan)
    reqs, operator = {}, []
    for position, (pilot_id, row) in enumerate(original.items(), 1):
        key = digest([plan_id, pilot_id])
        reqs[key] = row
        item = items[row["uid"]]
        operator.append(dict(id=key, position=position, pilot_id=pilot_id, proposal=row["uid"],
                             pair=item["pair"], family=item["family"], split=item["split"],
                             condition=row["condition"], displayed_to_source=row["labels"],
                             prompt_utf8_bytes=len(encode(row["prompt"]).encode("utf-8"))))
    files = {
        "plan.json": (encode(dict(plan, plan_sha256=plan_id)) + "\n").encode("utf-8"),
        "requests.jsonl": jsonl(dict(id=k, prompt=r["prompt"]) for k, r in reqs.items()),
        "operator.jsonl": jsonl(operator),
    }
    return plan_id, reqs, files


def unlogged(key):
    return dict(id=key, status="unlogged", response=None, input_tokens=None,
                output_tokens=None, elapsed_ms=None)


def write_new(directory, files):
    directory.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        with (directory / name).open("xb") as target:
            target.write(data)


def collect(reqs, items, journal, config):
    """Read the operator's journal. A missing line says nothing about dispatch."""
    attempts, responses = {}, []
    for row in rows(journal):
        fields(row, ("id", "status", "response", *USAGE))
        key, status, response = row["id"], row["status"], row["response"]
        require(isinstance(key, str) and key in reqs and key not in attempts,
                "unknown or duplicate assignment")
        require(status in STATUS, "unknown status")
        for field in USAGE:
            require(row[field] is None or (status not in ("unlogged", "missed") and number(row[field])),
                    "invalid measurement for " + field)
        if status == "ok":
            fields(response, ("choice", "argument"))
            require(row["output_tokens"] is None or row["output_tokens"] <= config["max_output_tokens"],
                    "output token cap exceeded")
            require(row["elapsed_ms"] is None or row["elapsed_ms"] <= 1000*config["timeout_seconds"],
                    "successful call exceeds timeout")
            responses.append(encode(dict(response, id=key)))
        else:
            require(response is None, "only ok accepts a response")
        attempts[key] = row
    # The upstream scorer validates the actual labels and nonempty justification.
    choices = pilot.score(reqs, items, responses)
    return {k: attempts.get(k, unlogged(k)) for k in reqs}, choices


def review_pack(reqs, items, attempts):
    """Expose exactly the common question, references and returned text."""
    # A response may cite a card by number or a graph edge. Supply the same
    # question-specific key even if only the question arm returned an answer.
    keys = {r["uid"]: dict(cards=sorted(r["prompt"]["cards"], key=lambda c: c["id"]),
                           relations=r["prompt"]["relations"])
            for r in reqs.values() if r["condition"] == "structured"}
    packets, forms = [], []
    for key, row in reqs.items():
        response = attempts[key]["response"]
        if response is None:
            continue
        binding = dict(review_id=digest(["review", key]), response_sha256=digest([key, response]))
        question = {k: row["prompt"][k] for k in
                    ("instruction", "assumptions", "question", "response_type", "choices")}
        packets.append(dict(binding, question=question, displayed_to_source=row["labels"],
                            citation_key=keys[row["uid"]],
                            reference=items[row["uid"]]["reference"], response=response))
        forms.append(dict(binding, reviewer="", criteria_met=[None, None], notes=""))
    return {"packets.jsonl": jsonl(sorted(packets, key=lambda p: p["review_id"])),
            "reviews.jsonl": jsonl(sorted(forms, key=lambda p: p["review_id"]))}


def read_reviews(path, attempts):
    index = {digest(["review", k]): k for k, a in attempts.items() if a["response"] is not None}
    reviews = {}
    for row in rows(path):
        fields(row, ("review_id", "response_sha256", "reviewer", "criteria_met", "notes"))
        rid = row["review_id"]
        require(isinstance(rid, str) and rid in index and index[rid] not in reviews,
                "unknown or duplicate review")
        key = index[rid]
        require(row["response_sha256"] == digest([key, attempts[key]["response"]]), "stale review")
        flags = row["criteria_met"]
        require(isinstance(flags, list) and len(flags) == 2 and all(type(x) is bool for x in flags),
                "supply two boolean judgments")
        require(nonblank(row["reviewer"]) and nonblank(row["notes"]), "supply reviewer and notes")
        reviews[key] = row
    return reviews


def summarize_manual(reqs, items, outcomes):
    """A comparison needs both reviewed responses under both conditions."""
    summaries, joint, comparisons = {}, {}, {}
    pairs = sorted({i["pair"] for i in items.values()})
    for condition in CONDITIONS:
        cells = {p: [] for p in pairs}
        for key, row in reqs.items():
            if row["condition"] == condition:
                cells[items[row["uid"]]["pair"]].append(outcomes.get(key))
        joint[condition] = {p: None if None in v else all(v) for p, v in cells.items()}
        values = [x for v in cells.values() for x in v]
        summaries[condition] = dict(assigned=len(values), passed=values.count(True),
                                    failed=values.count(False), missing=values.count(None),
                                    both_passed=list(joint[condition].values()).count(True),
                                    pairs=len(pairs))
    for left, right in zip(CONDITIONS, CONDITIONS[1:]):
        counts = dict(win=0, loss=0, tie=0, incomplete=0)
        for pair in pairs:
            a, b = joint[left][pair], joint[right][pair]
            if None in (a, b):
                counts["incomplete"] += 1
            else:
                counts["tie" if a == b else "win" if b else "loss"] += 1
        comparisons[right + "_vs_" + left] = counts
    return dict(by_condition=summaries, paired_family_counts=comparisons)


def telemetry(records):
    counts = Counter(r["status"] for r in records)
    result = dict(status={s: counts[s] for s in STATUS})
    for field in USAGE:
        values = [r[field] for r in records if r[field] is not None]
        result[field] = dict(known=len(values), unknown=len(records) - len(values),
                             known_sum=sum(values) if values else None)
    return result


def report(plan_id, config, reqs, items, attempts, choices, reviews):
    manual = {}
    for name, evaluate in (("criterion_1", lambda v: v[0]), ("criterion_2", lambda v: v[1]),
                           ("both_criteria", all)):
        values = {k: evaluate(r["criteria_met"]) for k, r in reviews.items()}
        manual[name] = summarize_manual(reqs, items, values)
    records, usage = {}, {}
    for key, r in reqs.items():
        a, review = attempts[key], reviews.get(key)
        records[key] = dict(condition=r["condition"], pair=items[r["uid"]]["pair"],
                            proposal=r["uid"], status=a["status"], **{f: a[f] for f in USAGE},
                            choice_correct=choices["outcomes"][key],
                            criteria_met=review["criteria_met"] if review else None,
                            review_sha256=digest(review) if review else None,
                            response_sha256=digest([key, a["response"]]) if a["response"] else None)
    for condition in CONDITIONS:
        usage[condition] = telemetry([r for r in records.values() if r["condition"] == condition])
    return dict(scope="public calibration only, no admissions", plan_sha256=plan_id, config=config,
                manifest_sha256=pilot.REVIEWED, assigned=len(reqs), reviewed=len(reviews),
                choice={k: choices[k] for k in ("complete", "by_condition", "paired_family_counts")},
                human_rubric=manual, telemetry=usage, by_id=records)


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
        groups, items = pilot.load()
        if args.command == "prepare":
            config = parse(args.config.read_text(encoding="utf-8"))
            plan_id, reqs, files = assignment(config, groups, items)
            files["journal.jsonl"] = jsonl(unlogged(k) for k in reqs)
            write_new(args.directory, files)
            result = dict(plan_sha256=plan_id, assigned=len(reqs))
        else:
            plan = parse((args.directory / "plan.json").read_text(encoding="utf-8"))
            require(isinstance(plan, dict) and "config" in plan, "invalid plan")
            config = plan["config"]
            plan_id, reqs, files = assignment(config, groups, items)
            for name, data in files.items():
                require(data == (args.directory / name).read_bytes(), "assignment drift in " + name)
            attempts, choices = collect(reqs, items, args.journal, config)
            if args.command == "review-pack":
                write_new(args.out, review_pack(reqs, items, attempts))
                result = dict(assigned=len(reqs), reviewable=sum(a["status"] == "ok" for a in attempts.values()))
            else:
                reviews = read_reviews(args.reviews, attempts) if args.reviews else {}
                result = report(plan_id, config, reqs, items, attempts, choices, reviews)
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
