"""Read-only inspection of complete-successors-002. Does not invoke Lean."""
from copy import deepcopy
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[4]
WORK = Path(sys.argv[1]).resolve()
REPAIR = WORK / "lean433-learning-repair-20261201"
sha = lambda raw: hashlib.sha256(raw).hexdigest()
digest = lambda value: sha(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())
read = lambda path: json.loads(path.read_bytes())
OLD = "b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5"
CURRENT = "32a5cc29db08839cd2429e0d60ad3a386c4223d7"
BASE_DIGEST = "497a3542d32b81b262381b4d80e01a69cdc6da378d32371b036c29ca06255a80"
folder = REPAIR / "complete-successors-002"
repairs_raw = (folder / "repairs.json").read_bytes()
candidate_raw = (folder / "candidate-inputs.json").read_bytes()
assert sha(repairs_raw) == "fa305b921e316bc9147013c0ee53327bfce4388f786a1ed6829266a141aa2fca"
assert sha(candidate_raw) == "5af8be39e9fe31a7cf495581fabc827c0cbc38ee506aa0abb013dbcf3f971cee"
manifest, candidate = json.loads(repairs_raw), json.loads(candidate_raw)
archived_helper = REPAIR / "complete-successors-002/helper-002.py"
assert sha(archived_helper.read_bytes()) == manifest["helper_sha256"] == "fd11a0b8f7f9b61d5c945b16d29e7fdc5e9962daf9160c8a6b82bbd591d0459e"
base_path = ROOT / "benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1/inputs/reference-inputs.json"
base = read(base_path)
payload = deepcopy(base); assert payload.pop("input_bundle_digest") == digest(payload) == BASE_DIGEST
assert sha(base_path.read_bytes()) == "284a37a6b0cddc17e84913a1f3c441718e47a4bed6b1cfd83c171cf2375a59b3"
payload = deepcopy(candidate)
assert payload.pop("candidate_input_bundle_digest") == digest(payload)
assert candidate["source_input_bundle_digest"] == manifest["source_input_bundle_digest"] == BASE_DIGEST
assert "input_bundle_digest" not in candidate
assert candidate["schema_version"] == "qcb.compatibility_candidate_inputs.v1"
assert candidate["status"] == "CANDIDATE_SUCCESSORS_NOT_ADMITTED"
assert candidate["admitted"] is False and candidate["current_benchmark_pass"] is False
prior_path = ROOT / "reviews/lean-433-integration-20261201/reference-compatibility/002/receipt.json"
assert sha(prior_path.read_bytes()) == "25bec75bd2457918f0d4d0cd39730c727c7f6d3ec04dac157c8a96eca8a360a7"
prior = read(prior_path)
for path, expected_sha in prior["review_files_sha256_raw"].items():
    assert sha((ROOT / path.removeprefix("repo:")).read_bytes()) == expected_sha
old_six = read(REPAIR / "attempt-002/candidates.json")["repairs"]
rows = manifest["repairs"]
assert len(rows) == 11
for previous, current in zip(old_six, rows[:6], strict=True):
    expected = deepcopy(previous); expected.update(category="references", key=previous["node_id"])
    assert expected == current
search = read(REPAIR / "sp120-attempt-001/candidate.json")
expected_search = deepcopy(search); expected_search.update(category="references", key="search_ledger")
assert rows[6] == expected_search
bindings = {}
sealed_courses = {}
for version in (1, 2, 4):
    path = f"benchmarks/quantumcomputingbench/tracks/lean/fixtures/graph-course-v{version}.json"
    raw = (ROOT / path).read_bytes()
    old = subprocess.check_output(["git", "show", OLD + ":" + path], cwd=ROOT)
    current = subprocess.check_output(["git", "show", CURRENT + ":" + path], cwd=ROOT)
    assert old == current and raw.replace(b"\r\n", b"\n") == old.replace(b"\r\n", b"\n")
    bindings[path] = {"raw_sha256": sha(raw), "old_and_current_git_blob_sha256": sha(old)}
    sealed_courses["course-v" + str(version)] = {c["task"]["core_id"]: c for c in json.loads(raw)["cases"]}
