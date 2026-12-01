"""Read-only integrity probes on a completed cohort; no compiler/Git/writes.

Run with --root REPOSITORY --work PRIVATE_HELPERS --run COMPLETED_COHORT.
This does not import or execute the compiler-driving main program.
"""
from argparse import ArgumentParser
from contextlib import redirect_stdout, redirect_stderr
from copy import deepcopy
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

parser = ArgumentParser(description=__doc__)
for name in ("root", "work", "run"):
    parser.add_argument("--" + name, type=Path, required=True)
args = parser.parse_args()
root, work, run = args.root.resolve(), args.work.resolve(), args.run.resolve()
sys.path[:0] = [str(work), str(root / "benchmarks/quantumcomputingbench/src"), str(root / "website/scripts")]


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


guard = {"writes": 0, "subprocesses": 0, "runtime_artifact_reads": 0}


def audit(event, values):
    if event == "subprocess.Popen":
        guard["subprocesses"] += 1
        raise AssertionError("No subprocess or Git/compiler allowed")
    if event != "open":
        return
    mode, flags = values[1:3]
    if (isinstance(mode, str) and any(c in mode for c in "wax+")) or (
            isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)):
        guard["writes"] += 1
        raise AssertionError("No writes to any run or source")
    if isinstance(values[0], (str, bytes, os.PathLike)):
        parts = os.fsdecode(values[0]).replace("\\", "/").lower().split("/")
        if ".lake" in parts or "_out" in parts:
            guard["runtime_artifact_reads"] += 1
            raise AssertionError("No runtime artifact reads")


sys.addaudithook(audit)
from session_integrity import audit_sessions
from qcb_core import digest
from qcb_reference_receipt import validate_course_receipt
paths = [work / name for name in ("full_corrected_references.py", "validate_full_corrected.py", "session_integrity.py", "course_diagnostic.py")]
paths += [run / name for name in ("public/manifest.json", "private/raw-sessions.json", "private/full-course-cases.json",
                                "public/structurally-validated-cohort-report.json", "public/integrity.json")]
before = {p.relative_to(work).as_posix(): sha(p) for p in paths}
read = lambda p: json.loads(p.read_text(encoding="utf-8"))
manifest = read(run / "public/manifest.json")
assert manifest["execution_status"] == "full_corrected_diagnostic_passed"
cases = read(run / "private/full-course-cases.json")
original_raw = read(run / "private/raw-sessions.json")
baseline = audit_sessions(cases, original_raw)
report = read(run / "public/structurally-validated-cohort-report.json")
identity = {"library_revision": manifest["runtime_revision"], "proof_inputs_sha256": manifest["proof_inputs_sha256"],
            "runtime_case_bundle_digest": digest(cases), "diagnostic_only": True}
validate_course_receipt(report, cases, identity, set(report["pipeline_source_hashes_lf"]))
real_read_text = Path.read_text


def full_validator(raw):
    def replacement(path, *a, **k):
        if path.resolve() == (run / "private/raw-sessions.json").resolve():
            return json.dumps(raw)
        return real_read_text(path, *a, **k)
    out, err = StringIO(), StringIO()
    try:
        with patch.object(Path, "read_text", replacement), patch.object(sys, "argv", ["validate_full_corrected.py",
                "--root", str(root), "--run", str(run)]), redirect_stdout(out), redirect_stderr(err):
            runpy.run_path(str(work / "validate_full_corrected.py"), run_name="__main__")
        return {"accepted": True, "stdout": json.loads(out.getvalue()), "stderr_empty": not err.getvalue()}
    except Exception as error:
        return {"accepted": False, "type": type(error).__name__,
                "detail": str(error) if isinstance(error, ValueError) else "structural check refused"}


checks = {"baseline_full_cli": full_validator(original_raw)}
for field, value in (("node_id", "independent_wrong_node"), ("pipeline_sha256", "0" * 64),
                     ("final_replay", "not_a_boolean"), ("execution_class", "synthetic_fixture"), ("isolated", True)):
    raw = deepcopy(original_raw)
    raw[0]["replays"][0][field] = value
    counts = audit_sessions(cases, raw)
    checks["changed_replay_" + field] = {"audit_counts_unchanged": counts == baseline, "full_cli": full_validator(raw)}
raw = deepcopy(original_raw)
evidence = next(e["response"]["evidence"] for e in raw[0]["session"]["events"]
                if e["action"]["kind"] == "submit" and e["response"].get("evidence"))
identifier = evidence["execution_id"]
evidence["request_hash"] = "0" * 64
next(r for r in raw[0]["replays"] if r["execution_id"] == identifier)["request_hash"] = "0" * 64
checks["matching_forged_temporal_request_hash"] = {"audit_counts_unchanged": audit_sessions(cases, raw) == baseline,
                                                  "full_cli": full_validator(raw)}
after = {p.relative_to(work).as_posix(): sha(p) for p in paths}
assert before == after and not any(guard.values())
print(json.dumps({"reviewer_identity": "agent-task:corrected-reference-driver-review", "completed_cohort": manifest["cohort"],
    "frozen_hashes_before": before, "frozen_hashes_after": after, "all_frozen_files_unchanged": before == after,
    "baseline_counts": baseline, "replay_request_metadata_present": any("request_metadata" in r for s in original_raw for r in s["replays"]),
    "checks": checks, "guard": guard, "Lean_executed": False, "Git_executed": False,
    "source_or_run_files_written": False, "actual_proof_outcomes_changed_or_refuted": False,
    "admitted": False, "qa_qualified": False}, indent=2))
