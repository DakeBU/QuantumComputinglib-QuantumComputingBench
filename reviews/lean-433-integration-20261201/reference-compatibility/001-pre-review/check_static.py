"""Static candidate/context equality only. Never invokes Lean or a verifier."""
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[4]
WORK = Path(sys.argv[1]).resolve()
ATTEMPT = sys.argv[2] if len(sys.argv) > 2 else "001"
assert ATTEMPT in {"001", "002"}
REPAIR = WORK / "lean433-learning-repair-20261201"
LEARNING = WORK / "lean433-course-reference-20261201/learning-failure-context-002"
COURSE = WORK / "lean433-course-reference-20261201/course-failure-context-001"
sha = lambda raw: hashlib.sha256(raw).hexdigest()
digest = lambda obj: sha(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())
read = lambda p: json.loads(p.read_bytes())
RUNTIME = "32a5cc29db08839cd2429e0d60ad3a386c4223d7"
EXPECTED_SOURCE = {"001": "37d7bc8981b4973cc943b0c4277ad1e3d6bcd5ca1e62348e4a2ece388d33007a", "002": "fcbc5c535b5b9fcf75f166c6da0683916cf33fdb910f57bea6ca006de6a5bc55"}[ATTEMPT]
INPUTS = "497a3542d32b81b262381b4d80e01a69cdc6da378d32371b036c29ca06255a80"
packet_path = ROOT / "benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1/inputs/reference-inputs.json"
packet = read(packet_path)
content = dict(packet); claimed = content.pop("input_bundle_digest")
assert digest(content) == claimed == INPUTS
attempt = REPAIR / ("attempt-" + ATTEMPT)
helper = REPAIR / "attempt-001/helper-001.py" if ATTEMPT == "001" else REPAIR / "build_candidates.py"
manifest = read(attempt / "candidates.json")
source = (attempt / "Candidates.lean").read_bytes()
assert sha(source) == EXPECTED_SOURCE == manifest["source_sha256"]
assert sha(helper.read_bytes()) == manifest["helper_sha256"]
assert manifest["input_bundle_digest"] == INPUTS and manifest["runtime_revision"] == RUNTIME
learning = {c["probe_id"]: c for c in packet["scopes"]["learning-validity"]["cases"]}
course = next(c for c in packet["scopes"]["course-v1"]["cases"] if c["task"]["core_id"] == "qcb-core-sp-114")
sealed_paths = [
    "benchmarks/quantumcomputingbench/tracks/lean/learning-validity/v1/cohort.json",
    "benchmarks/quantumcomputingbench/tracks/lean/fixtures/graph-course-v1.json",
    "benchmarks/quantumcomputingbench/src/qcb_learning_validity.py",
    "benchmarks/quantumcomputingbench/src/qcb_learning_reference.py",
    "benchmarks/quantumcomputingbench/src/qcb_graph_course_pilot.py",
    "benchmarks/quantumcomputingbench/reports/learning-validity-v1/reference-checks.json",
    "benchmarks/quantumcomputingbench/reports/lean-course-v1/reference-checks.json",
]
sealed_bindings = {}
for path in sealed_paths:
    raw = (ROOT / path).read_bytes()
    old = subprocess.check_output(["git", "show", "b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5:" + path], cwd=ROOT)
    current = subprocess.check_output(["git", "show", RUNTIME + ":" + path], cwd=ROOT)
    assert old == current
    assert raw.replace(b"\r\n", b"\n") == old.replace(b"\r\n", b"\n")
    sealed_bindings[path] = {"worktree_raw_sha256": sha(raw), "old_and_runtime_git_blob_sha256": sha(old), "lf_sha256": sha(raw.replace(b"\r\n", b"\n"))}
sealed_cohort = read(ROOT / sealed_paths[0])
sealed_learning = {p["probe_id"]: p for p in sealed_cohort["probes"]}
sealed_course = next(c for c in read(ROOT / sealed_paths[1])["cases"] if c["task"]["core_id"] == "qcb-core-sp-114")
historical_learning = {r["probe_id"]: r for r in read(ROOT / sealed_paths[5])["results"]}

