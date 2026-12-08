"""Check the one-proof follow-up to the independently rejected candidate 002."""
from copy import deepcopy
import difflib
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
WORK = Path(sys.argv[1]).resolve()
REPAIR = WORK / "lean433-learning-repair-20261201"
sha = lambda raw: hashlib.sha256(raw).hexdigest()
digest = lambda value: sha(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())
read = lambda path: json.loads(path.read_bytes())
prior_dir = ROOT / "reviews/lean-433-integration-20261201/reference-compatibility/003-static"
prior_raw = (prior_dir / "receipt.json").read_bytes()
assert sha(prior_raw) == "10fbadc8f60e604f6983d26adc5a80864a9ce1db9a496570ca81e4d2f1e90e16"
prior = json.loads(prior_raw)
for path, expected_sha in prior["review_files_sha256_raw"].items():
    assert sha((prior_dir / path).read_bytes()) == expected_sha
raws = {}
for number, repair_sha, input_sha in (
        ("002", "fa305b921e316bc9147013c0ee53327bfce4388f786a1ed6829266a141aa2fca", "5af8be39e9fe31a7cf495581fabc827c0cbc38ee506aa0abb013dbcf3f971cee"),
        ("003", "de9fd27e9eaa17d6a98f40b389677893a81ea4999ad55a4e4debb4670e690763", "4019c2616ba98b4f4de443070e0a37c21b654b5c9a561ed422d81b3896489de0")):
    folder = REPAIR / ("complete-successors-" + number)
    repairs_raw = (folder / "repairs.json").read_bytes()
    inputs_raw = (folder / "candidate-inputs.json").read_bytes()
    assert sha(repairs_raw) == repair_sha and sha(inputs_raw) == input_sha
    raws[number] = (json.loads(repairs_raw), json.loads(inputs_raw))
    payload = deepcopy(raws[number][1]); expected_digest = payload.pop("candidate_input_bundle_digest")
    assert digest(payload) == expected_digest
    assert "input_bundle_digest" not in payload
    assert payload["source_input_bundle_digest"] == "497a3542d32b81b262381b4d80e01a69cdc6da378d32371b036c29ca06255a80"
old, inputs_old = raws["002"]
new, inputs_new = raws["003"]
helper_path = REPAIR / "complete_successor_candidates.py"
helper_raw = helper_path.read_bytes()
assert sha(helper_raw) == new["helper_sha256"] == "00f355e7f059dc4bf26916e1d996c815e6af45d93d5d4d117505c2ef1757eff3"
old_helper_path = REPAIR / "complete-successors-002/helper-002.py"
old_helper = old_helper_path.read_bytes()
assert sha(old_helper) == old["helper_sha256"]
insertion = ('        old_hf = "    simpa only [Matrix.mul_apply, A, B] using (he x y)"\n'
             '        assert proof.count(old_hf) == 1\n'
             '        proof = proof.replace(old_hf, "    rw [Matrix.mul_apply]\\n    exact he x y")\n')
expected_helper = old_helper.decode().replace('    if key[1] == "qcb-core-sp-114":\n', '    if key[1] == "qcb-core-sp-114":\n' + insertion)
assert expected_helper.encode() == helper_raw
old_row, new_row = old["repairs"][7], new["repairs"][7]
old_proof, new_proof = old_row["candidate_proof"], new_row["candidate_proof"]
stale = "    simpa only [Matrix.mul_apply, A, B] using (he x y)"
assert old_proof.count(stale) == 1
assert old_proof.replace(stale, "    rw [Matrix.mul_apply]\n    exact he x y") == new_proof
assert sha(new_proof.encode()) == new_row["candidate_proof_sha256"] == "43a5e767a7758d89eb677687452887120afa65eb84211534d9c053d3662e7e55"
expected_manifest = deepcopy(old)
expected_manifest["helper_sha256"] = sha(helper_raw)
expected_manifest["repairs"][7]["candidate_proof"] = new_proof
expected_manifest["repairs"][7]["candidate_proof_sha256"] = sha(new_proof.encode())
assert expected_manifest == new
expected_inputs = deepcopy(inputs_old)
case = next(c for c in expected_inputs["scopes"]["course-v1"]["cases"] if c["task"]["core_id"] == "qcb-core-sp-114")
assert case["task"] == new_row["runtime_task"]
assert digest(case["task"]) == new_row["runtime_task_hash"] == "020a7acaafb5565701ae4ae4bb94a2e6461a516714be0e91025b6da6c501fe9a"
assert case["controls"]["constructed_whole_root"] == old_proof
case["controls"]["constructed_whole_root"] = new_proof
allowed = case["allowed_proofs"][case["task"]["root_id"]]
assert allowed.count(old_proof) == 1
allowed[allowed.index(old_proof)] = new_proof
expected_inputs.pop("candidate_input_bundle_digest")
expected_inputs["candidate_input_bundle_digest"] = digest(expected_inputs)
assert expected_inputs == inputs_new
print(json.dumps({"reviewer_identity": "agent-task:lean433-publication-audit",
                  "status": "ACCEPT_COMPLETE_SUCCESSORS_003_STATIC_ONLY_EXECUTION_PENDING",
                  "prior_partial_rejection_receipt_sha256_raw": sha(prior_raw),
                  "repairs_sha256_raw": "de9fd27e9eaa17d6a98f40b389677893a81ea4999ad55a4e4debb4670e690763",
                  "candidate_inputs_sha256_raw": "4019c2616ba98b4f4de443070e0a37c21b654b5c9a561ed422d81b3896489de0",
                  "candidate_input_bundle_digest": inputs_new["candidate_input_bundle_digest"],
                  "helper_sha256_raw": sha(helper_raw), "other_ten_successors_exact_equal": True,
                  "all_eleven_tasks_and_original_proofs_exact_equal": True,
                  "only_one_current_proof_and_its_existing_allowlist_slot_changed": True,
                  "sp114_constructed_proof_sha256": sha(new_proof.encode()),
                  "proof_diff": list(difflib.unified_diff(old_proof.splitlines(), new_proof.splitlines(), lineterm="")),
                  "all_other_inputs_and_envelope_fields_equal_except_recomputed_candidate_digest": True,
                  "original_failure_and_rejected_candidates_preserved": True,
                  "reviewer_invoked_Lean": False, "current_benchmark_pass": False,
                  "aggregate_compile_success_established": False, "strict_protocol_or_controls_passed": False}, indent=2))