for path in ("QuantumBlockEncoding/HermiteCutRank.lean", "QuantumBlockEncoding/HermiteBinaryCutoff.lean",
             "QuantumBlockEncoding/ModularAdder3.lean", "QuantumBlockEncoding/PrimitiveSemantics.lean",
             "QuantumBlockEncoding/PrimitiveCircuit.lean", "QuantumBlockEncoding/ReversibleClassical.lean"):
    raw = (ROOT / path).read_bytes()
    current = subprocess.check_output(["git", "show", CURRENT + ":" + path], cwd=ROOT)
    assert raw.replace(b"\r\n", b"\n") == current.replace(b"\r\n", b"\n")
    bindings[path] = {"raw_sha256": sha(raw), "current_git_blob_sha256": sha(current)}

def case_for(packet, row):
    cases = packet["scopes"][row["scope"]]["cases"]
    return next(c for c in cases if c["task"] == row["runtime_task"])

expected_candidate = deepcopy(base)
observations = []
for index, row in enumerate(rows):
    task = row["runtime_task"]
    assert row["changed_task_fields"] == [] and digest(task) == row["runtime_task_hash"]
    original_case = case_for(base, row)
    assert task == original_case["task"] == case_for(candidate, row)["task"]
    assert sha(row["original_proof"].encode()) == row["original_proof_sha256"]
    assert sha(row["candidate_proof"].encode()) == row["candidate_proof_sha256"]
    assert original_case[row["category"]][row["key"]] == row["original_proof"]
    if row["scope"] != "learning-validity":
        sealed = sealed_courses[row["scope"]][task["core_id"]]
        original_task = deepcopy(sealed["task"]); original_task["library_revision"] = CURRENT
        assert original_task == task
        assert sealed[row["category"]][row["key"]] == row["original_proof"]
        original_allowed = {key: [proof] for key, proof in sealed["references"].items()}
        original_allowed[task["root_id"]].extend([*sealed["controls"].values(), *sealed["negative_controls"].values()])
        assert original_allowed == original_case["allowed_proofs"]
    changed = case_for(expected_candidate, row)
    target_node = row["key"] if row["category"] == "references" else task["root_id"]
    assert changed["allowed_proofs"][target_node].count(row["original_proof"]) == 1
    changed[row["category"]][row["key"]] = row["candidate_proof"]
    slot = changed["allowed_proofs"][target_node].index(row["original_proof"])
    changed["allowed_proofs"][target_node][slot] = row["candidate_proof"]
    observations.append({"index": index, "scope": row["scope"], "id": row.get("core_id", row.get("probe_id")),
                         "category": row["category"], "key": row["key"], "runtime_task_hash": digest(task),
                         "old_proof_sha256": row["original_proof_sha256"], "new_proof_sha256": row["candidate_proof_sha256"],
                         "target_node": target_node, "all_task_fields_unchanged": True,
                         "proof_and_single_existing_allowlist_slot_only": True,
                         "static_disposition": "REJECT_INCOMPLETE_SP114_hF" if index == 7 else "ACCEPT_STATIC_ONLY_PENDING_EXACT_PROTOCOL_EXECUTION",
                         "proof_diff": list(difflib.unified_diff(row["original_proof"].splitlines(), row["candidate_proof"].splitlines(), lineterm=""))})
expected_candidate["source_input_bundle_digest"] = expected_candidate.pop("input_bundle_digest")
expected_candidate["schema_version"] = "qcb.compatibility_candidate_inputs.v1"
expected_candidate["status"] = "CANDIDATE_SUCCESSORS_NOT_ADMITTED"
expected_candidate["candidate_input_bundle_digest"] = digest(expected_candidate)
assert expected_candidate == candidate
note_path = REPAIR / "complete-successors-001/INTEGRITY-NOTE.json"
note = read(note_path)
invalid_one_path = REPAIR / "complete-successors-001/candidate-inputs.json"
invalid_one = read(invalid_one_path)
invalid_payload = deepcopy(invalid_one)
assert invalid_payload.pop("input_bundle_digest") == BASE_DIGEST
assert digest(invalid_payload) != BASE_DIGEST
assert invalid_one["scopes"] == candidate["scopes"]
assert note["executed"] is False and note["current_benchmark_pass"] is False

context_bindings = {}
context_paths = [
    "sp114-control-failure-context-001/repair-context.json",
    "course-failure-context-003/course-v2-qcb-core-sp-120-search_ledger-repair-context.json",
    "course-failure-context-003/course-v4-qcb-core-be-104-be104_compiler-repair-context.json"]