def original_learning_task(probe):
    # Independent literal reconstruction of the already-read original challenge_task.
    context = probe["formal_context"]
    decision = probe["gold"]["decision"]
    target = context["proposition"] if decision == "holds" else "¬ (" + context["proposition"] + ")"
    contract = {"probe_id": probe["probe_id"], "imports": context["imports"], "proposition": context["proposition"],
                "decision": decision, "assumptions": probe["assumptions"], "conventions": probe["conventions"]}
    return {"schema_version": "qcb.proof_obligation_task.v1", "core_id": "candidate:" + probe["probe_id"],
            "contract_hash": digest(contract), "family": probe["cluster_id"], "split": probe["split"],
            "snapshot_id": sealed_cohort["snapshot_id"], "library_revision": sealed_cohort["library_revision"],
            "imports": context["imports"], "question": probe["question"], "assumptions": probe["assumptions"],
            "conventions": probe["conventions"], "root_id": "assessment_root",
            "nodes": [{"id": "assessment_root", "target": target, "depends_on": []}], "interfaces": [],
            "alignment_status": "experimental_diagnostic_not_canonical; decision_polarity_only"}
observations = []
declarations = []
for repair in manifest["repairs"]:
    is_learning = repair["scope"] == "learning-validity"
    name = repair.get("probe_id", repair.get("core_id"))
    case = learning[name] if is_learning else course
    filename = name + "-repair-context.json" if is_learning else "course-v1-qcb-core-sp-114-rank_bridge-repair-context.json"
    context_path = (LEARNING if is_learning else COURSE) / filename
    context_raw = context_path.read_bytes(); context = json.loads(context_raw)
    task = repair["runtime_task"]
    assert task == case["task"] == context["runtime_task"]
    assert digest(task) == repair["runtime_task_hash"] == context["runtime_task_hash"]
    assert task["library_revision"] == RUNTIME
    original = context["original_task"]
    assert original == (original_learning_task(sealed_learning[name]) if is_learning else sealed_course["task"])
    assert digest(original) == context["original_task_hash"]
    if is_learning:
        assert digest(sealed_learning[name]) == context["probe_digest"]
        assert historical_learning[name]["task_hash"] == digest(original)
        assert repair["original_proof"] == sealed_learning[name]["gold"]["reference_proof"]
        assert context["gold_polarity"] == sealed_learning[name]["gold"]["decision"]
    else:
        assert repair["original_proof"] == sealed_course["references"][repair["node_id"]]
    assert {k:v for k,v in original.items() if k != "library_revision"} == {k:v for k,v in task.items() if k != "library_revision"}
    is_factor = not is_learning and repair["node_id"] == "factorization"
    assert repair["original_proof"] == case["references"][repair["node_id"]]
    assert sha(repair["original_proof"].encode()) == repair["original_proof_sha256"]
    if not is_factor:
        assert repair["original_proof"] == context["original_reference_proof"]
        assert repair["original_proof_sha256"] == context["proof_sha256"]
    assert sha(repair["candidate_proof"].encode()) == repair["candidate_proof_sha256"]
    failed = (REPAIR / "attempt-001/Candidates.lean").read_bytes() if is_factor else (context_path.parent / context["exact_failed_generated_harness"]).read_bytes()
    assert sha(failed) == ("37d7bc8981b4973cc943b0c4277ad1e3d6bcd5ca1e62348e4a2ece388d33007a" if is_factor else context["generated_harness_hashes"]["sha256_bytes"])
    assert context["actual_replay_metadata"]["exit_code"] == 1
    assert context["actual_replay_metadata"]["status"] == "compile_error"
    target = next(n["target"] for n in task["nodes"] if n["id"] == repair["node_id"])
    assert (" : " + target + " :=\n" + repair["original_proof"].rstrip()).encode() in failed
    assert repair["changed_task_fields"] == []
    observations.append({"scope": repair["scope"], "id": name, "node_id": repair["node_id"],
                         "runtime_task_hash": digest(task), "all_runtime_task_fields_exact_equal": True,
                         "original_task_change_only_runtime_revision": True,
                         "original_task_hash": digest(original), "original_sealed_task_and_proof_exact_equal": True,
                         "context_raw_sha256": sha(context_raw), "failed_harness_raw_sha256": sha(failed),
                         "original_proof_sha256": repair["original_proof_sha256"],
                         "candidate_proof_sha256": repair["candidate_proof_sha256"],
                         "proof_diff": list(difflib.unified_diff(repair["original_proof"].splitlines(), repair["candidate_proof"].splitlines(), lineterm=""))})
    if is_learning:
        declarations.append("theorem repair_" + name[:8] + " : " + target + " :=\n" + repair["candidate_proof"])
