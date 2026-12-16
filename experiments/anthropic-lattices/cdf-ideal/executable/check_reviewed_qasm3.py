"""Replay the frozen witnesses on the reviewed docstring-only successor.

This is a separate, bounded evidence epoch. The original library/QASM
checkers, their expected inputs and their observations are not modified.
"""
import copy
import json
import os
from pathlib import Path
import subprocess
import tempfile

import check_library_trace as lib
import check_qasm3 as qasm
import replay_trace as trace

HERE = Path(__file__).resolve().parent
ROOT = trace.ROOT
REVIEWED = "55a408531756b827252909ac3713c71e3fb6d429"
INPUTS = "992681930b83fb8720373887b0a24f520b3c1ce73d192bd6a03a8cd1dbd89b89"
ROTATION = "QuantumBlockEncoding/LatticeRotationTree.lean"
OLD = b"split angles, with zero only at unused\nlevels outside the requested width."
NEW = b"split angles. Unused levels default to zero;\nused levels take the split angle, which may also be zero."


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def bytes_at(ref, path):
    return git("cat-file", "blob", f"{ref}:{path}")


def require_exact_edit(before, after):
    trace.require(before.count(OLD) == 1 and before.replace(OLD, NEW) == after,
                  "not the reviewed docstring-only edit")


def check_git_inputs(root, ref, paths):
    # HEAD (the named result) and the working files (the actual experiment)
    # must each agree with the reviewed context. Neither implies the other.
    for args, label in [([ref, "HEAD"], "committed"), ([ref], "working")]:
        r = subprocess.run(["git", "diff", "--quiet", "--no-ext-diff", *args, "--", *paths], cwd=root)
        trace.require(r.returncode == 0, "different " + label + " proof or witness inputs")


def snapshot():
    from website.scripts.proof_inputs import CONFIG, SOURCE_DIRS
    git("merge-base", "--is-ancestor", REVIEWED, "HEAD")
    changed = git("diff", "--name-status", "--no-renames", lib.BASE, REVIEWED,
                  "--", *CONFIG, *SOURCE_DIRS).decode().splitlines()
    trace.require(changed == ["M\t" + ROTATION], "unexpected proof-tree delta")
    require_exact_edit(bytes_at(lib.BASE, ROTATION), bytes_at(REVIEWED, ROTATION))
    trace.require(trace.proof_input_digest(ROOT) == INPUTS, "unreviewed live proof inputs")
    # These are the existing rendered-word, axiom and numeric checks, not
    # instructions to regenerate an expected outcome from the candidate.
    files = [HERE/name for name in ("replay_trace.py", "check_library_trace.py", "check_qasm3.py",
              "three-wire-trace.json", "library-observed.json", "qasm3/observed.json",
              "qasm3/mixed.qasm", "qasm3/disjoint.qasm")] + [ROOT/"website/scripts/proof_inputs.py"]
    check_git_inputs(ROOT, REVIEWED, [*CONFIG, *SOURCE_DIRS, *(f.relative_to(ROOT).as_posix() for f in files)])
    for f in files:
        raw = f.read_bytes()
        ref = bytes_at(REVIEWED, f.relative_to(ROOT).as_posix())
        trace.require((raw.replace(b"\r\n", b"\n") if f.suffix == ".py" else raw) == ref,
                      "changed reference file: " + f.name)
    driver = Path(__file__).resolve()
    trace.require(driver.read_bytes().replace(b"\r\n", b"\n") ==
                  bytes_at("HEAD", driver.relative_to(ROOT).as_posix()), "runner is not the committed version")
    historic = json.loads((HERE/"library-observed.json").read_bytes())
    trace.require(historic["project_proof_inputs_sha256"] == lib.INPUTS != INPUTS and
                  historic["library_base"] == lib.BASE and lib.source_hash(ROOT/lib.SRC) == lib.OWNER,
                  "unexpected historical owner/epoch")
    return historic


def witness_payloads(doc, historic):
    def render(item):
        return lib.substitute(trace.render(item))
    good = render(doc)
    bad = copy.deepcopy(doc)
    fractions = bad["cases"]["mixed"]["right_fractions"]
    trace.require(fractions[3] == [0, 1], "empty-parent discriminator missing")
    fractions[3] = [1, 2]
    negative = render(bad)
    control = historic["negative_control"]
    trace.require(trace.digest(good) == historic["library_render_sha256"] and
                  trace.digest(negative) == control["binding_sha256"], "frozen Lean payload differs")
    return good, negative, bad


