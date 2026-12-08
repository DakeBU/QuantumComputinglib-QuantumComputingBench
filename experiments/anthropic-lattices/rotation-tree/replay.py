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
    parser.add_argument("--dependency-checkout", required=True, type=Path)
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
    logs, commands = [], []
    report = {"schema_version": 1, "status": "RUNNING", "admission": "EXPERIMENTAL_NOT_PRODUCTION",
              "scope": "actual circuit tree precision and existing table-preparation consumer only",
              "source_sha256": {p.name: sha(p) for p in (PACKAGE / "RotationTree.lean", PACKAGE / "Tests.lean", PACKAGE / "statement-seal.json")},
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
        before = proof_input_digest(deps)
        report["provider_proof_inputs_sha256"] = before
        report["provider_toolchain_sha256"] = sha(deps / "lean-toolchain")
        report["provider_manifest_sha256"] = sha(deps / "lake-manifest.json")
        report["provider_sources_sha256"] = {p.relative_to(deps).as_posix(): sha(p)
                                               for p in sorted((deps / "QuantumBlockEncoding").rglob("*.lean"))}
        for filename in ("RotationTree.lean", "Tests.lean"):
            if scan_lean_source(PACKAGE / filename, (PACKAGE / filename).read_text(encoding="utf-8")):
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
        env = dict(os.environ, LEAN_PATH=str(output) + os.pathsep + lean_path)
        dependencies = run("adapter import providers", [lean, "--deps", PACKAGE / "RotationTree.lean"], env=env)
        own = [Path(line.strip()) for line in dependencies.splitlines()
               if line.strip().replace("\\", "/").endswith("/QuantumBlockEncoding/RealAmplitudePreparation.olean")]
        expected = deps / ".lake/build/lib/lean/QuantumBlockEncoding/RealAmplitudePreparation.olean"
        if len(own) != 1 or own[0].resolve() != expected.resolve():
            raise ValueError("missing, duplicate or foreign real-amplitude provider")
        report["real_amplitude_provider_olean_sha256"] = sha(expected)
        run("compile exact adapter", [lean, "-M4096", "-j1", "--root", PACKAGE,
                                     "-o", output / "RotationTree.olean", PACKAGE / "RotationTree.lean"], env=env)
        test_deps = run("test own-module provider", [lean, "--deps", PACKAGE / "Tests.lean"], env=env)
        own_test = [Path(line.strip()) for line in test_deps.splitlines()
                    if Path(line.strip()).name == "RotationTree.olean"]
        if len(own_test) != 1 or own_test[0].resolve() != (output / "RotationTree.olean").resolve():
            raise ValueError("test did not import the newly compiled adapter")
        report["compiled_adapter_olean_sha256"] = sha(output / "RotationTree.olean")
        tested = run("compile consumer tests and inspect signatures/axioms",
                     [lean, "-M4096", "-j1", "--root", PACKAGE, PACKAGE / "Tests.lean"], env=env)
        report["axioms"] = check_axioms(tested)
        if proof_input_digest(deps) != before:
            raise ValueError("provider proof inputs changed during replay")
        if any(sha(PACKAGE / name) != digest for name, digest in report["source_sha256"].items()):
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
