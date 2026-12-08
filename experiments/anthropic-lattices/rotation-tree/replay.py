#!/usr/bin/env python3
"""Bounded 4.33 replay against an explicitly supplied existing provider checkout.

No automatic toolchain/dependency update, source mutation, acceptance waiver or
upstream code execution. A focused PASS is not a production/main admission.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = Path(__file__).resolve().parent
MODULE = ROOT / "QuantumBlockEncoding/LatticeRotationTree.lean"
TEST = ROOT / "ABEISTests/LatticeRotationTree.lean"
INPUTS = (MODULE, TEST, PACKAGE / "statement-seal.json")
sys.path.insert(0, str(ROOT))
from tools.proof_trust import scan_lean_source
from website.scripts.proof_inputs import proof_input_digest

ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
PUBLIC_THEOREMS = ("firstColumn_error_sq_le", "rotationTree_tableAngles", "normalized_target_error_sq_le")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def public_text(text, replacements):
    # Lean --deps can report the physical target of a shared Lake package
    # directory rather than its lexical path in the provider checkout.
    for old, new in sorted(replacements, key=lambda pair: len(pair[0]), reverse=True):
        text = text.replace(old, new).replace(old.replace("\\", "/"), new)
    return text


def check_axioms(output: str) -> dict:
    found = {}
    for theorem in PUBLIC_THEOREMS:
        matches = re.findall(r"'QuantumBlockEncoding\.LatticeRotationTree\." + theorem +
                             r"' depends on axioms: \[([^\]]*)\]", output, re.S)
        if len(matches) != 1:
            raise ValueError("missing or duplicated axiom observation: " + theorem)
        axioms = {re.sub(r"\.\{[^}]*\}$", "", x.strip())
                  for x in matches[0].split(",") if x.strip()}
        if not axioms <= ALLOWED_AXIOMS:
            raise ValueError("unauthorized axiom: " + theorem)
        found[theorem] = sorted(axioms)
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dependency-checkout", default=ROOT, type=Path,
                        help="4.33 project with the exact candidate module, tests, and dependencies")
    parser.add_argument("--lake", default="lake")
    parser.add_argument("--output", default="_out/lattices-rotation-tree")
    args = parser.parse_args()
    output = (ROOT / args.output).resolve()
    if not output.is_relative_to((ROOT / "_out").resolve()) or output == (ROOT / "_out").resolve():
        raise SystemExit("output must be a dedicated subdirectory of _out")
    # Preserve failed/censored attempts, rather than overwriting their receipts.
    output.mkdir(parents=True, exist_ok=False)
    deps = args.dependency_checkout.resolve()
    packages = deps / ".lake" / "packages"
    replacements = [(str(ROOT), "<repository>"), (str(deps), "<dependency-checkout>"),
                    (str(packages.resolve()), "<dependency-checkout>/.lake/packages")]
    # A checkout can also have an ordinary packages/ with individual package links.
    # Lean can print the resolved dependency path rather than the link spelling.
    if packages.is_dir():
        replacements.extend((str(p.resolve()), "<dependency-checkout>/.lake/packages/" + p.name)
                            for p in packages.iterdir() if p.is_dir() and p != p.resolve())
    logs, commands = [], []
    report = {"schema_version": 2, "status": "RUNNING", "admission": "FOCUSED_ONLY",
              "scope": "actual circuit tree precision and existing table-preparation consumer only",
              "source_sha256": {p.relative_to(ROOT).as_posix(): sha(p) for p in INPUTS},
              "upstream_commit": "487d55985d80f85f6b749248c513ec43eae38336", "stages": []}
    start = time.monotonic()

    def sanitize(text):
        return public_text(text, replacements)

    def run(label, command, *, env=None, timeout=300):
        commands.append(label)
        result = subprocess.run([str(x) for x in command], cwd=deps, capture_output=True,
                                text=True, encoding="utf-8", errors="replace", env=env, timeout=timeout)
        body = result.stdout + result.stderr
        logs.append(f"## {label}\nexit={result.returncode}\n{sanitize(body)}\n")
        report["stages"].append({"name": label, "exit_code": result.returncode})
        if result.returncode:
            raise RuntimeError(label + " failed; this is not a mathematical obstruction")
        return result.stdout

    try:
        if (deps / "lean-toolchain").read_text().strip() != "leanprover/lean4:v4.33.0":
            raise ValueError("provider checkout is not pinned to Lean 4.33.0")
        report["provider_commit"] = run("provider git revision", ["git", "rev-parse", "HEAD"]).strip()
        report["provider_inputs_differ_from_git"] = bool(run("provider tracked and untracked proof inputs", [
            "git", "status", "--porcelain", "--", "QuantumBlockEncoding", "ABEISTests",
            "Tests.lean", "QuantumBlockEncoding.lean", "lean-toolchain", "lake-manifest.json", "lakefile.lean"]).strip())
        module, test = (deps / p.relative_to(ROOT) for p in (MODULE, TEST))
        if any(not q.is_file() or sha(p) != sha(q) for p, q in ((MODULE, module), (TEST, test))):
            raise ValueError("provider lacks byte-identical candidate module or consumer tests")
        before = proof_input_digest(deps)
        report["provider_proof_inputs_sha256"] = before
        report["provider_toolchain_sha256"] = sha(deps / "lean-toolchain")
        report["provider_manifest_sha256"] = sha(deps / "lake-manifest.json")
        report["provider_sources_sha256"] = {p.relative_to(deps).as_posix(): sha(p)
                                               for p in sorted((deps / "QuantumBlockEncoding").rglob("*.lean"))}
        for source in (MODULE, TEST):
            if scan_lean_source(source, source.read_text(encoding="utf-8")):
                raise ValueError("source trust marker in adapter/test")
        version = run("Lean version", [args.lake, "env", "lean", "--version"]).strip()
        if "version 4.33.0," not in version:
            raise ValueError("actual compiler is not Lean 4.33.0")
        report["lean_version"] = version
        prefix = run("compiler prefix", [args.lake, "env", "lean", "--print-prefix"]).strip()
        replacements.append((prefix, "<toolchain>"))
        # The prefix is a runtime location only; do not publish it in the log.
        logs[-1] = "## compiler prefix\nexit=0\n<toolchain>\n"
        lean = Path(prefix) / "bin" / ("lean.exe" if os.name == "nt" else "lean")
        run("build existing real-amplitude provider", [args.lake, "build", "QuantumBlockEncoding.RealAmplitudePreparation"], timeout=900)
        lean_path = run("resolve Lake package search path", [args.lake, "env", sys.executable, "-c",
                        "import os; print(os.environ.get('LEAN_PATH',''))"]).strip()
        logs[-1] = "## resolve Lake package search path\nexit=0\n<resolved at runtime>\n"
        env = dict(os.environ, LEAN_PATH=lean_path)
        compiled = deps / ".lake/build/lib/lean/QuantumBlockEncoding/LatticeRotationTree.olean"
        dependencies = run("adapter import providers", [lean, "--deps", module], env=env)
        own = [Path(line.strip()) for line in dependencies.splitlines()
               if line.strip().replace("\\", "/").endswith("/QuantumBlockEncoding/RealAmplitudePreparation.olean")]
        expected = deps / ".lake/build/lib/lean/QuantumBlockEncoding/RealAmplitudePreparation.olean"
        if len(own) != 1 or own[0].resolve() != expected.resolve():
            raise ValueError("missing, duplicate or foreign real-amplitude provider")
        report["real_amplitude_provider_olean_sha256"] = sha(expected)
        run("build exact library and test targets", [args.lake, "build", "QuantumBlockEncoding.LatticeRotationTree",
                                                    "ABEISTests.LatticeRotationTree"], timeout=900)
        # Re-elaborate exact source, even when Lake legitimately uses a cached target.
        run("recheck exact adapter", [lean, "-M4096", "-j1", "--root", deps, module], env=env)
        test_deps = run("test own-module provider", [lean, "--deps", test], env=env)
        own_test = [Path(line.strip()) for line in test_deps.splitlines()
                    if Path(line.strip()).name == compiled.name]
        if len(own_test) != 1 or own_test[0].resolve() != compiled.resolve():
            raise ValueError("test did not import the newly compiled adapter")
        report["compiled_adapter_olean_sha256"] = sha(compiled)
        tested = run("compile consumer tests and inspect signatures/axioms",
                     [lean, "-M4096", "-j1", "--root", deps, test], env=env)
        report["axioms"] = check_axioms(tested)
        if proof_input_digest(deps) != before:
            raise ValueError("provider proof inputs changed during replay")
        if any(sha(ROOT / name) != digest for name, digest in report["source_sha256"].items()):
            raise ValueError("adapter/test/seal inputs changed during replay")
        report["status"] = "FOCUSED_PASS"
        # A focused compiler run cannot infer repository-wide admission (or
        # invalidate existing review receipts). Record scope, not stale status.
        report["not_evaluated_by_this_run"] = ["source-blind decoding", "independent source/semantic review", "production integration", "reader and QA admission"]
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        report["status"] = "FAILED"
        report["error"] = sanitize(str(error))
    report["elapsed_seconds"] = round(time.monotonic() - start, 3)
    report["completed_at_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    report["commands"] = commands
    transcript = "\n".join(logs)
    (output / "transcript.log").write_text(transcript, encoding="utf-8", newline="\n")
    report["transcript_sha256"] = hashlib.sha256(transcript.encode()).hexdigest()
    (output / "result.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": report["status"], "stages": report["stages"], "elapsed_seconds": report["elapsed_seconds"]}))
    return 0 if report["status"] == "FOCUSED_PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
