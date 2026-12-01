"""Read-only audit of a supplied focused execution receipt; never invokes Lean."""
import hashlib
import json
from pathlib import Path
import re
import sys

repo = Path(__file__).resolve().parents[4]
work = Path(sys.argv[1]).resolve()
runtime = Path(sys.argv[2]).resolve()
repair = work / "lean433-learning-repair-20261201"
folder = repair / "attempt-002/focused-001"
sha = lambda raw: hashlib.sha256(raw).hexdigest()
receipt_raw = (folder / "receipt.json").read_bytes()
receipt = json.loads(receipt_raw)
assert sha(receipt_raw) == "9856de481bedefd6d3559013313fe37a32c85c77c08e296376279001dd20b2d8"
assert receipt["actual_exit_code"] == 0 and receipt["status"] == "FOCUSED_SCREEN_PASSED"
source = (repair / "attempt-002/Candidates.lean").read_bytes()
assert sha(source) == receipt["source_sha256"] == "fcbc5c535b5b9fcf75f166c6da0683916cf33fdb910f57bea6ca006de6a5bc55"
helper_raw = (repair / "run_focused.py").read_bytes()
assert sha(helper_raw) == receipt["helper_sha256_raw"] == "c97af21d3e96e995bb066360bf18163fb9cb504b189831765b37aa1ad1eb948d"
log_raw = (folder / "compile.sanitized.log").read_bytes()
assert sha(log_raw) == receipt["sanitized_log_sha256"] == "9594f1e19efb76c251470ed5af6fd88f700c096d1415a24665364b17f9e2d0ab"
log = log_raw.decode()
expected = {"repair_b0c5d76c", "repair_c947872c", "repair_d883d091", "repair_badaa09e",
            "qcb_step_expansion", "qcb_step_rank_bridge", "qcb_step_factorization", "qcb_step_root"}
reports = re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]", log, re.MULTILINE)
assert len(reports) == 8 and {name for name, _ in reports} == expected
observed = {name: axioms.split(", ") for name, axioms in reports}
assert observed == receipt["axiom_observations"]
assert all(set(a) == {"propext", "Classical.choice", "Quot.sound"} for a in observed.values())
assert "sorryAx" not in log and "error:" not in log
restored = log.replace("<candidate>", str((repair / "attempt-002").resolve())).replace("<runtime>", str(runtime))
assert sha(restored.encode()) == receipt["compiler_log_sha256_raw"]
gate_raw = (runtime / "_out/lean-gate.json").read_bytes()
gate = json.loads(gate_raw)
assert sha(gate_raw) == receipt["repository_gate_sha256_raw"]
assert gate["passed"] is True and gate["commit"] == receipt["runtime_commit"] == "32a5cc29db08839cd2429e0d60ad3a386c4223d7"
assert gate["proofInputsSha256"] == receipt["proof_inputs_sha256_before_after"] == "88a2b07ab6ca13e7c19c4e84ef80660f724d20d438ca7b27770298c5c5cf305e"
for path, expected_sha in receipt["own_provider_sha256_raw_before_after"].items():
    assert sha((runtime / path).read_bytes()) == expected_sha
sys.path.insert(0, str(repo / "website/scripts"))
from proof_inputs import proof_input_digest
assert proof_input_digest(runtime) == receipt["proof_inputs_sha256_before_after"]
assert receipt["union_imports"] is True and receipt["provider_cache_inherited"] is True
assert receipt["per_task_import_dependency_protocol_replayed"] is False and receipt["current_benchmark_pass"] is False
print(json.dumps({"reviewer_identity": "agent-task:lean433-publication-audit",
                  "status": "SUPPLIED_FOCUSED_RECEIPT_AND_BINDINGS_CHECKED_NOT_PROTOCOL_ACCEPTANCE",
                  "receipt_sha256_raw": sha(receipt_raw), "candidate_source_sha256_raw": sha(source),
                  "helper_sha256_raw": sha(helper_raw), "sanitized_log_sha256_raw": sha(log_raw),
                  "raw_log_hash_independently_restored_from_scrubbed_log": receipt["compiler_log_sha256_raw"],
                  "gate_sha256_raw": sha(gate_raw), "providers_current_bytes_match": receipt["own_provider_sha256_raw_before_after"],
                  "eight_named_axioms_exact": observed, "parent_executed_actual_exit_code": receipt["actual_exit_code"],
                  "reviewer_executed_Lean": False, "before_after_observation_is_execution_helper_not_reviewer": True,
                  "strict_protocol_or_controls_passed": False, "current_benchmark_pass": False}, indent=2))
