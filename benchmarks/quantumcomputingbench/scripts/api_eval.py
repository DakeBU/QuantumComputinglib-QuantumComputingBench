#!/usr/bin/env python3
"""Collect public pilot responses, prepare review, and recompute publication summaries."""
import argparse
import json
import sqlite3
import sys
from pathlib import Path

B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(B / "src"))
from qcb_api_eval import (
    ADAPTERS, KNOWN_EXPOSURES, RESULTS, TOKENS, VIEWS, bounded_json, collect, evidence, evaluate_submission,
    pilot_tasks, prepare, public_result, suite_identity, summary,
)
from qcb_current_admission import load_current_admission
from qcb_bench_runtime import read_jsonl, review_pack, write_jsonl
from qcb_core import write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    init = commands.add_parser("prepare")
    init.add_argument("--run-dir", type=Path, required=True)
    init.add_argument("--track", choices=VIEWS, default="nonlean")
    init.add_argument("--provider", required=True)
    init.add_argument("--model", required=True)
    init.add_argument("--adapter", choices=sorted(ADAPTERS), default="chat")
    init.add_argument("--token-field", choices=sorted(TOKENS), default="max_tokens")
    init.add_argument("--max-output-tokens", type=int, default=4096)
    init.add_argument("--reasoning-effort")
    init.add_argument("--known-exposure", choices=sorted(KNOWN_EXPOSURES), default="unknown")
    init.add_argument("--timeout-seconds", type=int, default=120)
    run = commands.add_parser("collect")
    run.add_argument("--run-dir", type=Path, required=True)
    run.add_argument("--limit", type=int, required=True, help="maximum new API requests authorized in this invocation")
    pack = commands.add_parser("export")
    pack.add_argument("--run-dir", type=Path, required=True)
    pack.add_argument("--submission", type=Path, required=True)
    pack.add_argument("--responses", type=Path, required=True)
    review = commands.add_parser("review-pack")
    review.add_argument("--submission", type=Path, required=True)
    review.add_argument("--output", type=Path, required=True)
    review.add_argument("--run-dir", type=Path, help="original local run directory, if it is available")
    approve = commands.add_parser("approve")
    approve.add_argument("--submission", type=Path, required=True)
    approve.add_argument("--reviews", type=Path)
    approve.add_argument("--steward", required=True)
    approve.add_argument("--output", type=Path, required=True)
    commands.add_parser("validate-public")
    args = parser.parse_args()
    try:
        registry = load_current_admission("qcb-current-lean433-v1").registry()
        if args.command == "list":
            result = {track: {"suite_hash": suite_identity(registry, track),
                              "views": [t["view_id"] for t in pilot_tasks(registry, track)]} for track in VIEWS}
        elif args.command == "prepare":
            profile = {key: getattr(args, key) for key in ("provider", "model", "adapter", "token_field",
                                                           "max_output_tokens", "reasoning_effort", "timeout_seconds",
                                                           "known_exposure")}
            result = prepare(registry, args.run_dir, args.track, profile)
        elif args.command == "collect":
            result = collect(registry, args.run_dir, limit=args.limit)
        elif args.command == "export":
            if args.submission.resolve() == args.responses.resolve() or args.submission.exists() or args.responses.exists():
                raise ValueError("use distinct new paths for the submission and response exports")
            record = evidence(registry, args.run_dir)
            _, _, report, obs = evaluate_submission(registry, record)
            write_json(args.submission, record, immutable=True)
            write_jsonl(args.responses, [row["response"] for row in record["rows"]])
            result = {"planned": report["planned_task_views"], "outcomes": report["outcomes"],
                      "attempt_outcomes": [x["kind"] for x in obs]}
        elif args.command == "review-pack":
            record = bounded_json(args.submission)
            manifest, _, _, _ = evaluate_submission(registry, record)
            result = review_pack(registry, manifest, [row["response"] for row in record["rows"]],
                                 args.output, run_directory=args.run_dir or args.submission.parent / ".qcb-submission")
        elif args.command == "approve":
            record = summary(registry, bounded_json(args.submission), read_jsonl(args.reviews) if args.reviews else [], args.steward)
            result = public_result(registry, record)
            if args.output.name != record["run_id"] + ".json":
                raise ValueError("name the public result with the exact run_id from its manifest")
            write_json(args.output, record, immutable=True)
        else:
            ids = set()
            for path in sorted(RESULTS.glob("*.json")):
                row = public_result(registry, bounded_json(path, 128_000))
                if path.stem != row["run_id"] or row["run_id"] in ids:
                    raise ValueError("public filename and unique run identity must agree")
                ids.add(row["run_id"])
            result = {"published_results": len(ids)}
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (ValueError, TypeError, AttributeError, OSError, KeyError, RuntimeError, sqlite3.Error) as error:
        print("ERROR: " + str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
