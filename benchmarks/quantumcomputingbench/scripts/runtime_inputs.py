#!/usr/bin/env python3
"""Prepare public pending runtime inputs; never executes or admits references."""
import argparse
import json
from pathlib import Path
import sys

B = Path(__file__).resolve().parents[1]
R = B.parents[1]
sys.path.insert(0, str(B / "src"))
from qcb_core import read_json, write_json
import qcb_runtime_inputs as inputs


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=("import-history", "prepare", "validate", "validate-recorded", "inspect"))
    p.add_argument("--historical-dir", type=Path)
    p.add_argument("--version", default=inputs.VERSION)
    p.add_argument("--scope")
    args = p.parse_args()
    try:
        inputs.require(args.version == inputs.VERSION, "unknown pending input version")
        inputs.require(bool(args.historical_dir) == (args.command == "import-history"),
                       "private historical directory applies only to import-history")
        inputs.require(bool(args.scope) == (args.command == "inspect"), "scope applies only to inspect")
        if args.command == "import-history":
            target = R / inputs.HISTORY_FILE
            inputs.require(not target.exists(), "preserve existing historical projection; no overwrite")
            value = inputs.import_historical_export(args.historical_dir, R)
            write_json(target, value, immutable=True)
            inputs.load_history(R)
            result = {"historical_projection_digest": value["projection_bundle_digest"], "items": len(value["items"]),
                      "redactions": sum(len(i["redactions"]) for i in value["items"].values())}
        else:
            if args.command == "prepare":
                target = R / inputs.INPUT_FILE
                inputs.require(not target.exists(), "preserve existing pending inputs; no overwrite")
                value = inputs.build_inputs(R, live=True)
                write_json(target, value, immutable=True)
            packet = read_json(R / inputs.INPUT_FILE)
            inputs._unseal(packet, "input_bundle_digest")
            inputs.require(packet == inputs.build_inputs(R, live=args.command == "validate"), "runtime input/source drift")
            result = {"input_bundle_digest": packet["input_bundle_digest"], "scopes": {
                k: len(v["cases"]) if "cases" in v else v["kind"] for k, v in packet["scopes"].items()}}
            result["validation_class"] = ("LIVE_PREPARATION_CONTEXT_CHECK_NO_EXECUTION" if args.command in {"prepare", "validate"}
                                          else "RECORDED_INPUT_SOURCE_CHECK_NO_EXECUTION")
            result["reference_or_repository_gate_replayed"] = False
            if args.command == "inspect":
                inputs.require(args.scope in packet["scopes"], "unknown reference scope")
                result = {"scope": args.scope, "kind": packet["scopes"][args.scope]["kind"],
                          "task_pairs": [{"core_id": c["task"]["core_id"],
                              "original_task_hash": c["task_pair"]["original_task_hash"],
                              "runtime_task_hash": c["task_pair"]["runtime_task_hash"]}
                              for c in packet["scopes"][args.scope].get("cases", [])]}
        print(json.dumps({"status": "PENDING_INPUTS_NOT_ADMITTED", "admitted": False,
                          "current_benchmark_pass": False, **result}, indent=2))
        return 0
    except (ValueError, OSError, KeyError, TypeError) as error:
        # Do not render source/private values or the private directory on failure.
        print(json.dumps({"status": "PENDING_INPUTS_REFUSED", "admitted": False,
                          "error_class": type(error).__name__, "detail": str(error) if isinstance(error, ValueError)
                          else "required input unavailable or malformed"}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
