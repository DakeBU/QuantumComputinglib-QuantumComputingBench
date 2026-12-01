"""Actual bounded focused screening; not a per-task authored protocol receipt."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time

COMMIT = "32a5cc29db08839cd2429e0d60ad3a386c4223d7"
PROOF = "88a2b07ab6ca13e7c19c4e84ef80660f724d20d438ca7b27770298c5c5cf305e"
SOURCE = "fcbc5c535b5b9fcf75f166c6da0683916cf33fdb910f57bea6ca006de6a5bc55"
NAMES = {"repair_b0c5d76c", "repair_c947872c", "repair_d883d091", "repair_badaa09e",
         "qcb_step_expansion", "qcb_step_rank_bridge", "qcb_step_factorization", "qcb_step_root"}
APPROVED = {"propext", "Classical.choice", "Quot.sound"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--lake", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, candidate, out = args.root.resolve(), args.candidate.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(root / "website/scripts"))
    from proof_inputs import proof_input_digest
    git = lambda *a: subprocess.check_output(["git", "-C", str(root), *a], timeout=30).decode().strip()
    assert git("rev-parse", "HEAD") == COMMIT and not git("status", "--porcelain", "--untracked-files=no")
    assert proof_input_digest(root) == PROOF and sha(candidate.read_bytes()) == SOURCE
    gate_raw = (root / "_out/lean-gate.json").read_bytes()
    gate = json.loads(gate_raw)
    assert gate["passed"] and gate["commit"] == COMMIT and gate["proofInputsSha256"] == PROOF
    providers = {".lake/build/lib/lean/QuantumBlockEncoding/" + n + ".olean":
                 sha((root / (".lake/build/lib/lean/QuantumBlockEncoding/" + n + ".olean")).read_bytes())
                 for n in ("TensorTrainCanonical", "HermiteCutRank")}

    def scrub(value):
        result = str(value)
        for path, label in ((candidate.parent, "<candidate>"), (root, "<runtime>"),
                            (args.lake.resolve().parent.parent, "<lean-runtime>")):
            result = result.replace(str(path), label).replace(path.as_posix(), label)
        return result

    started = time.monotonic()
    command = [str(args.lake.resolve()), "env", "lean", "-M2048", "-j1", str(candidate)]
    completed = subprocess.run(command, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180)
    raw_output = completed.stdout
    observed = {}
    for name, axioms in re.findall(r"'([^']+)' depends on axioms: \[([^]]*)\]", raw_output.decode("utf-8", errors="replace")):
        assert name not in observed
        observed[name] = [x.strip() for x in axioms.split(",") if x.strip()]
    unchanged = (sha(candidate.read_bytes()) == SOURCE and proof_input_digest(root) == PROOF
                 and git("rev-parse", "HEAD") == COMMIT
                 and not git("status", "--porcelain", "--untracked-files=no")
                 and all(sha((root / p).read_bytes()) == value for p, value in providers.items()))
    passed = completed.returncode == 0 and unchanged and set(observed) == NAMES and all(set(a) <= APPROVED for a in observed.values())
    public_output = scrub(raw_output.decode("utf-8", errors="replace")).encode("utf-8")
    (out / "compile.sanitized.log").write_bytes(public_output)
    result = {"schema_version": "qcb.actual_reference_repair_focused_screen.v1",
              "status": "FOCUSED_SCREEN_PASSED" if passed else "FOCUSED_SCREEN_FAILED",
              "actual_exit_code": completed.returncode, "actual_command": [scrub(x) for x in command],
              "elapsed_seconds": time.monotonic() - started, "source_sha256": SOURCE,
              "runtime_commit": COMMIT, "proof_inputs_sha256_before_after": PROOF,
              "repository_gate_sha256_raw": sha(gate_raw), "own_provider_sha256_raw_before_after": providers,
              "inputs_and_providers_unchanged": unchanged, "axiom_observations": observed,
              "helper_sha256_raw": sha(Path(__file__).read_bytes()), "compiler_log_sha256_raw": sha(raw_output),
              "sanitized_log_sha256": sha(public_output), "union_imports": True,
              "per_task_import_dependency_protocol_replayed": False,
              "isolated": False, "provider_cache_inherited": True,
              "current_benchmark_pass": False, "old_files_modified": False,
              "boundary": "Focused candidate screen only. Distinct source review and strict per-task submission/final/control replays remain required."}
    with (out / "receipt.json").open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "actual_exit_code", "current_benchmark_pass")}))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
