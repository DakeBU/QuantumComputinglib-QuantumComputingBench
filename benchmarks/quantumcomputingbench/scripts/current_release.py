#!/usr/bin/env python3
"""Explicit non-admitting current release preparation; no Lean or activation."""
import argparse
import json
from pathlib import Path
import sys

B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(B / "src"))
from qcb_core import write_json
import qcb_current_release as release


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "audit", "inspect-course", "load"))
    parser.add_argument("--version", required=True)
    parser.add_argument("--course-version", type=int)
    args = parser.parse_args()
    try:
        release.require((args.course_version is not None) == (args.command == "inspect-course"),
                        "course-version applies only to inspect-course")
        release._version(args.version)
        if args.command == "prepare":
            paths = [release.R / release.REQUIREMENTS_FILE, release.R / release.CANDIDATE_FILE]
            release.require(not any(path.exists() for path in paths), "preserve existing release attempts; no overwrite")
            requirements = release.build_requirements(args.version)
            write_json(paths[0], requirements, immutable=True)
            write_json(paths[1], release.candidate(requirements), immutable=True)
        if args.command == "load":
            release.load_current_release(args.version)
        elif args.command == "inspect-course":
            course = release.prepare_course(args.course_version)
            result = {"status": release.STATUS, "admitted": False, "original_plan_digest": course["original_plan_digest"],
                      "runtime_plan_digest": course["runtime_plan_digest"], "task_pairs": course["task_pairs"]}
        else:
            result = release.audit_release(args.version)
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(json.dumps({"status": "RELEASE_REFUSED", "admitted": False, "current_benchmark_pass": False,
                          "error_class": type(error).__name__, "detail": str(error) if isinstance(error, ValueError)
                          else "required input unavailable or malformed"}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
