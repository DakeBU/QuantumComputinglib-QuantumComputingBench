"""Independent read-only additive-validator-v2 review; never launches Lean.

Usage: python -B review_checks.py --root CLEAN_RUNTIME --work HELPER_DIRECTORY
Completed v1/v2 inputs are never changed. Mutations exist only as in-memory
read observations, and every actual CLI call includes --no-write.
"""
from argparse import ArgumentParser
from contextlib import redirect_stdout, redirect_stderr
from copy import deepcopy
from hashlib import sha256, sha1
from io import StringIO
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
from unittest.mock import patch

parser = ArgumentParser(description=__doc__)
parser.add_argument("--root", type=Path, required=True)
parser.add_argument("--work", type=Path, required=True)
args = parser.parse_args()
root, work = args.root.resolve(), args.work.resolve()
os.environ.update(GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0", PYTHONDONTWRITEBYTECODE="1")
sys.path[:0] = [str(work), str(root / "benchmarks/quantumcomputingbench/src"), str(root / "website/scripts")]


def hashes(path):
    raw = path.read_bytes(); lf = raw.replace(b"\r\n", b"\n")
    return {"sha256_raw": sha256(raw).hexdigest(), "sha256_lf": sha256(lf).hexdigest(),
            "bytes": len(raw), "computed_git_blob_lf": sha1(b"blob " + str(len(lf)).encode() + b"\0" + lf).hexdigest()}


guards = {"write_attempts": 0, "forbidden_subprocesses": 0, "git_read_calls": 0,
          "provider_open_attempts": 0, "gate_reads": 0}


def audit(event, values):
    if event == "subprocess.Popen":
        argv = values[1]
        commands = [["git", "-C", str(root), *suffix] for suffix in
                    (["rev-parse", "HEAD"], ["status", "--porcelain", "--untracked-files=no"])]
        permitted = (isinstance(argv, (list, tuple)) and list(argv) in commands) or (
            isinstance(argv, str) and argv in {subprocess.list2cmdline(c) for c in commands})
        if not permitted:
            guards["forbidden_subprocesses"] += 1
            raise AssertionError("Only fixed read-only Git pin/status commands allowed")
        guards["git_read_calls"] += 1
    if event != "open":
        return
    mode, flags = values[1:3]
    if (isinstance(mode, str) and any(c in mode for c in "wax+")) or (
            isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)):
        guards["write_attempts"] += 1
        raise AssertionError("No source/run/receipt/Git writes allowed")
    if isinstance(values[0], (str, bytes, os.PathLike)):
        path = os.fsdecode(values[0]).replace("\\", "/").lower()
        if ".lake" in path.split("/"):
            guards["provider_open_attempts"] += 1
            raise AssertionError("No provider/Lean work")
        if path.endswith("/_out/lean-gate.json"):
            guards["gate_reads"] += 1


sys.addaudithook(audit)
read = lambda path: json.loads(path.read_text(encoding="utf-8"))
expected = {"session_integrity_v2.py": "cabf194698a992302787cd02c29c5f378566430f6f621a9970789367a4eccecc",
            "validate_full_corrected_v2.py": "309b843b627bf3ba82b5e287cadde24e0d15baf9a617f75386ba4980c7f60546"}
runs = {name: work / ("full-corrected-" + name + "-run-001") for name in ("v1", "v2")}
files = {"helpers/" + name: work / name for name in (*expected, "full_corrected_references.py",
          "validate_full_corrected.py", "session_integrity.py", "course_diagnostic.py")}
for name, run in runs.items():
    assert read(run / "public/manifest.json")["execution_status"] == "full_corrected_diagnostic_passed"
    files.update({"runs/" + name + "/" + p.relative_to(run).as_posix(): p for p in run.rglob("*") if p.is_file()})
for relative in ("_out/lean-gate.json", "benchmarks/quantumcomputingbench/src/qcb_authored_session.py",
    "benchmarks/quantumcomputingbench/src/qcb_proof_session.py", "benchmarks/quantumcomputingbench/src/qcb_reference_receipt.py"):
    files["root/" + relative] = root / relative
repairpath = work.parent / "lean433-learning-repair-20261201/complete-successors-003/repairs.json"
files["sidecar/repairs.json"] = repairpath
before = {name: hashes(path) for name, path in files.items()}
assert all(before["helpers/" + name]["sha256_raw"] == value for name, value in expected.items())
assert before["sidecar/repairs.json"]["sha256_raw"] == "de9fd27e9eaa17d6a98f40b389677893a81ea4999ad55a4e4debb4670e690763"
real_read_text, real_read_bytes = Path.read_text, Path.read_bytes


