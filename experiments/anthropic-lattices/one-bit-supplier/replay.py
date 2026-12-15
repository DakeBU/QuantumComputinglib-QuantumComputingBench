"""Fresh experimental consumer and finite replay. Run via 'lake env python' after building imports."""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(1, str(ROOT))
from website.scripts.proof_inputs import proof_input_digest

BASE = "e6877e48176608d5791c9d348e19a119104c172d"
INPUTS = "992681930b83fb8720373887b0a24f520b3c1ce73d192bd6a03a8cd1dbd89b89"
SEAL = "f2cc052f48c0585aa69cf89c1cd90af0471858b94ebf9c20e965290f4bc8801a"
TRACE = "d77a1b178cd0a8bc1774dae72044aed88b6b3c62f4450e8d4740a1ad1716dbd9"
MODULES = ("Statement", "Endpoints", "Column", "Check", "Trace")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def snapshot():
    head = git("rev-parse", "HEAD").decode().strip()
    require(proof_input_digest(ROOT) == INPUTS, "different library inputs")
    review = (HERE / "SourceReview.md").read_bytes().replace(b"\r\n", b"\n")
    require(hashlib.sha256(review).hexdigest() == "eebd189fc4901b1f9458f3f0d5dfbedded6f924ea344c73c689bec28bd3fabd5",
            "different comparison record")
    for name in ("Packet.md", "Decoded.md"):
        path = HERE / "neutral-17" / name
        digest = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        require(digest + "  neutral-17/" + name in review.decode(), "wrong review input: " + name)
    for name in [m + ".lean" for m in MODULES] + ["screen.py", "Contract.md", "Topology.md", "TopologyReview.md"]:
        path = HERE / name
        key = path.relative_to(ROOT).as_posix()
        raw = path.read_bytes().replace(b"\r\n", b"\n")
        require(raw == git("show", BASE + ":" + key) == git("show", head + ":" + key), "unbound " + name)
        if name == "Statement.lean":
            require(hashlib.sha256(raw).hexdigest() == SEAL, "different statement seal")
    return head


def scope_probe(trace):
    """Numerical discriminator only. Reconstruct the abstract full-prefix rotation rule."""
    import numpy as np
    from qiskit.quantum_info import Operator
    from screen import load_qasm, parse_trace

    actual = Operator(load_qasm(4, parse_trace(trace)[4])).data
    # Contract A, integer counts over 16 equally likely four-coin tapes.
    weights = [1, 1, 2, 0, 2, 2, 0, 0, 2, 2, 4, 0, 0, 0, 0, 0]
    reference = np.eye(16)
    for half in (8, 4, 2, 1):
        for start in range(0, 16, 2 * half):
            mid, stop = start + half, start + 2 * half
            parent = sum(weights[start:stop])
            q = sum(weights[mid:stop]) / parent if parent else 0
            c, s = np.sqrt(1 - q), np.sqrt(q)
            lo, hi = reference[start:mid].copy(), reference[mid:stop].copy()
            reference[start:mid], reference[mid:stop] = c * lo - s * hi, s * lo + c * hi
    require(np.max(np.abs(actual[:, 0] - reference[:, 0])) < 1e-12, "prepared columns disagree")
    require(abs(actual[13, 12] - 0.5) < 1e-12 and reference[13, 12] == 0,
            "lost nonzero-input discriminator")
    print("Scope probe: input 1100, output 1101, amplitudes 1/2 vs 0 (numerical)")


def main():
    head = snapshot()
    env = os.environ.copy()
    provider = ROOT / ".lake/build/lib/lean/QuantumBlockEncoding"
    with tempfile.TemporaryDirectory(prefix="onebit-") as folder:
        out = Path(folder)
        env["LEAN_PATH"] = str(out) + os.pathsep + env["LEAN_PATH"]

        def lean(*args):
            run = subprocess.run(["lean", "-j1", *args], cwd=ROOT, env=env, stdout=subprocess.PIPE)
            if run.returncode:
                sys.stderr.write(run.stdout.decode("utf-8", errors="replace"))
                run.check_returncode()
            return run.stdout.replace(b"\r\n", b"\n")

        version = lean("--version").decode().strip()
        require("version 4.33.0," in version and "d8b18978322de05a8f3dba51ef03cf5461676c17" in version,
                "expected pinned Lean 4.33.0")
        print("Experiment:", head, version, flush=True)

        expected = {
            "Statement": [provider / "LatticeCDF.olean", provider / "PrimitiveDepthBound.olean"],
            "Endpoints": [out / "Statement.olean"], "Column": [out / "Endpoints.olean"],
            "Check": [out / "Column.olean"], "Trace": [out / "Statement.olean"],
        }
        bound = {}
        for module in MODULES:
            source = HERE / (module + ".lean")
            deps = [Path(line).resolve() for line in lean("--deps", source).decode().splitlines()]
            for wanted in expected[module]:
                require([d for d in deps if d.name == wanted.name] == [wanted.resolve(strict=True)],
                        "wrong provider for " + module)
                digest = hashlib.sha256(wanted.read_bytes()).hexdigest()
                require(bound.setdefault(wanted, digest) == digest, "provider changed: " + wanted.name)
            args = ["--root=" + str(HERE)]
            if module == "Trace":
                trace = lean(*args, "--run", source)
                require(hashlib.sha256(trace).hexdigest() == TRACE, "different emitted gates")
                from screen import screen
                screen(trace)
                scope_probe(trace)
            else:
                result = lean(*args, "-o", out / (module + ".olean"), source).decode()
                emitted = out / (module + ".olean")
                bound[emitted] = hashlib.sha256(emitted.read_bytes()).hexdigest()
                if module == "Check":
                    matches = re.findall(r"'QuantumBlockEncoding\.OneBitSupplier\.(\w+)' depends on axioms: \[([^\]]+)\]", result)
                    require(sorted(k for k, _ in matches) == ["cdf_ok", "column", "resources", "window_ok"],
                            "incomplete root audit")
                    for name, axioms in matches:
                        require(set(a.strip() for a in axioms.split(",")) == {"propext", "Classical.choice", "Quot.sound"},
                                "changed axioms: " + name)
                    print(result.strip())
            print(module, "OK", flush=True)
        for path, digest in bound.items():
            require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, "provider changed: " + path.name)
        require(snapshot() == head, "inputs moved during replay")
        print("PASS: experimental consumer, not publication or upstream replay")


if __name__ == "__main__":
    main()