def kernel(good, negative):
    env = os.environ.copy()
    env.pop("LEAN_PATH", None)
    env["LEAN_NUM_THREADS"] = "1"

    def run(*args, required=True):
        r = subprocess.run(["lake", *map(str, args)], cwd=ROOT, env=env, encoding="utf-8",
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if required and r.returncode:
            raise RuntimeError(r.stdout + "\n" + r.stderr)
        return r

    version = run("env", "lean", "--version").stdout.strip()
    trace.require("version 4.33.0, " in version and "commit d8b18978322de05a8f3dba51ef03cf5461676c17,"
                  in version, "wrong Lean compiler")
    run("build", lib.MOD)
    owner = (ROOT/".lake/build/lib/lean/QuantumBlockEncoding/LatticeCDF.olean").resolve(strict=True)
    owner_hash = trace.digest(owner.read_bytes())
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)

        def compile_case(name, content, *, positive=True):
            path = tmp/(name + ".lean")
            path.write_bytes(content)
            deps = [Path(d).resolve() for d in run("env", "lean", "--deps", path).stdout.splitlines()]
            trace.require([p for p in deps if p.name == owner.name] == [owner] and
                          not any(p.name == "Contract.olean" for p in deps), "wrong direct provider")
            result = run("env", "lean", "-j1", "--root", tmp, "-o", tmp/(name + ".olean"), path,
                         required=positive)
            trace.require(path.read_bytes() == content and trace.digest(owner.read_bytes()) == owner_hash,
                          "provider or witness changed during replay")
            return result.returncode, result.stdout + "\n" + result.stderr

        _, log = compile_case("LibraryBinding", good)
        fixture_axioms = lib.audit_axioms(log, lib.FIXTURES)
        roots_src = "import " + lib.MOD + "\n" + "".join(f"#print axioms {n}\n" for n in lib.ROOTS)
        _, roots_log = compile_case("LibraryRoots", roots_src.encode())
        root_axioms = lib.audit_axioms(roots_log, lib.ROOTS)
        code, negative_log = compile_case("Mutated", negative, positive=False)
        rejection = lib.audit_negative(code, negative_log, negative)
    return version, owner_hash, fixture_axioms, root_axioms, rejection


def main():
    historic = snapshot()
    head = git("rev-parse", "HEAD").decode().strip()
    raw = trace.TRACE.read_bytes()
    trace.require(trace.digest(raw) == historic["trace_sha256"] == lib.TRACE, "changed trace")
    doc = trace.checked(raw)
    good, negative, bad = witness_payloads(doc, historic)
    bad_case = trace.simulate(bad)["mixed"]
    trace.require(bad_case["max_complex_amplitude_error"] <= trace.TOL, "weak empty-parent control")
    version, olean, fixture_axioms, root_axioms, rejection = kernel(good, negative)
    trace.require(fixture_axioms == historic["fixture_axioms"] and
                  root_axioms == historic["library_root_axioms"], "changed axiom census")
    observed = json.loads((qasm.PACK/"observed.json").read_bytes())
    trace.require(qasm.qiskit.__version__ == observed["qiskit"], "wrong Qiskit version")
    cases = qasm.numeric(doc, qasm.PACK)
    for name, case in cases.items():
        trace.require(case["file_sha256"] == observed["cases"][name]["file_sha256"],
                      "numeric replay used different bytes")
    snapshot()
    trace.require(git("rev-parse", "HEAD").decode().strip() == head, "candidate moved during replay")
    return {"scope": "two saved three-wire OpenQASM 3 circuits on the corrected production source",
            "candidate": head, "reviewed_context": REVIEWED, "historical_inputs": lib.INPUTS,
            "proof_inputs": INPUTS, "runner_sha256_lf": lib.source_hash(Path(__file__)),
            "lean": version, "compiled_cdf_olean": olean,
            "qiskit": qasm.qiskit.__version__, "trace_sha256": trace.digest(raw),
            "positive_witness_sha256": trace.digest(good), "negative_witness_sha256": trace.digest(negative),
            "fixture_axioms": fixture_axioms, "root_axioms": root_axioms, "negative_control": rejection,
            "mutated_mixed_state_error": bad_case["max_complex_amplitude_error"], "cases": cases,
            "uniform_export_or_finite_precision_certificate": False}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, allow_nan=False))