def full_cli(run, raw=None, manifest=None):
    overrides = {}
    if raw is not None:
        overrides[(run / "private/raw-sessions.json").resolve()] = json.dumps(raw).encode()
    if manifest is not None:
        overrides[(run / "public/manifest.json").resolve()] = json.dumps(manifest).encode()
    def text(path, *a, **k):
        value = overrides.get(path.resolve())
        return value.decode() if value is not None else real_read_text(path, *a, **k)
    def binary(path, *a, **k):
        value = overrides.get(path.resolve())
        return value if value is not None else real_read_bytes(path, *a, **k)
    out, err = StringIO(), StringIO()
    exit_code = 0
    with patch.object(Path, "read_text", text), patch.object(Path, "read_bytes", binary), \
         patch.object(sys, "argv", ["validate_full_corrected_v2.py", "--root", str(root), "--run", str(run), "--no-write"]), \
         redirect_stdout(out), redirect_stderr(err):
        try:
            runpy.run_path(str(work / "validate_full_corrected_v2.py"), run_name="__main__")
        except SystemExit as error:
            exit_code = error.code
    return {"exit_code": exit_code, "result": json.loads(out.getvalue()), "stderr_empty": not err.getvalue()}


checks = {}
for name, run in runs.items():
    checks[name + "_actual_baseline"] = full_cli(run)
    assert checks[name + "_actual_baseline"]["result"]["integrity_checks_passed"] is True, checks[name + "_actual_baseline"]
    assert checks[name + "_actual_baseline"]["result"]["no_write"] is True

run = runs["v1"]
original = read(run / "private/raw-sessions.json")
original_manifest = read(run / "public/manifest.json")
for field, value in (("node_id", "independent_wrong_node"), ("pipeline_sha256", "0" * 64),
                     ("final_replay", "not_a_boolean"), ("execution_class", "synthetic_fixture"), ("isolated", True)):
    raw = deepcopy(original); raw[0]["replays"][0][field] = value
    checks["old_reject_" + field] = full_cli(run, raw=raw)

def first_evidence(raw):
    return next(e["response"]["evidence"] for e in raw[0]["session"]["events"]
        if e["action"]["kind"] == "submit" and e["response"].get("evidence"))

for label, value in (("old_zero_raw_reply_request_hash", "0" * 64), ("nonzero_raw_reply_request_hash", "a" * 64)):
    raw = deepcopy(original); evidence = first_evidence(raw); identifier = evidence["execution_id"]
    evidence["request_hash"] = value
    next(r for r in raw[0]["replays"] if r["execution_id"] == identifier)["request_hash"] = value
    checks[label] = full_cli(run, raw=raw)
assert all(v["exit_code"] == 2 and v["result"]["integrity_checks_passed"] is False
           for name, v in checks.items() if not name.endswith("_actual_baseline"))

# Distinguish consistency from authentication. Replacing every saved copy of an
# opaque nonzero temporal hash cannot be detected from absent request metadata.
# --no-write keeps this synthetic observation from emitting any receipt.
def correlate(value, identifier, request_hash):
    if isinstance(value, dict):
        if value.get("execution_id") == identifier and "request_hash" in value:
            value["request_hash"] = request_hash
        for child in value.values():
            correlate(child, identifier, request_hash)
    elif isinstance(value, list):
        for child in value:
            correlate(child, identifier, request_hash)

raw, manifest = deepcopy(original), deepcopy(original_manifest)
identifier = first_evidence(raw)["execution_id"]
correlate(raw, identifier, "a" * 64); correlate(manifest["results"], identifier, "a" * 64)
checks["fully_correlated_nonzero_request_hash_documented_limit"] = full_cli(run, raw=raw, manifest=manifest)
assert checks["fully_correlated_nonzero_request_hash_documented_limit"]["result"]["integrity_checks_passed"] is True
after = {name: hashes(path) for name, path in files.items()}
assert before == after
assert guards["write_attempts"] == guards["forbidden_subprocesses"] == guards["provider_open_attempts"] == 0
print(json.dumps({"reviewer_identity": "agent-task:corrected-reference-driver-review", "revision": "additive-validator-v2",
    "source_and_completed_input_hashes_before": before, "source_and_completed_input_hashes_after": after,
    "all_files_unchanged": before == after, "checks": checks, "guards": guards,
    "old_six_probes_and_nonzero_pair_mismatch_rejected": True,
    "course_temporal_request_hashes_reconstructed": False,
    "all_three_opaque_hash_copies_can_agree_without_authentication": True,
    "separate_external_original_manifest_provenance_still_required": True,
    "Lean_executed": False, "old_checker_or_run_or_integrity_records_written": False,
    "new_integrity_v2_receipts_emitted": False, "admitted": False, "qa_qualified": False}, indent=2))
