"""Bind the frozen three-wire replay to the installed library, including a negative Lean control."""
import copy
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import replay_trace as old

ROOT = old.ROOT
BASE = "233cf26c1c5ce06cb966242487fba4efa75e6c72"
MOD = "QuantumBlockEncoding.LatticeCDF"
SRC = "QuantumBlockEncoding/LatticeCDF.lean"
OWNER = "a1d8e9069b09a9a58e25155b6dda0024d64afe7ecb300e9f54663c441a078be5"
INPUTS = "556e0b99c41214ce11d01962c78a15e69ce0818b4159ea474d2ddc590f8cb98e"
RENDERER = "e04af90f7de5167fd6a2a955c1e5cdfeb23bc60ecdc74c0787037ee6e89a15b6"
TRACE = "78e2d958d1907bd419325dccd44a28765649088512d0b26b7b21395f5dedcada"
OLD_RENDER = "1faa75afdf375b4904db6e3527dcb16cd502685aeb7598a6ab80cef680bb3680"
FIXTURES = ("Fixture_mixed.trace_eq", "Fixture_disjoint.trace_eq")
ROOTS = tuple(f"{MOD}.{n}" for n in ("ideal_firstColumn", "reference_gate_counts"))


def source_hash(path):
    return old.digest(path.read_bytes().replace(b"\r\n", b"\n"))


def verify_inputs():
    for p, expected in [(ROOT / SRC, OWNER), (Path(old.__file__), RENDERER), (old.TRACE, TRACE)]:
        git_path = p.relative_to(ROOT).as_posix()
        blob = subprocess.check_output(["git", "cat-file", "blob", f"{BASE}:{git_path}"], cwd=ROOT)
        old.require(old.digest(blob) == expected == source_hash(p), "unbound source: " + git_path)
    old.require(old.proof_input_digest(ROOT) == INPUTS, "different library proof inputs")


def substitute(source):
    first, sep, rest = source.partition("\n")
    old.require(first == "import Contract" and sep and "\nimport " not in rest and "Contract" not in rest,
                "not the expected single-import rendering")
    return ("import " + MOD + sep + rest).encode("utf-8")


def audit_axioms(log, names):
    result = {}
    for name in names:
        regex = rf"^'{re.escape(name)}' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])$"
        found = re.findall(regex, log, re.M)
        old.require(len(found) == 1, "missing/duplicate axiom observation: " + name)
        axs = sorted(s.strip() for s in found[0].split(",") if s.strip())
        old.require(set(axs) <= {"Classical.choice", "Quot.sound", "propext"}, "untrusted axioms: " + name)
        result[name] = axs
    return result


def audit_negative(code, log, negative):
    lines = negative.decode("utf-8").splitlines()
    start = lines.index("private theorem leaf3 : raw3 = a3 := by") + 1
    end = lines.index("private noncomputable def a4 : ExactAngle :=") + 1
    old.require(lines.index("namespace Fixture_mixed") < start < end < lines.index("end Fixture_mixed"),
                "wrong leaf location")
    errors = re.findall(r"Mutated\.lean:(\d+):\d+: error: ([^\n]*)", log)
    old.require(code == 1 and len(errors) == 1 and start <= int(errors[0][0]) < end and
                errors[0][1] == "unsolved goals" and "⊢ False" in log, "unexpected negative result: " + log)
    return {"theorem": "Fixture_mixed.leaf3", "fraction_before": [0, 1], "fraction_after": [1, 2],
            "lean_exit": code, "diagnostic": "unsolved goals: ⊢ False", "first_column_still_passed": True}


