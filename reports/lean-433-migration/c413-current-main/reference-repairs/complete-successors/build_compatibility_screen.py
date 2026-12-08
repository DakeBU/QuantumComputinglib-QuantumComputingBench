"""Cheap positive-proof preflight only; union imports are NOT task qualification."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import sys


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--candidate-inputs", type=Path)
    args = parser.parse_args()
    root, out = args.root.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(root / "benchmarks/quantumcomputingbench/src"))
    from qcb_core import digest
    from qcb_proof_session import validate_task
    raw = (root / "benchmarks/quantumcomputingbench/manifests/runtime-lean433-v1/inputs/reference-inputs.json").read_bytes()
    packet = json.loads(raw); payload = dict(packet); claimed = payload.pop("input_bundle_digest")
    assert digest(payload) == claimed == "497a3542d32b81b262381b4d80e01a69cdc6da378d32371b036c29ca06255a80"
    candidate_input_sha = None
    if args.candidate_inputs:
        candidate_raw = args.candidate_inputs.read_bytes()
        candidate_input_sha = sha(candidate_raw)
        assert candidate_input_sha == "4019c2616ba98b4f4de443070e0a37c21b654b5c9a561ed422d81b3896489de0"
        candidate = json.loads(candidate_raw); candidate_payload = dict(candidate)
        assert candidate_payload.pop("candidate_input_bundle_digest") == digest(candidate_payload)
        assert candidate["source_input_bundle_digest"] == claimed
        for scope, value in packet["scopes"].items():
            if value["kind"] != "authored_reference_cases":
                assert candidate["scopes"][scope] == value
                continue
            old_cases, new_cases = value["cases"], candidate["scopes"][scope]["cases"]
            assert len(old_cases) == len(new_cases)
            for old, new in zip(old_cases, new_cases):
                old_rest, new_rest = deepcopy(old), deepcopy(new)
                for field in ("references", "controls", "allowed_proofs"):
                    old_rest.pop(field, None); new_rest.pop(field, None)
                assert old_rest == new_rest
        packet = candidate
    cases = [(scope, case) for scope, value in packet["scopes"].items() if value["kind"] == "authored_reference_cases" for case in value["cases"]]
    assert len(cases) == 45
    imports = sorted({m for _, case in cases for m in case["task"]["imports"]})
    universes = sorted({u for _, case in cases for u in case["task"].get("universe_parameters", [])})
    assert all(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", u) for u in universes)
    lines = ["import Lean", *["import " + m for m in imports], "open scoped BigOperators", "universe " + " ".join(universes), ""]
    ledger = []

    def emit(scope, index, case, category, key, target, proof, name):
        assert isinstance(proof, str) and proof.strip()
        start = len(lines) + 1
        lines.extend(["set_option maxHeartbeats 400000 in", "theorem " + name + " : " + target + " :=", *proof.splitlines(), ""])
        ledger.append({"scope": scope, "case_index": index, "core_id": case["task"]["core_id"],
                       "task_hash": digest(case["task"]), "category": category, "key": key,
                       "source_lines": [start, len(lines)], "proof_sha256": sha(proof.encode()), "name": name})

    for index, (scope, case) in enumerate(cases):
        task = validate_task(case["task"])
        assert digest(task) == case["task_pair"]["runtime_task_hash"]
        nodes = {n["id"]: n for n in task["nodes"]}
        namespace = "QCBCompatPreflight.Case" + str(index)
        lines.append("namespace " + namespace + ".DAG")
        pending, done = dict(nodes), set()
        while pending:
            ready = [n for n in pending.values() if set(n["depends_on"]) <= done]
            assert ready
            for node in ready:
                emit(scope, index, case, "DAG", node["id"], node["target"], case["references"][node["id"]], "qcb_step_" + node["id"])
                done.add(node["id"]); del pending[node["id"]]
        lines.extend(["end " + namespace + ".DAG", ""])
        for control_index, (key, proof) in enumerate(case.get("controls", {}).items()):
            # Controls have NO lexical access to this task's helper namespace.
            # Locally declared qcb_step names in a constructed proof are valid;
            # sibling namespace isolation prevents access to the DAG helpers.
            control_namespace = namespace + ".Control" + str(control_index)
            lines.append("namespace " + control_namespace)
            emit(scope, index, case, "standalone-control", key, nodes[task["root_id"]]["target"], proof, "root")
            lines.extend(["end " + control_namespace, ""])
    source = "\n".join(lines) + "\n"
    (out / "Preflight.lean").write_text(source, encoding="utf-8", newline="\n")
    result = {"schema_version": "qcb.compatibility_preflight_input.v1", "status": "DIAGNOSTIC_NOT_RUN",
              "task_count": len(cases), "positive_declaration_count": len(ledger), "declarations": ledger,
              "source_sha256": sha(source.encode()), "input_bundle_digest": claimed,
              "candidate_input_sha256": candidate_input_sha,
              "helper_sha256": sha(Path(__file__).read_bytes()), "imports": imports,
              "current_benchmark_pass": False, "union_imports": True,
              "controls_separate_from_DAG_namespace": True, "old_files_modified": False,
              "negative_controls_omitted_intentionally": True,
              "boundary": "Error discovery only. No negative-control or fresh-final protocol gate is replaced; pass cannot qualify tasks, failure can be source/helper/environment and is not mathematical refutation."}
    with (out / "manifest.json").open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "task_count", "positive_declaration_count", "source_sha256")}))


if __name__ == "__main__":
    main()
