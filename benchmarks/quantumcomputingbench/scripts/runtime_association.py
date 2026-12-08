#!/usr/bin/env python3
"""Prepare or validate one pending Lean4.33 packet; cannot admit or activate it."""
import argparse
import json
from pathlib import Path
import sys

B = Path(__file__).resolve().parents[1]
R = B.parents[1]
sys.path.insert(0, str(B / "src"))
from qcb_core import read_json, write_json
from qcb_runtime_association import MANIFEST, VERSION, PreparationError, prepare, validate_preparation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "validate"))
    parser.add_argument("--version", default=VERSION)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        if args.output and args.command != "prepare":
            raise PreparationError("--output applies only to non-admitting preparation")
        target = R / MANIFEST
        if args.output:
            proposed = args.output.resolve()
            if proposed != target.resolve():
                raise PreparationError("this bounded revision owns only its exact preparation-002.json path")
        if args.command == "prepare":
            packet = prepare(R, args.version)
            # Never overwrite even a failed or stale earlier preparation.
            if target.exists():
                raise FileExistsError("preparation exists; preserve prior outcomes and validate it instead")
            write_json(target, packet, immutable=True)
        else:
            packet = read_json(target)
        report = validate_preparation(packet, R, args.version)
        print(json.dumps(report, sort_keys=True, indent=2))
        return 0
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(json.dumps({"status": "PREPARATION_REFUSED", "admitted": False,
                          "current_benchmark_pass": False, "error": str(error)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