def main():
    verify_inputs()
    raw = old.TRACE.read_bytes()
    doc = old.checked(raw)
    old.require(old.digest(raw) == TRACE, "not the original raw trace bytes")
    rendered = old.render(doc)
    old.require(old.digest(rendered.encode()) == OLD_RENDER, "different original binding source")
    good = substitute(rendered)
    obs = old.simulate(doc)
    bad = copy.deepcopy(doc)
    leaf = bad["cases"]["mixed"]["right_fractions"]
    old.require(leaf[3] == [0, 1], "not the empty-parent control")
    leaf[3] = [1, 2]
    bad_obs = old.simulate(bad)
    negative = substitute(old.render(bad))

    # The caller must already have the project and pinned toolchain installed.
    # Use this checkout's Lake environment, not experiment-local search paths.
    env = dict(os.environ, LEAN_NUM_THREADS="1")
    env.pop("LEAN_PATH", None)
    def invoke(args, *, must_pass=True):
        r = subprocess.run(args, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, encoding="utf-8")
        if must_pass and r.returncode:
            raise RuntimeError(f"{Path(args[0]).name} exited {r.returncode}: {r.stdout}\n{r.stderr}")
        return r

    prefix = Path(invoke(["lake", "env", "lean", "--print-prefix"]).stdout.strip())
    lean = prefix / "bin" / ("lean.exe" if os.name == "nt" else "lean")
    version = invoke([lean, "--version"]).stdout.strip()
    old.require("version 4.33.0, " in version and "commit d8b18978322de05a8f3dba51ef03cf5461676c17,"
                in version, "wrong Lean compiler")
    invoke(["lake", "build", MOD])
    paths = invoke(["lake", "env", sys.executable, "-c", "import os;print(os.environ['LEAN_PATH'])"])
    env["LEAN_PATH"] = paths.stdout.strip()
    physical = (ROOT / ".lake/build/lib/lean/QuantumBlockEncoding/LatticeCDF.olean").resolve(strict=True)
    olean_hash = old.digest(physical.read_bytes())

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        def compile_case(name, payload, *, positive=True):
            file = tmp / f"{name}.lean"
            file.write_bytes(payload)
            deps = [Path(p).resolve() for p in invoke([lean, "-j1", "--deps", file]).stdout.splitlines()]
            owners = [p for p in deps if p.name == physical.name]
            old.require(owners == [physical] and not any(p.name == "Contract.olean" for p in deps),
                        "missing, shadowed or experimental direct import")
            r = invoke([lean, "-j1", "--root", tmp, "-o", tmp / f"{name}.olean", file], must_pass=positive)
            old.require(payload == file.read_bytes() and old.digest(physical.read_bytes()) == olean_hash,
                        "binding or provider changed during replay")
            return r.returncode, (r.stdout + "\n" + r.stderr).strip()

        _, log = compile_case("LibraryBinding", good)
        axioms = audit_axioms(log, FIXTURES)
        _, roots_log = compile_case("LibraryRoots", ("import " + MOD + "\n" +
                                    "".join(f"#print axioms {n}\n" for n in ROOTS)).encode())
        lib_axioms = audit_axioms(roots_log, ROOTS)
        code, log = compile_case("Mutated", negative, positive=False)
        control = audit_negative(code, log, negative)

    verify_inputs()
    return {"status": "bounded_production_owner_primitive_replay_pass", "library_base": BASE,
            "source": SRC, "source_sha256_lf": OWNER, "project_proof_inputs_sha256": INPUTS,
            "resolved_import": MOD, "import_olean_sha256": olean_hash, "lean": version,
            "frozen_renderer_sha256_lf": RENDERER, "trace_sha256": TRACE,
            "original_render_sha256": OLD_RENDER, "library_render_sha256": old.digest(good),
            "fixture_axioms": axioms, "library_root_axioms": lib_axioms,
            "gates_per_case": len(doc["chronological_gates"]), "tolerance": old.TOL, "cases": obs,
            "negative_control": dict(control, binding_sha256=old.digest(negative),
                                     mutated_max_amplitude_error=bad_obs["mixed"]["max_complex_amplitude_error"]),
            "uniform_extraction_or_precision_certificate": False, "publication_admission": False}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, ensure_ascii=True))
