"""Kernel-bind a saved three-wire physical gate list, then replay it from |000>."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = PACKET.parents[2]
sys.path.insert(0, str(ROOT))
from website.scripts.proof_inputs import proof_input_digest

BASE = "8c601e5cc379be62d1d687669c35f39f12c43fdc"
CONTEXT = "c35a4679064fc5bcafcbcd3a1245c0d536efcea016750e23aaa68fa658f9f2c2"
CONTRACT = "9dafa64c29c4df588b53473afc62733b7b768b675dfd8fc0068fb838c071033f"
OWNERS = ("LatticeRotationTree", "TensorTrainWord", "PrimitiveWireRename")
TRACE = HERE / "three-wire-trace.json"
TOL = 1e-12


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def checked(raw):
    doc = json.loads(raw)
    require(set(doc) == {"width", "cases", "angle_nodes_after_seven_leaves", "chronological_gates"}
            and type(doc["width"]) is int and doc["width"] == 3, "not the three-wire packet")
    require(set(doc["cases"]) == {"mixed", "disjoint"}, "missing or extra fixture")
    for case in doc["cases"].values():
        cdf, leaves = case["cdf"], case["right_fractions"]
        require(set(case) == {"cdf", "right_fractions"} and len(cdf) == 9 and
                all(type(v) is int for v in cdf) and cdf == sorted(cdf) and cdf[0] < cdf[-1],
                "invalid cumulative weights")
        require(len(leaves) == 7 and all(type(n) is int and type(d) is int and
                0 <= n <= d and d > 0 for n, d in leaves), "invalid right fractions")
    ops = doc["angle_nodes_after_seven_leaves"]
    for i, (op, a, b) in enumerate(ops, 7):
        require(op in ("halfAdd", "halfSub") and type(a) is int and type(b) is int
                and 0 <= a < i and 0 <= b < i, "invalid angle DAG")
    require(doc["chronological_gates"], "empty trace")
    for op, a, b in doc["chronological_gates"]:
        require(type(a) is int and type(b) is int and 0 <= a < 3 and
                ((op == "cx" and 0 <= b < 3 and b != a) or
                 (op == "ry" and 0 <= b < 7 + len(ops))), "invalid gate")
    return doc


def render(doc):
    # Render DATA, never user-supplied Lean code. Only whitelisted op names
    # and validated integers can appear. The two equalities inspect syntax,
    # not merely equality of evaluated angles or the prepared columns.
    lines = ["import Contract", "open QuantumBlockEncoding QuantumBlockEncoding.LatticeCDF",
             "set_option maxRecDepth 8192", "set_option maxHeartbeats 2400000"]
    leaves = " ".join("a" + str(i) for i in range(7))
    raw_leaves = " ".join("raw" + str(i) for i in range(7))
    lines += [f"private def placed ({leaves} : ExactAngle) : PrimitiveCircuit 3 :="]
    for i, (op, left, right) in enumerate(doc["angle_nodes_after_seven_leaves"], 7):
        lines += [f"  let a{i} : ExactAngle := .{op} a{left} a{right}"]
    gates = [f".ry {a} a{b}" if op == "ry" else f".cx {a} {b} (by decide)"
             for op, a, b in doc["chronological_gates"]]
    lines += ["  [" + ", ".join(gates) + "]"]
    for name, case in doc["cases"].items():
        lines += [f"namespace Fixture_{name}", "private def F : Nat → ℚ"]
        lines += [f"  | {i} => {x}" for i, x in enumerate(case["cdf"][:-1])]
        lines += [f"  | _ => {case['cdf'][-1]}"]
        for i, (num, den) in enumerate(case["right_fractions"]):
            level = (i + 1).bit_length() - 1
            prefix = i + 1 - (1 << level)
            child_width = 1 << (2 - level)
            lo = 2 * prefix * child_width
            mid, hi = lo + child_width, lo + 2 * child_width
            bits = "(fun i => Fin.elim0 i)"
            for k in range(level):
                bits = f"(Fin.cons {(prefix >> k) & 1} {bits})"
            lines += [f"private noncomputable def a{i} : ExactAngle :=",
                      f"  .real (2 * Real.arcsin (Real.sqrt ((({num} / {den} : ℚ) : ℝ))))",
                      f"private noncomputable def raw{i} := angles 3 F {level} {bits}",
                      f"private theorem leaf{i} : raw{i} = a{i} := by",
                      "  apply congrArg (fun p : ℚ => ExactAngle.real (2 * Real.arcsin (Real.sqrt (p : ℝ))))",
                      f"  change (F {hi} - F {mid}) / (F {hi} - F {lo}) = _",
                      "  norm_num [F]"]
        lines += [f"theorem trace_eq : circuit 3 F = placed {leaves} := by",
                  f"  change placed {raw_leaves} = _",
                  "  rw [" + ", ".join(f"leaf{i}" for i in range(7)) + "]", "#print axioms trace_eq",
                  f"end Fixture_{name}"]
    return "\n".join(lines) + "\n"


def evolve(case, doc, reverse_wires=False):
    # No compilation or logical multiplexor here: each individual gate in the
    # saved list acts on pairs of amplitudes indexed by the PUBLIC binary index.
    state = [1+0j] + [0j] * 7
    values = [2 * math.asin(math.sqrt(n / d)) for n, d in case["right_fractions"]]
    for op, left, right in doc["angle_nodes_after_seven_leaves"]:
        v, w = values[left], values[right]
        values.append((v + w if op == "halfAdd" else v - w) / 2)
    wire = (lambda i: 2 - i) if reverse_wires else (lambda i: i)
    for op, a, b in doc["chronological_gates"]:
        if op == "cx":
            target = 1 << wire(b)
            for j in range(8):
                if j & (1 << wire(a)) and not j & target:
                    state[j], state[j | target] = state[j | target], state[j]
        else:
            target = 1 << wire(a)
            c, s = math.cos(values[b] / 2), math.sin(values[b] / 2)
            for j in range(8):
                if not j & target:
                    u, v = state[j], state[j | target]
                    state[j], state[j | target] = c*u - s*v, s*u + c*v
    return state


def errors(actual, target):
    return max(abs(a-b) for a, b in zip(actual, target, strict=True))


def simulate(doc):
    result = {}
    for name, case in doc["cases"].items():
        cdf = case["cdf"]
        target = [math.sqrt((b-a)/(cdf[-1]-cdf[0])) for a, b in zip(cdf, cdf[1:])]
        actual = evolve(case, doc)
        err = errors(actual, target)
        require(err <= TOL, "phase-sensitive first-column mismatch: " + name)
        result[name] = {"max_complex_amplitude_error": err}
        if name == "disjoint":
            wrong = evolve(case, doc, reverse_wires=True)
            supp = lambda vec: [j for j, a in enumerate(vec) if abs(a) > TOL]
            require(supp(target) == [1, 6] and supp(wrong) == [3, 4], "not the disjoint control")
            # A phase-only error has identical probabilities. It must fail the
            # same componentwise comparator (no fit of a global phase).
            flipped = actual.copy()
            flipped[1] *= -1
            require(errors(flipped, target) > 1 and errors(wrong, target) > 0.7,
                    "weak reversal or phase control")
            result[name].update(unplaced_support=supp(wrong), target_support=supp(target),
                                unplaced_max_error=errors(wrong, target),
                                wrong_phase_max_error=errors(flipped, target))
    return result


def check(provider, trace_path=TRACE):
    raw = trace_path.read_bytes()
    doc = checked(raw)
    rendered = render(doc).encode("utf-8")
    contract = PACKET / "Contract.lean"

    def run(cmd, env=None):
        p = subprocess.run(cmd, cwd=provider, env=env, encoding="utf-8", stdout=subprocess.PIPE)
        if p.returncode != 0:
            raise RuntimeError(f"{Path(cmd[0]).name} exited {p.returncode}:\n{p.stdout.strip()}")
        return p.stdout.strip()

    def inputs():
        require(digest(contract.read_bytes()) == CONTRACT, "contract not the pinned bytes")
        require(proof_input_digest(provider) == CONTEXT == proof_input_digest(ROOT),
                "provider/checkout not the sealed library and toolchain inputs")

    inputs()
    git_path = contract.relative_to(ROOT).as_posix()
    pinned_bytes = subprocess.check_output(["git", "cat-file", "blob", BASE + ":" + git_path], cwd=ROOT)
    require(digest(pinned_bytes) == CONTRACT, "packet commit does not contain the pinned contract")
    version = run(["lake", "env", "lean", "--version"])
    require("version 4.33.0, " in version and "commit d8b18978322de05a8f3dba51ef03cf5461676c17," in version,
            "unexpected Lean provider")
    # Lake's incremental check is required even for a prewarmed provider.
    run(["lake", "build", *["QuantumBlockEncoding." + m for m in OWNERS]])
    prefix = Path(run(["lake", "env", "lean", "--print-prefix"]))
    lean = prefix / "bin" / ("lean.exe" if os.name == "nt" else "lean")
    paths = run(["lake", "env", sys.executable, "-c", "import os; print(os.environ['LEAN_PATH'])"])
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        env = dict(os.environ, LEAN_PATH=str(work) + os.pathsep + paths)
        src = work / "GateBinding.lean"
        src.write_bytes(rendered)
        dependencies = {}
        for file, root, imports in [(contract, PACKET, OWNERS), (src, work, ("Contract",))]:
            deps = [Path(p).resolve() for p in run([lean, "--deps", file], env).splitlines()]
            for name in imports:
                folder = work if name == "Contract" else provider / ".lake/build/lib/lean/QuantumBlockEncoding"
                path = (folder / (name + ".olean")).resolve()
                require(path.is_file() and [p for p in deps if p.name == path.name] == [path],
                        "missing/shadowed import: " + name)
                dependencies[name] = digest(path.read_bytes())
            log = run([lean, "-j1", "--root", root, "-o", work / (file.stem + ".olean"), file], env)
        axioms = {}
        for name in doc["cases"]:
            observations = re.findall(rf"'Fixture_{name}\.trace_eq' (?:does not depend on any axioms|"
                                      r"depends on axioms: \[([^\]]*)\])", log)
            require(len(observations) == 1, "missing or duplicate trace binding: " + name)
            axioms[name] = sorted(s.strip() for s in observations[0].split(",") if s.strip())
            require(set(axioms[name]) <= {"propext", "Classical.choice", "Quot.sound"},
                    "unverified trace binding: " + name)
        require(src.read_bytes() == rendered, "binding changed during compile")
    result = simulate(doc)
    inputs()
    require(trace_path.read_bytes() == raw, "trace changed during check")
    return {"status": "bounded_kernel_bound_primitive_replay_pass", "packet_commit": BASE,
            "contract_sha256": CONTRACT, "proof_inputs_sha256": CONTEXT,
            "provider_commit": run(["git", "rev-parse", "HEAD"]), "lean": version,
            "import_olean_sha256": dependencies, "trace_sha256": digest(raw), "binding_axioms": axioms,
            "backend": "Python standard-library statevector, no phase fit", "python": sys.version.split()[0],
            "rendered_binding_sha256": digest(rendered), "gates_per_case": len(doc["chronological_gates"]),
            "max_allowed_amplitude_error": TOL, "cases": result,
            "uniform_extraction_or_precision_certificate": False, "production_admission": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", type=Path, default=ROOT)
    parser.add_argument("--trace", type=Path, default=TRACE)
    args = parser.parse_args()
    print(json.dumps(check(args.provider.resolve(), args.trace.resolve()), indent=2))
