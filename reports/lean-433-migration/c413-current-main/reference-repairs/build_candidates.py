"""Prepare bounded reference-proof successors, never change a frozen task."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

EXPECTED = {
    "b0c5d76c-2aa7-4818-8009-c451c9c1081a": ("f8001d5a18f99b206a57fb3129949991e59d6a68af6d4765ab7c61de2624ca21", 1),
    "c947872c-f1ae-4f09-9ff9-0d535c93b11c": ("8a7a228ee2d43220eef70769d1a94c57632dba176f6e8eff7a8fcd8fd0b7db5d", 2),
    "d883d091-46d3-4f97-9dd7-b560d53238f0": ("5995b47e2a7b832e68628f9558570f5f4a44ea49c837eb1fd2f80ad950409895", 1),
    "badaa09e-22b6-482f-b277-b0ab8c1f28e7": ("f6e062201456df8d4f130852a6f822938302bb1746601d3c525324690a9f6e6a", None),
}
RUNTIME = "32a5cc29db08839cd2429e0d60ad3a386c4223d7"
INPUTS = "497a3542d32b81b262381b4d80e01a69cdc6da378d32371b036c29ca06255a80"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def repaired_proof(probe_id, original):
    expected, width = EXPECTED[probe_id]
    if sha(original.encode()) != expected:
        raise ValueError("Unknown original proof; no speculative repair")
    if width is not None:
        old = "      fin_cases c\n      norm_num [A, Matrix.mul_apply, Matrix.transpose_apply,"
        new = ("      fin_cases c\n"
               f"      change (∑ out : Fin 2 × Fin {width}, A 0 out * A 0 out) = 1\n"
               "      norm_num [A, Matrix.mul_apply, Matrix.transpose_apply,")
        if original.count(old) != 1:
            raise ValueError("Unexpected finite Gram proof topology")
        result = original.replace(old, new)
        result = result.replace("Fintype.sum_prod_type, Fin.sum_univ_two]",
                                "Fintype.sum_prod_type, Fin.sum_univ_two, Fin.sum_univ_one]", 1)
    else:
        old = "      Matrix.one_apply]\n  exact"
        if original.count(old) != 1:
            raise ValueError("Unexpected inverse proof topology")
        result = original.replace(old, "      Matrix.one_apply]\n    rfl\n  exact")
    if any(word in result.split() for word in ("sorry", "admit", "axiom")):
        raise ValueError("Forbidden shortcut")
    return result


RANK_PROOF = """by
  intro α β inst d F h
  obtain ⟨A, B, hAB⟩ := h
  have hmul : F = A * B := by
    ext x y
    rw [Matrix.mul_apply]
    exact hAB x y
  rw [hmul]
  simpa using (Matrix.rank_mul_le_left A B).trans (Matrix.rank_le_card_width A)"""

FACTOR_PROOF = """by
  intro α β p d hd row col
  refine ⟨(fun x i => (Polynomial.taylor (row x) p).coeff (i : ℕ)),
    (fun i y => col y ^ (i : ℕ)), ?_⟩
  intro x y
  exact qcb_step_expansion p d hd row col x y"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--learning-context", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root, contexts, output = args.root.resolve(), args.learning_context.resolve(), args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(root / "benchmarks/quantumcomputingbench/src"))
    from qcb_core import digest
    raw_inputs = (root / "benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1/inputs/reference-inputs.json").read_bytes()
    packet = json.loads(raw_inputs)
    contents = dict(packet)
    claimed = contents.pop("input_bundle_digest")
    assert claimed == digest(contents) == INPUTS
    cases = {c["probe_id"]: c for c in packet["scopes"]["learning-validity"]["cases"]}
    repairs, declarations = [], []
    for probe_id in EXPECTED:
        context_raw = (contexts / (probe_id + "-repair-context.json")).read_bytes()
        context = json.loads(context_raw)
        task = context["runtime_task"]
        assert task == cases[probe_id]["task"] and task["library_revision"] == RUNTIME
        assert digest(task) == context["runtime_task_hash"]
        original = context["original_reference_proof"]
        assert original == cases[probe_id]["references"]["assessment_root"]
        new = repaired_proof(probe_id, original)
        repairs.append({"scope": "learning-validity", "probe_id": probe_id,
                        "node_id": "assessment_root", "runtime_task": deepcopy(task),
                        "runtime_task_hash": digest(task), "failure_context_sha256": sha(context_raw),
                        "original_proof": original, "original_proof_sha256": sha(original.encode()),
                        "candidate_proof": new, "candidate_proof_sha256": sha(new.encode()),
                        "changed_task_fields": [], "status": "CANDIDATE_NOT_COMPILED"})
        declarations.append("theorem repair_" + probe_id[:8] + " : " + task["nodes"][0]["target"] + " :=\n" + new)
    case = next(c for c in packet["scopes"]["course-v1"]["cases"] if c["task"]["core_id"] == "qcb-core-sp-114")
    assert sha(case["references"]["rank_bridge"].encode()) == "bf0b817ecc006f10c0ce7b41b36db2b2a93583260c3a25f319cfeaafb65070f6"
    repairs.append({"scope": "course-v1", "core_id": "qcb-core-sp-114", "node_id": "rank_bridge",
                    "runtime_task": deepcopy(case["task"]), "runtime_task_hash": digest(case["task"]),
                    "original_proof": case["references"]["rank_bridge"], "candidate_proof": RANK_PROOF,
                    "original_proof_sha256": sha(case["references"]["rank_bridge"].encode()),
                    "candidate_proof_sha256": sha(RANK_PROOF.encode()), "changed_task_fields": [],
                    "status": "CANDIDATE_NOT_COMPILED"})
    assert sha(case["references"]["factorization"].encode()) == "2fdc8a846e5b82791973e8f3ff5c9c6ff31ff469d9d5fc26467d2ba0c5a3e5a8"
    repairs.append({"scope": "course-v1", "core_id": "qcb-core-sp-114", "node_id": "factorization",
                    "runtime_task": deepcopy(case["task"]), "runtime_task_hash": digest(case["task"]),
                    "original_proof": case["references"]["factorization"], "candidate_proof": FACTOR_PROOF,
                    "original_proof_sha256": sha(case["references"]["factorization"].encode()),
                    "candidate_proof_sha256": sha(FACTOR_PROOF.encode()), "changed_task_fields": [],
                    "status": "CANDIDATE_NOT_COMPILED"})
    by_id = {n["id"]: n for n in case["task"]["nodes"]}
    for key in ("expansion", "rank_bridge", "factorization", "root"):
        proof = RANK_PROOF if key == "rank_bridge" else FACTOR_PROOF if key == "factorization" else case["references"][key]
        declarations.append("theorem qcb_step_" + key + " : " + by_id[key]["target"] + " :=\n" + proof)
    imports = sorted({m for repair in repairs for m in repair["runtime_task"]["imports"]})
    source = "import Lean\n" + "\n".join("import " + m for m in imports) + "\nopen scoped BigOperators\nuniverse u v\n\n"
    source += "\n\n".join(declarations) + "\n\n"
    for name in ["repair_" + p[:8] for p in EXPECTED] + ["qcb_step_" + k for k in ("expansion", "rank_bridge", "factorization", "root")]:
        source += "#print axioms " + name + "\n"
    with (output / "Candidates.lean").open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(source)
    result = {"schema_version": "qcb.reference_compatibility_repair_candidates.v1",
              "status": "CANDIDATE_NOT_COMPILED", "current_benchmark_pass": False,
              "runtime_revision": RUNTIME, "input_bundle_digest": INPUTS,
              "helper_sha256": sha(Path(__file__).read_bytes()), "source_sha256": sha(source.encode()),
              "repairs": repairs, "old_inputs_modified": False,
              "boundary": "Proof terms only; all targets/tasks unchanged. Focused compilation, distinct semantic review and actual strict protocol replays remain mandatory."}
    with (output / "candidates.json").open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "repair_count": len(repairs), "source_sha256": result["source_sha256"]}))


if __name__ == "__main__":
    main()