for rel, index in zip(context_paths, (7, 6, 9), strict=True):
    path = WORK / "lean433-course-reference-20261201" / rel
    raw = path.read_bytes(); context = json.loads(raw); row = rows[index]
    assert context["runtime_task"] == row["runtime_task"]
    assert context.get("original_proof", context.get("original_reference_proof")) == row["original_proof"]
    assert context["proof_sha256"] == row["original_proof_sha256"]
    harness = path.parent / context.get("generated_harness", context.get("exact_failed_generated_harness"))
    harness_raw = harness.read_bytes()
    assert sha(harness_raw) == context["generated_harness_hashes"]["sha256_bytes"]
    assert row["original_proof"].encode() in harness_raw
    assert context["actual_replay_metadata"]["exit_code"] == 1
    assert context["failure_class"] == "IMPLEMENTATION_FAILED" and context["mathematical_refutation_inferred"] is False
    context_bindings[rel] = {"context_sha256_raw": sha(raw), "harness_sha256_raw": sha(harness_raw)}

screens = {}
for number in ("002", "003"):
    screen_folder = REPAIR / ("preflight-" + number)
    screen_raw = (screen_folder / "Preflight.lean").read_bytes()
    screen_manifest = read(screen_folder / "manifest.json")
    assert sha(screen_raw) == screen_manifest["source_sha256"]
    assert screen_manifest["task_count"] == 45 and screen_manifest["positive_declaration_count"] == 203
    log_raw = (screen_folder / "compile.private.log").read_bytes()
    error_lines = [int(line) for line in re.findall(r"Preflight\.lean:(\d+):\d+: error:", log_raw.decode())]
    locations = []
    for line in error_lines:
        declarations = [d for d in screen_manifest["declarations"] if d["source_lines"][0] <= line <= d["source_lines"][1]]
        assert len(declarations) == 1
        d = declarations[0]
        locations.append({"line": line, "scope": d["scope"], "core_id": d["core_id"], "category": d["category"], "key": d["key"], "proof_sha256": d["proof_sha256"]})
    if number == "002":
        assert len(locations) == 12 and len({d["proof_sha256"] for d in locations}) == 11
    else:
        assert any(d["proof_sha256"] == rows[7]["candidate_proof_sha256"] for d in locations)
    screens[number] = {"source_sha256_raw": sha(screen_raw), "manifest_sha256_raw": sha((screen_folder / "manifest.json").read_bytes()),
                       "log_sha256_raw_at_observation": sha(log_raw), "error_locations": locations,
                       "whole_process_exit_code_not_inferred": True, "is_protocol_qualification": False}
stale_hF = "    simpa only [Matrix.mul_apply, A, B] using (he x y)"
assert stale_hF in rows[7]["original_proof"] and stale_hF in rows[7]["candidate_proof"]
print(json.dumps({"reviewer_identity": "agent-task:lean433-publication-audit", "status": "PARTIAL_REJECT_INCOMPLETE_SP114_CONTROL_002",
                  "repairs_sha256_raw": sha(repairs_raw), "candidate_inputs_sha256_raw": sha(candidate_raw),
                  "archived_candidate_helper_sha256_raw": sha(archived_helper.read_bytes()),
                  "candidate_input_bundle_digest": candidate["candidate_input_bundle_digest"], "source_input_bundle_digest": BASE_DIGEST,
                  "prior_review_receipt_sha256_raw": sha(prior_path.read_bytes()), "first_six_records_unchanged_except_explicit_category_key": True,
                  "whole_candidate_exactly_reconstructed_eleven_substitutions_plus_distinct_envelope": True,
                  "source_and_sealed_fixture_bindings": bindings, "repairs": observations, "actual_failed_context_bindings": context_bindings,
                  "diagnostic_screen_observations": screens,
                  "preserved_invalid_envelope_001": {"candidate_sha256_raw": sha(invalid_one_path.read_bytes()), "note_sha256_raw": sha(note_path.read_bytes()),
                                                     "historical_digest_invalid_for_changed_copy": True, "reported_executed": False, "never_authority_for_old_inputs": True},
                  "reviewer_invoked_Lean": False, "current_benchmark_pass": False, "strict_protocol_or_controls_passed": False}, indent=2))
