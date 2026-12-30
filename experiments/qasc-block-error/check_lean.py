"""Rebuild the staged consumer and audit its declared roots in a fresh directory."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import re
import subprocess

HERE = Path(__file__).resolve().parent
EXACT = HERE.parent / "qasc-ch9" / "ExactConsumer.lean"
DIGEST = "cc07aed9366c36ff665e5d52d9d0b97baab399a90fcc7e681884d4a9d984e412"
MODULES = ("CleanProbability", "ApproximateConsumer", "ConditionalGeometry",
           "JointGeometry", "ConditionalConsumer", "MeasuredChecks",
           "FreshRetries", "RetryRecycle", "RetryConsumer")
ROOTS = {
    "exactConsumer", "normalized_vector_weight",
    "cleanOutput_weight_add_rejected", "cleanOutput_probability_le_one",
    "target_norm_le", "approximateConsumer", "conditionalConsumer", "observedConsumer",
    "Fresh.impossible", "Fresh.capped_sum", "retryConsumer", "recycleContrast",
}
PERMITTED = {"propext", "Classical.choice", "Quot.sound"}


def main():
    if sha256(EXACT.read_bytes()).hexdigest() != DIGEST:
        raise SystemExit("Recheck the exact consumer against LeanContract.md.")
    if not os.environ.get("LEAN_PATH"):
        raise SystemExit("Run this script under lake env from the repository root.")
    roots = set()
    with TemporaryDirectory(prefix="qasc-") as tmp:
        imports = [os.path.abspath(p) for p in os.environ["LEAN_PATH"].split(os.pathsep) if p]
        env = dict(os.environ, LEAN_PATH=os.pathsep.join([tmp, *imports]))
        for path in [EXACT, *(HERE / (m + ".lean") for m in MODULES)]:
            cmd = ["lean", "-DwarningAsError=true", "-o", str(Path(tmp) / (path.stem + ".olean")),
                   path.name]
            result = subprocess.run(cmd, cwd=path.parent, env=env, encoding="utf-8",
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if result.returncode:
                raise SystemExit(result.stdout or f"Failed to build {path.name}")
            print("Checked", path.name, flush=True)
            for name, deps in re.findall(
                    r"'QuantumBlockEncoding\.QASCChapter9\.([\w.]+)' depends on axioms:\s*\[([^\]]*)\]",
                    result.stdout):
                if {x.strip() for x in deps.split(",")} - PERMITTED:
                    raise SystemExit(f"Unexpected axioms for {name}: {deps}")
                roots.add(name)
    if roots != ROOTS:
        raise SystemExit(f"Review unexpected or missing roots: {sorted(roots ^ ROOTS)}")
    print(f"Checked axiom dependencies of {len(roots)} roots.")


if __name__ == "__main__":
    main()