assert len(observations) == (5 if ATTEMPT == "001" else 6)
if ATTEMPT == "002":
    assert manifest["repairs"][:5] == read(REPAIR / "attempt-001/candidates.json")["repairs"]
by_id = {n["id"]: n for n in course["task"]["nodes"]}
course_repair = next(r for r in manifest["repairs"] if r["scope"] == "course-v1")
for node in ("expansion", "rank_bridge", "factorization", "root"):
    replacement = next((r for r in manifest["repairs"] if r["scope"] == "course-v1" and r["node_id"] == node), None)
    proof = replacement["candidate_proof"] if replacement else course["references"][node]
    declarations.append("theorem qcb_step_" + node + " : " + by_id[node]["target"] + " :=\n" + proof)
imports = sorted({m for repair in manifest["repairs"] for m in repair["runtime_task"]["imports"]})
expected = "import Lean\n" + "\n".join("import " + m for m in imports) + "\nopen scoped BigOperators\nuniverse u v\n\n"
expected += "\n\n".join(declarations) + "\n\n"
for name in ["repair_" + r["probe_id"][:8] for r in manifest["repairs"] if r["scope"] == "learning-validity"] + ["qcb_step_" + n for n in ("expansion", "rank_bridge", "factorization", "root")]:
    expected += "#print axioms " + name + "\n"
assert expected.encode() == source
logs = {}
for number in ("001", "002"):
    log_path = REPAIR / ("attempt-" + number) / "compile.private.log"
    if number == "002" and ATTEMPT == "001":
        continue
    raw = log_path.read_bytes()
    log = raw.decode("utf-8")
    reports = re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]", log, re.MULTILINE)
    expected_names = ["repair_" + p[:8] for p in learning if p in {r.get("probe_id") for r in manifest["repairs"]}] + ["qcb_step_" + n for n in ("expansion", "rank_bridge", "factorization", "root")]
    assert set(n for n, _ in reports) == set(expected_names) and len(reports) == 8
    if number == "002":
        assert all(set(a.split(", ")) == {"propext", "Classical.choice", "Quot.sound"} for _, a in reports)
        assert "sorryAx" not in log and "error:" not in log
    else:
        assert "error:" in log and all("sorryAx" in a for n, a in reports if n in {"qcb_step_factorization", "qcb_step_root"})
    logs[number] = {"raw_sha256": sha(raw), "named_axiom_reports": {n: a.split(", ") for n, a in reports},
                    "parent_observed_exit_code": 1 if number == "001" else 0,
                    "exit_code_not_recoverable_from_text_log_alone": True}
print(json.dumps({"identity": "agent-task:lean433-publication-audit", "status": "STATIC_CHECKS_PASS_PROTOCOL_NOT_ADMITTED",
                  "input_bundle_digest": INPUTS, "input_bundle_raw_sha256": sha(packet_path.read_bytes()),
                  "attempt": ATTEMPT, "candidate_source_sha256": sha(source), "candidate_manifest_raw_sha256": sha((attempt / "candidates.json").read_bytes()),
                  "candidate_helper_raw_sha256": sha(helper.read_bytes()),
                  "sealed_original_inputs_and_helpers": sealed_bindings,
                  "compile_log_observations_not_independent_execution": logs,
                  "harness_eight_theorems_exactly_reconstructed_from_original_targets_and_selected_proofs": True,
                  "unchanged_course_proofs": (["expansion", "factorization", "root"] if ATTEMPT == "001" else ["expansion", "root"]),
                  "focused_harness_imports_are_union_not_protocol_replay": imports,
                  "repairs": observations, "Lean_invoked": False, "independently_reexecuted_compile": False,
                  "parent_focused_screen_exit_zero": ATTEMPT == "002",
                  "strict_protocol_or_controls_passed": False, "current_benchmark_pass": False}, indent=2, ensure_ascii=False))
