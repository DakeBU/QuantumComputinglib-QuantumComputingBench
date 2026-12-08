"""Portable independent read-only input002 checks; never launches Lean.

Run from any location: python -B review002_checks.py --root REPOSITORY
Writes only its JSON result to stdout. The repository and original input001
review helper are never written, copied or imported by this check.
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
import sys
import unittest
from unittest.mock import patch

parser = ArgumentParser(description=__doc__)
parser.add_argument("--root", type=Path, required=True)
ROOT = parser.parse_args().root.resolve()
B = "benchmarks/quantumcomputingbench/"
os.environ.update(GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0", PYTHONDONTWRITEBYTECODE="1")
sys.path.insert(0, str(ROOT / B / "src"))
import qcb_runtime_inputs as inputs
import qcb_learning_validity as learning


def h(raw):
    return sha256(raw).hexdigest()


def hashes(path):
    raw = (ROOT / path).read_bytes()
    lf = raw.replace(b"\r\n", b"\n")
    return {"sha256_raw": h(raw), "sha256_lf": h(lf), "bytes": len(raw),
            "computed_git_blob_lf": sha1(b"blob " + str(len(lf)).encode() + b"\0" + lf).hexdigest()}


guard = {"enabled": False, "denied": [], "opens": 0, "runtime_opens": []}


def audit(event, args):
    if event != "open" or not isinstance(args[0], (str, bytes, os.PathLike)):
        return
    path = os.fsdecode(args[0]).replace("\\", "/")
    parts = path.lower().split("/")
    if guard["enabled"]:
        guard["opens"] += 1
    if ".lake" in parts or "_out" in parts:
        if guard["enabled"]:
            guard["denied"].append("forbidden local artifact")
            raise AssertionError("Forbidden .lake/_out file open")
        guard["runtime_opens"].append(path)


def caught(call):
    try:
        call()
        return {"rejected": False}
    except Exception as error:
        # Only controlled validation messages; private values are never rendered.
        return {"rejected": True, "type": type(error).__name__,
                "detail": str(error) if isinstance(error, ValueError) else "required input unavailable"}


def cli(command):
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err), patch.object(sys, "argv", ["runtime_inputs.py", command]):
        try:
            runpy.run_path(str(ROOT / B / "scripts/runtime_inputs.py"), run_name="__main__")
            status = 0
        except SystemExit as error:
            status = error.code
    return {"exit_code": status, "stdout": json.loads(out.getvalue()) if out.getvalue() else None,
            "stderr": err.getvalue()}


def file_reader(path, value):
    real_read = inputs.read_json
    def read(candidate):
        return deepcopy(value) if Path(candidate).resolve() == (ROOT / path).resolve() else real_read(candidate)
    return read


def scope_without_additive_seals(scopes):
    result = deepcopy(scopes)
    learning_scope = result["learning-validity"]
    for case in learning_scope["cases"]:
        case.pop("historical_identity_seal", None)
    for key in ("historical_reference_source", "historical_reference_digest", "historical_identity_seals"):
        learning_scope["source_provenance"].pop(key, None)
    return result


sys.addaudithook(audit)
assert inputs.INPUT_REVISION == 2
expected_hashes = {
    B + "src/qcb_runtime_inputs.py": "b56c055f3b5884e805ff9377df987635156c1abc177e357c3344d1fa2654d59c",
    B + "scripts/runtime_inputs.py": "74c3fecd64b2378aa9a358c967f3a3e7ba8774ebb3fac091b9643e6df1d12958",
    B + "tests/test_runtime_inputs.py": "144023991c4e7d66d92f19477bb995cee58dfe5df84177965a94a37f31fc53d9",
    inputs.INPUT_FILE: "6f6439188acb8d07d9f764b3f8908588c7d483edf5868fb6187ac1adcc11a15f"}
files = [*expected_hashes, inputs.HISTORY_FILE, B + "manifests/runtime-lean433-v1/inputs/reference-inputs.json",
         B + "manifests/runtime-lean433-v1/inputs/verification.json",
         B + "manifests/runtime-lean433-v1/inputs/INPUTS_HANDOFF.md",
         B + "manifests/runtime-lean433-v1/inputs/verification-002.json",
         B + "manifests/runtime-lean433-v1/inputs/INPUTS_HANDOFF-002.md",
         *[B + "manifests/runtime-lean433-v1/inputs/attempts/code-001/" + name for name in
           ("src/qcb_runtime_inputs.py", "scripts/runtime_inputs.py", "tests/test_runtime_inputs.py")],
         B + "src/qcb_runtime_association.py", B + "scripts/runtime_association.py",
         B + "tests/test_runtime_association.py", inputs.association.MANIFEST,
         B + "src/qcb_learning_validity.py", B + "src/qcb_proof_session.py", B + "src/qcb_core.py",
         B + "src/qcb_textbook_policy.py", B + "reports/learning-validity-v1/reference-checks.json"]
before = {p: hashes(p) for p in files}
assert all(before[p]["sha256_raw"] == value for p, value in expected_hashes.items())
head_before = inputs.association._git(ROOT, "rev-parse", "HEAD").decode().strip()
prep = inputs.read_json(ROOT / inputs.association.MANIFEST)
protected_before = inputs.association.protected_artifacts(ROOT)
control_paths = sorted(set(protected_before) | set(prep["current_context"]["sources"]))
control_raw_before = {p: hashes(p)["sha256_raw"] for p in control_paths}
packet = inputs.read_json(ROOT / inputs.INPUT_FILE)
old = inputs.read_json(ROOT / B / "manifests/runtime-lean433-v1/inputs/reference-inputs.json")
inputs._unseal(packet, "input_bundle_digest")
assert packet["input_bundle_digest"] == "dfb72782525b58552eeefa98c2dd6b9dde4f01f86a096cfd9baca73d39bc49bd"
assert packet["previous_input_bundle_digest"] == old["input_bundle_digest"] == inputs.PREVIOUS_INPUT_DIGEST
scope_comparison = scope_without_additive_seals(packet["scopes"]) == old["scopes"]
assert scope_comparison
all_cases = [c for scope in packet["scopes"].values() for c in scope.get("cases", [])]
pair_checks = [inputs.validate_pair(c["task_pair"]) == c["task"] and
    {k for k in c["task_pair"]["original_task"] if c["task_pair"]["original_task"][k] != c["task"][k]} == {"library_revision"}
    for c in all_cases]
assert len(all_cases) == 45 and all(pair_checks)

guard["enabled"] = True
unit_stream = StringIO()
suite = unittest.defaultTestLoader.discover(str(ROOT / B / "tests"), pattern="test_runtime_inputs.py")
unit_result = unittest.TextTestRunner(stream=unit_stream, verbosity=2).run(suite)
units = {"count": unit_result.testsRun, "passed": unit_result.wasSuccessful(), "output": unit_stream.getvalue(),
         "forbidden_open_attempts": len(guard["denied"])}
recorded = cli("validate-recorded")
cases, identity = inputs.load_reference_cases("learning-validity", ROOT)
native, native_identity = inputs.load_native_views(ROOT)
fixed, fixed_identity = inputs.load_reference_input("fixed-pack", ROOT)
apis = {"learning_cases": len(cases), "learning_identity": identity,
        "native_content_identical_001": native == old["scopes"]["native-formal"]["batch"],
        "fixed_content_identical_001": fixed == old["scopes"]["fixed-pack"],
        "all_identities_pending": all(v["status"] == "PENDING_INPUTS_NOT_ADMITTED" and v["admitted"] is False
            and v["current_benchmark_pass"] is False and v["local_provider_check_performed"] is False
            for v in (identity, native_identity, fixed_identity))}

reference_source = B + "reports/learning-validity-v1/reference-checks.json"
reference = inputs.read_json(ROOT / reference_source)
cohort = inputs.read_json(ROOT / B / "tracks/lean/learning-validity/v1/cohort.json")
originals = [c["task_pair"]["original_task"] for c in cases]
seals = inputs.validate_learning_seals(cohort, reference, originals)
row_negatives = {}
for key, value in (("task_hash", "0" * 64), ("probe_digest", "0" * 64),
                   ("formal_target_sha256", "0" * 64), ("gold_polarity", "unknown"),
                   ("submitted_status", "compile_error"), ("finish_status", "compile_error"),
                   ("formal_root_checked", "true")):
    changed = deepcopy(reference); changed["results"][0][key] = value
    row_negatives[key] = caught(lambda changed=changed: inputs.validate_learning_seals(cohort, changed, originals))
for label, mutate in (("reordered", lambda r: r["results"].reverse()),
                      ("missing", lambda r: r["results"].pop()),
                      ("duplicate", lambda r: r["results"][1].update(probe_id=r["results"][0]["probe_id"])),
                      ("not_passed", lambda r: r.update(passed=False))):
    changed = deepcopy(reference); mutate(changed)
    row_negatives[label] = caught(lambda changed=changed: inputs.validate_learning_seals(cohort, changed, originals))
wrong_cohort = deepcopy(cohort); wrong_cohort["probes"][0]["question"] += " changed"
row_negatives["cohort_drift"] = caught(lambda: inputs.validate_learning_seals(wrong_cohort, reference, originals))
assert all(r["rejected"] for r in row_negatives.values())

# Rerun the original independent 001 source mutation, without importing its
# private helper or its verdict. Only read observations and candidate JSON vary.
helper = B + "src/qcb_learning_validity.py"
source = (ROOT / helper).read_text(encoding="utf-8")
old_line = 'target = context["proposition"] if decision == "holds" else "¬ (" + context["proposition"] + ")"'
assert source.count(old_line) == 1
changed_source = source.replace(old_line, 'target = "True"  # independent drift witness')
namespace = {"__file__": str(ROOT / helper), "__name__": "input002_independent_drift_witness"}
exec(compile(changed_source, "<in-memory-historical-helper-drift>", "exec"), namespace)
changed_candidate = deepcopy(packet)
for case in changed_candidate["scopes"]["learning-validity"]["cases"]:
    original = deepcopy(case["task_pair"]["original_task"])
    original["nodes"][0]["target"] = "True"
    case["task_pair"] = inputs.pair_task(original)
    case["task"] = deepcopy(case["task_pair"]["runtime_task"])
changed_candidate = inputs._seal(changed_candidate, "input_bundle_digest")
real_bytes = inputs.association._bytes


def bytes_override(target, raw):
    return lambda base, path: raw if path == target else real_bytes(base, path)


candidate_reader = file_reader(inputs.INPUT_FILE, changed_candidate)
with patch.object(inputs, "read_json", side_effect=candidate_reader):
    candidate_only = caught(lambda: inputs.load_reference_cases("learning-validity", ROOT))
with patch.object(learning, "challenge_task", namespace["challenge_task"]), \
     patch.object(inputs.association, "_bytes", side_effect=bytes_override(helper, changed_source.encode())), \
     patch.object(inputs, "read_json", side_effect=candidate_reader):
    combined_source_drift = caught(lambda: inputs.load_reference_cases("learning-validity", ROOT))
with patch.object(learning, "challenge_task", namespace["challenge_task"]), \
     patch.object(inputs, "read_json", side_effect=candidate_reader):
    imported_constructor_drift = caught(lambda: inputs.load_reference_cases("learning-validity", ROOT))

changed_reference = deepcopy(reference); changed_reference["results"][0]["task_hash"] = "0" * 64
with patch.object(inputs.association, "_bytes", side_effect=bytes_override(reference_source, json.dumps(changed_reference).encode())):
    sealed_source_drift = caught(lambda: inputs.build_inputs(ROOT))
raw_path = B + "reports/nonlean-intake-20261104/delivery-first.json"
assert prep["protected_artifacts"][raw_path]["hash_policy"] == "raw"
raw_original = real_bytes(ROOT, raw_path)
assert b"\r\n" not in raw_original and b"\n" in raw_original
with patch.object(inputs.association, "_bytes", side_effect=bytes_override(raw_path, raw_original.replace(b"\n", b"\r\n"))):
    raw_transport_drift = caught(lambda: inputs.build_inputs(ROOT))
source_path = next(p for p in prep["current_context"]["sources"] if p.endswith(".lean"))
with patch.object(inputs.association, "_bytes", side_effect=bytes_override(source_path, real_bytes(ROOT, source_path) + b"\n")):
    current_source_drift = caught(lambda: inputs.build_inputs(ROOT))
unknown_scope = caught(lambda: inputs.load_reference_cases("unknown-independent-scope", ROOT))
assert all(v["rejected"] for v in (candidate_only, combined_source_drift, imported_constructor_drift,
    sealed_source_drift, raw_transport_drift, current_source_drift, unknown_scope))

history = inputs.load_history(ROOT)
redacted = [(key, row) for key, row in history["items"].items() if row["redactions"]]
assert len(redacted) == 1
redacted_core, redacted_row = redacted[0]
private_source = redacted_row["redactions"][0]["source_artifact"]
private_source_object = json.loads(real_bytes(ROOT, private_source))
private_value = inputs.pointer(private_source_object, redacted_row["redactions"][0]["source_pointer"])
privacy = {"items": len(history["items"]), "inventory_rows": len(history["source_inventory"]),
           "redactions": 1, "source_private_value_absent_public_projection": private_value not in json.dumps(history),
           "source_private_value_absent_current_inputs": private_value not in json.dumps(packet),
           "contract_fields": len(inputs.CONTRACT_FIELDS),
           "original_projection_digest_differences": sum(r["original_item_digest"] != r["projection_digest"] for r in history["items"].values())}
changed_history = deepcopy(history)
changed_history["items"][redacted_core]["item"]["question"] += " changed"
changed_history["items"][redacted_core]["projection_digest"] = inputs.digest(changed_history["items"][redacted_core]["item"])
changed_history = inputs._seal(changed_history, "projection_bundle_digest")
with patch.object(inputs, "read_json", side_effect=file_reader(inputs.HISTORY_FILE, changed_history)):
    privacy["semantic_redaction_drift_rejected"] = caught(lambda: inputs.load_history(ROOT))
changed_private_source = deepcopy(private_source_object)
changed_private_source["provenance"]["reviewed_at_private_path"] = "Z:/synthetic-independent-private"
with patch.object(inputs.association, "_bytes", side_effect=bytes_override(private_source, json.dumps(changed_private_source).encode())):
    privacy["private_source_drift_rejected"] = caught(lambda: inputs.load_history(ROOT))
privacy["new_absolute_payload_rejected"] = caught(lambda: inputs.check_public({"metadata": "Z:/synthetic-independent-private"}))
path_checks = {label: caught(lambda value=value: inputs.association._path(ROOT, value))
              for label, value in (("parent_traversal", "../outside"), ("posix_absolute", "/outside"),
                                   ("drive_absolute", "C:/outside"), ("backslash", "folder\\outside"))}

guard["enabled"] = False
guard["runtime_opens"] = []
live = cli("validate")
live_opens = list(guard["runtime_opens"])
provider = sorted(prep["current_context"]["local_provider_sha256_raw"])[0]


def missing_provider(base, path):
    if path == provider:
        raise FileNotFoundError("synthetic missing provider")
    return real_bytes(base, path)


with patch.object(inputs.association, "_bytes", side_effect=missing_provider):
    live_missing_provider = caught(lambda: inputs.build_inputs(ROOT, live=True))

protected_after = inputs.association.protected_artifacts(ROOT)
control_raw_after = {p: hashes(p)["sha256_raw"] for p in control_paths}
after = {p: hashes(p) for p in files}
assert before == after and protected_before == protected_after and control_raw_before == control_raw_after
output = {"reviewer_identity": "agent-task:runtime-inputs-review", "input_revision": 2,
          "head_before": head_before, "head_after": inputs.association._git(ROOT, "rev-parse", "HEAD").decode().strip(),
          "files_before": before, "files_after": after, "all_explicit_files_unchanged": before == after,
          "protected_count": len(protected_before), "protected_map_digest_before_after": inputs.digest(protected_before),
          "source_control_raw_count": len(control_paths), "source_control_raw_map_digest_before_after": inputs.digest(control_raw_before),
          "all_source_control_raw_bytes_unchanged": control_raw_before == control_raw_after,
          "input_bundle_digest": packet["input_bundle_digest"], "previous_input_digest": old["input_bundle_digest"],
          "scopes_equal_001_except_additive_learning_seals": scope_comparison,
          "all_45_tasks_proofs_allowlists_controls_native_fixed_unchanged": scope_comparison,
          "all_45_task_pairs_validated_only_library_revision_change": all(pair_checks),
          "units": units, "real_recorded_cli": recorded, "real_accessors": apis, "real_live_cli": live,
          "live_actual_provider_files_opened": len({p for p in live_opens if p.endswith(".olean")}),
          "live_actual_gate_files_opened": len({p for p in live_opens if p.endswith("/_out/lean433/lean-gate.json")}),
          "live_missing_provider": live_missing_provider, "guarded_file_opens": guard["opens"],
          "guarded_forbidden_lake_or_out_opens": len(guard["denied"]), "actual_learning_seals": seals,
          "negative_checks": {"sealed_row_relations": row_negatives, "candidate_only": candidate_only,
              "original_001_combined_source_and_candidate_drift": combined_source_drift,
              "imported_constructor_plus_candidate_genuine_observed_bytes": imported_constructor_drift,
              "sealed_reference_source_drift": sealed_source_drift, "raw_lf_to_crlf": raw_transport_drift,
              "current_lean_source": current_source_drift, "unknown_scope": unknown_scope, "paths": path_checks},
          "privacy": privacy, "Lean_executed": False, "author_files_written": False, "Git_writes": False}
assert output["units"]["passed"] and output["units"]["count"] == 17
assert recorded["exit_code"] == live["exit_code"] == 0
assert output["live_actual_provider_files_opened"] == 204 and output["live_actual_gate_files_opened"] == 1
assert live_missing_provider["rejected"] and not guard["denied"]
assert privacy["source_private_value_absent_public_projection"] and privacy["source_private_value_absent_current_inputs"]
inputs.check_public(output)
print(json.dumps(output, indent=2, ensure_ascii=True))
