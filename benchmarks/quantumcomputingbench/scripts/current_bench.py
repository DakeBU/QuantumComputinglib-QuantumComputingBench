#!/usr/bin/env python3
"""Explicit qualified Lean4.33 benchmark CLI; unchanged export/scoring algorithms."""
import argparse
import json
from pathlib import Path
import sys

B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(B / "src"))
from qcb_core import read_json
import qcb_bench_runtime as runtime


COMMANDS = ("registry", "validate", "list", "show", "export", "prepare-run", "score", "review-template",
            "review-pack", "smoke", "doctor", "bundle", "downloads")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("command", choices=COMMANDS)
    parser.add_argument("--split", choices=("train", "dev", "test_public"))
    parser.add_argument("--track", choices=("nonlean", "semantic", "lean"))
    parser.add_argument("--task", action="append")
    parser.add_argument("--purpose", choices=("evaluation", "training", "reference"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--responses", type=Path)
    parser.add_argument("--reviews", type=Path)
    parser.add_argument("--exposure", choices=("closed_book", "open_library", "approved_interface"))
    args = parser.parse_args(argv)
    try:
        for field, applicable in {
            "purpose": {"show", "export"}, "exposure": {"prepare-run"},
            "split": {"list", "show", "export", "prepare-run", "bundle"},
            "track": {"list", "show", "export", "prepare-run", "bundle"},
            "task": {"list", "show", "export", "prepare-run", "bundle"},
            "manifest": {"score", "review-template", "review-pack"},
            "responses": {"score", "review-template", "review-pack"}, "reviews": {"score"},
        }.items():
            if getattr(args, field) is not None and args.command not in applicable:
                raise ValueError("--" + field + " does not apply to " + args.command)
        from qcb_current_admission import load_current_admission
        provider = load_current_admission(args.version)
        registry = provider.registry()
        if args.command == "doctor":
            result = {**runtime.doctor(), "qualification": provider.identity}
        elif args.command in {"registry", "validate"}:
            result = {"passed": True, "registry_hash": registry["registry_hash"],
                      "qualification": provider.identity, **registry["summary"]}
        elif args.command in {"list", "show"}:
            index = runtime.public_index(registry)
            selected = runtime.select_tasks(registry, split=args.split, track=args.track, task_ids=args.task)
            if args.command == "show" and len(selected) != 1:
                raise ValueError("show requires exactly one selected --task")
            index["tasks"] = [t for t in index["tasks"] if t["task_id"] in {v["task_id"] for v in selected}]
            result = index if args.command == "list" else runtime.export_records(
                registry, purpose=args.purpose or "evaluation", task_ids=[t["task_id"] for t in selected])
        elif args.command in {"export", "prepare-run", "bundle", "smoke", "downloads"}:
            if args.output is None:
                raise ValueError("this command requires a fresh --output path")
            if args.command == "export":
                records = runtime.export_records(registry, purpose=args.purpose or "evaluation", split=args.split,
                                                 track=args.track, task_ids=args.task)
                runtime.write_jsonl(args.output, records)
                result = {"records": len(records), "purpose": args.purpose}
            elif args.command in {"prepare-run", "bundle"}:
                function = runtime.prepare_run if args.command == "prepare-run" else runtime.bundle
                keywords = {"split": args.split or "test_public", "track": args.track or "semantic", "task_ids": args.task}
                if args.command == "prepare-run":
                    keywords["exposure"] = args.exposure or "closed_book"
                result = function(registry, args.output, **keywords)
            else:
                result = runtime.smoke(registry, args.output) if args.command == "smoke" else runtime.write_downloads(args.output, registry)
        else:
            if not args.manifest or not args.responses:
                raise ValueError("scoring/review preparation requires --manifest and --responses")
            manifest, responses = read_json(args.manifest), runtime.read_jsonl(args.responses)
            if args.command == "review-pack":
                if not args.output:
                    raise ValueError("review-pack requires a fresh --output directory")
                result = runtime.review_pack(registry, manifest, responses, args.output, run_directory=args.manifest.parent)
            elif args.command == "review-template":
                runtime.score(registry, manifest, responses)
                tasks = runtime._manifest_tasks(registry, manifest)
                answered = {r["task_id"] for r in responses if r["status"] == "answered"}
                rows = runtime.review_template([t for t in tasks if t["task_id"] in answered], responses)
                if not args.output:
                    raise ValueError("review-template requires a fresh --output")
                runtime.write_jsonl(args.output, rows)
                result = {"review_records": len(rows), "ready_to_score": False}
            else:
                result = runtime.score(registry, manifest, responses, runtime.read_jsonl(args.reviews) if args.reviews else [])
                if args.output:
                    runtime._write(args.output, result)
        if args.command in {"doctor", "registry", "validate", "list", "show"} and args.output:
            runtime._write(args.output, result)
        if args.command == "smoke":
            result = {k: result[k] for k in ("passed", "synthetic_fixture", "model_calls", "lean_calls", "container_calls")}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, KeyError, TypeError, RuntimeError) as error:
        print(json.dumps({"status": "CURRENT_BENCH_REFUSED", "error_class": type(error).__name__,
                          "detail": str(error) if isinstance(error, ValueError) else "required artifact unavailable or malformed"}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
