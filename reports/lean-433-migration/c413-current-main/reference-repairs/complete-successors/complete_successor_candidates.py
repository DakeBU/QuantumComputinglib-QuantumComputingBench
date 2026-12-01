"""Prepare exact additional stale-control repairs; never edit historical inputs."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

EXTRA = {
    ("course-v1", "qcb-core-sp-114", "controls", "constructed_whole_root"): "af0689d73114a8ab9ae92d7b35dd377ed7459995589b474874e882828b6afe6b",
    ("course-v2", "qcb-core-sp-120", "controls", "constructed_whole_root"): "197a60958561c7995dcdbda9586706df7b4da9d943f505e461c03902d78cd702",
    ("course-v4", "qcb-core-be-104", "references", "be104_compiler"): "a1bbc9c335ac74d7a68c485f768a840a0659fcb54e49b07a8b21dabda9503bd5",
    ("course-v4", "qcb-core-be-104", "controls", "constructed_whole_root"): "6efd247f7e0bb53492abc7acf4fae8fdc89c3ed49a9e2a9d21fbdc57f517b4ac",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def patch_extra(key, proof):
    assert sha(proof.encode()) == EXTRA[key]
    if key[1] == "qcb-core-sp-114":
        old_hf = "    simpa only [Matrix.mul_apply, A, B] using (he x y)"
        assert proof.count(old_hf) == 1
        proof = proof.replace(old_hf, "    rw [Matrix.mul_apply]\n    exact he x y")
        old = "  refine ⟨he, ⟨A, B, hF⟩, ?_⟩\n  rw [hF]\n  simpa using (Matrix.rank_mul_le_left A B).trans (Matrix.rank_le_card_width A)"
        new = "  refine ⟨he, ⟨A, B, ?_⟩, ?_⟩\n  · intro x y\n    simpa only [A, B] using he x y\n  · rw [hF]\n    simpa using (Matrix.rank_mul_le_left A B).trans (Matrix.rank_le_card_width A)"
        assert proof.count(old) == 1
        return proof.replace(old, new)
    if key[1] == "qcb-core-sp-120":
        old = "split <;> simp [ih] <;> ring"
        assert proof.count(old) == 1
        return proof.replace(old, "by_cases h : lower + span / 2 < -1 <;> simp [h, ih] <;> ring")
    lines, count = [], 0
    for line in proof.splitlines(keepends=True):
        lines.append(line)
        if "simp [QuantumBlockEncoding.evalReversibleProgram," in line and line.rstrip().endswith("Matrix.one_apply]"):
            indent = line[:len(line) - len(line.lstrip())]
            lines.append(indent + "rfl\n")
            count += 1
    assert count == 1
    return "".join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args(); root = args.root.resolve(); out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(root / "benchmarks/quantumcomputingbench/src"))
    from qcb_core import digest
    inputs = json.loads((root / "benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1/inputs/reference-inputs.json").read_bytes())
    payload = dict(inputs); claimed = payload.pop("input_bundle_digest")
    assert digest(payload) == claimed == "497a3542d32b81b262381b4d80e01a69cdc6da378d32371b036c29ca06255a80"
    repairs = deepcopy(json.loads((here / "attempt-002/candidates.json").read_bytes())["repairs"])
    for row in repairs:
        row["category"] = "references"
        row["key"] = row["node_id"]
    search = json.loads((here / "sp120-attempt-001/candidate.json").read_bytes())
    search["category"], search["key"] = "references", "search_ledger"
    repairs.append(search)
    for key in EXTRA:
        scope, core, category, field = key
        case = next(c for c in inputs["scopes"][scope]["cases"] if c["task"]["core_id"] == core)
        old = case[category][field]; new = patch_extra(key, old)
        repairs.append({"scope": scope, "core_id": core, "category": category, "key": field,
                        "runtime_task": deepcopy(case["task"]), "runtime_task_hash": digest(case["task"]),
                        "original_proof": old, "candidate_proof": new,
                        "original_proof_sha256": sha(old.encode()), "candidate_proof_sha256": sha(new.encode()),
                        "changed_task_fields": [], "status": "CANDIDATE_NOT_COMPILED"})
    assert len(repairs) == 11
    changed = deepcopy(inputs)
    for row in repairs:
        case = next(c for c in changed["scopes"][row["scope"]]["cases"] if c["task"] == row["runtime_task"])
        assert digest(case["task"]) == row["runtime_task_hash"]
        assert case[row["category"]][row["key"]] == row["original_proof"]
        node = row["key"] if row["category"] == "references" else case["task"]["root_id"]
        allowed = case["allowed_proofs"][node]
        assert allowed.count(row["original_proof"]) == 1
        case[row["category"]][row["key"]] = row["candidate_proof"]
        allowed[allowed.index(row["original_proof"])] = row["candidate_proof"]
    changed["source_input_bundle_digest"] = changed.pop("input_bundle_digest")
    changed["schema_version"] = "qcb.compatibility_candidate_inputs.v1"
    changed["status"] = "CANDIDATE_SUCCESSORS_NOT_ADMITTED"
    changed["candidate_input_bundle_digest"] = digest(changed)
    result = {"schema_version": "qcb.complete_compatibility_successor_candidates.v1",
              "status": "CANDIDATES_NOT_COMPILED", "current_benchmark_pass": False,
              "source_input_bundle_digest": claimed, "repairs": repairs,
              "helper_sha256": sha(Path(__file__).read_bytes()), "old_files_modified": False,
              "boundary": "Eleven exact proof/allowlist substitutions only. Original tasks and controls remain archived; screening and independent review cannot replace strict per-task execution."}
    for name, value in (("repairs.json", result), ("candidate-inputs.json", changed)):
        with (out / name).open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "proof_successors": len(repairs), "repairs_file_sha256": sha((out / "repairs.json").read_bytes())}))


if __name__ == "__main__":
    main()
