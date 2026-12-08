"""Focused ideal-CDF replay; an observation, not a publication/admission gate."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from tools.proof_trust import scan_lean_source
from website.scripts.proof_inputs import proof_input_digest

FILES = ("Contract", "IdealColumn", "ContractTests", "RootGate", "ReferenceCounts")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(test, message):
    if not test:
        raise ValueError(message)


def observed_axioms(name, log):
    found = re.findall(r"'" + re.escape(name) + r"' depends on axioms: \[([^\]]*)\]", log)
    require(len(found) == 1, "no unique axiom observation for " + name)
    axioms = sorted(a.strip() for a in found[0].split(",") if a.strip())
    require(set(axioms) <= {"propext", "Classical.choice", "Quot.sound"}, "unauthorized axiom")
    return axioms


def check(provider):
    def run(args, env=None):
        return subprocess.run(args, cwd=provider, env=env, text=True, encoding="utf-8",
                              check=True, stdout=subprocess.PIPE).stdout.strip()

    def source_hashes():
        return {n: digest(HERE / (n + ".lean")) for n in FILES}

    before = source_hashes()
    seal = json.loads((HERE / "statement-seal.json").read_bytes())
    contract = (HERE / "Contract.lean").read_bytes()
    region = contract[contract.index(b"#check "):contract.index(b"-- SEALED STATEMENT END")]
    require(before["Contract"] == seal["contract_sha256_raw"]
            and hashlib.sha256(region).hexdigest() == seal["signature_sha256_raw"], "stale seal")
    for n in FILES:
        f = HERE / (n + ".lean")
        require(not scan_lean_source(f, f.read_text(encoding="utf-8")), "proof trust marker: " + n)
    inputs = proof_input_digest(ROOT)
    require(proof_input_digest(provider) == inputs, "different provider proof context")
    version = run(["lake", "env", "lean", "--version"])
    require("version 4.33.0," in version, "expected Lean 4.33.0")
    lean = Path(run(["lake", "env", "lean", "--print-prefix"])) / "bin" / ("lean.exe" if os.name == "nt" else "lean")
    owners = ("LatticeRotationTree", "TensorTrainWord", "PrimitiveWireRename")
    run(["lake", "build", *["QuantumBlockEncoding." + n for n in owners]])
    paths = run(["lake", "env", sys.executable, "-c", "import os; print(os.environ['LEAN_PATH'])"])
    with tempfile.TemporaryDirectory() as directory:
        out = Path(directory)
        env = dict(os.environ, LEAN_PATH=str(out) + os.pathsep + paths)
        for n, imports in (("Contract", owners), ("IdealColumn", ("Contract",)),
                           ("ContractTests", ("Contract",)), ("RootGate", ("IdealColumn",)),
                           ("ReferenceCounts", ("Contract",))):
            src = HERE / (n + ".lean")
            deps = [Path(s).resolve() for s in run([lean, "--deps", src], env).splitlines()]
            for imported in imports:
                expected = ((provider / ".lake/build/lib/lean/QuantumBlockEncoding")
                            if imported in owners else out) / (imported + ".olean")
                require(expected.is_file() and [p for p in deps if p.name == expected.name] ==
                        [expected.resolve()], "missing, shadowed or duplicate provider: " + imported)
            log = run([lean, "-j1", "--root", HERE, "-o", out / (n + ".olean"), src], env)
            if n == "RootGate":
                axioms = observed_axioms("QuantumBlockEncoding.LatticeCDF.ideal_firstColumn", log)
            elif n == "ReferenceCounts":
                count_axioms = observed_axioms("QuantumBlockEncoding.LatticeCDF.reference_gate_counts", log)
    require(before == source_hashes() and inputs == proof_input_digest(provider) == proof_input_digest(ROOT),
            "source changed during replay")
    return {"status":"proved_locally_ideal_first_column", "version":version, "sources_sha256":before,
            "provider_commit":run(["git", "rev-parse", "HEAD"]), "provider_proof_inputs_sha256":inputs,
            "axioms":axioms, "reference_counts_axioms":count_axioms,
            "resource_scope":"exact RY/CX counts of the emitted unoptimized list only",
            "finite_precision_or_polynomial_cost_certificate":False, "production_admission":False}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--provider", type=Path, default=ROOT)
    print(json.dumps(check(cli.parse_args().provider.resolve()), indent=2))
