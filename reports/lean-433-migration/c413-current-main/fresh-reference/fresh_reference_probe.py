"""Bounded new-context diagnostic replay of already-authored fixed references.

This does not call or modify the frozen benchmark loader, publish admissions,
measure model performance, or replace historical reference/review evidence.
Only inspected repository proofs and explicit engineering negative controls run.
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

EXPECTED_HEAD = "32a5cc29db08839cd2429e0d60ad3a386c4223d7"
EXPECTED_PROOF = "88a2b07ab6ca13e7c19c4e84ef80660f724d20d438ca7b27770298c5c5cf305e"
PROVIDERS = [
    "QuantumBlockEncoding.BlockEncoding",
    "QuantumBlockEncoding.PrimitiveSemantics",
    "QuantumBlockEncoding.RealAmplitudePreparation",
    "QuantumBlockEncoding.AdjacentGivens",
    "QuantumBlockEncoding.TensorTrainCanonical",
]
PACK_ROOTS = ["ryZero", "halfAngle", "flipInvolution", "planeDet", "resourceWitness",
    "disjointDemandNotMax", "zeroSplit", "sparseNonnegative", "sparseHasZero",
    "sparsePositiveMass", "sparseNotStrictlyPositive", "sparsePrepared",
    "oracleAbstractGate", "oracleResourceTuple", "addressWidth", "addressBoundary"]
AMBIENT = [
    "QuantumBlockEncoding.standardRyMatrix", "QuantumBlockEncoding.PrimitiveBasis",
    "QuantumBlockEncoding.flipBit", "QuantumBlockEncoding.RealAmplitudePreparation.pairNorm",
    "QuantumBlockEncoding.RealAmplitudePreparation.marginal",
    "QuantumBlockEncoding.RealAmplitudePreparation.normSq",
    "QuantumBlockEncoding.RealAmplitudePreparation.prepareCircuit_firstColumn",
    "QuantumBlockEncoding.AdjacentGivens.rotateRows",
    "QuantumBlockEncoding.AdjacentGivens.planeMatrix",
    "QuantumBlockEncoding.TensorTrainCanonical.Core",
    "QuantumBlockEncoding.TensorTrainCanonical.complexCore",
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def file_hashes(path):
    data = path.read_bytes()
    return {"sha256_bytes": sha(data), "sha256_lf": sha(data.replace(b"\r\n", b"\n"))}


def free_bytes():
    class Memory(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong),
                    ("totalPhys", ctypes.c_ulonglong), ("availPhys", ctypes.c_ulonglong),
                    ("totalPage", ctypes.c_ulonglong), ("availPage", ctypes.c_ulonglong),
                    ("totalVirtual", ctypes.c_ulonglong), ("availVirtual", ctypes.c_ulonglong),
                    ("availExtendedVirtual", ctypes.c_ulonglong)]
    status = Memory()
    status.length = ctypes.sizeof(status)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        raise OSError("physical memory observation failed")
    return status.availPhys


def audit_source(names):
    roots = ",\n    ".join("``" + n for n in names)
    return f'''
set_option pp.all true
set_option pp.universes true
open Lean Elab Command in
elab "freshReferenceAudit" : command => do
  let roots := [{roots}]
  for root in roots do
    let ci ← getConstInfo root
    let fmt ← liftTermElabM do Meta.ppExpr ci.type
    let axioms ← liftCoreM (Lean.collectAxioms root)
    let env ← getEnv
    let owner := match env.getModuleIdxFor? root with
      | some idx => env.header.moduleNames[idx.toNat]!.toString
      | none => "CURRENT_HARNESS"
    let record := Json.mkObj [
      ("name", toJson root.toString), ("type", toJson (fmt.pretty 160)),
      ("owner_module", toJson owner),
      ("axioms", toJson (axioms.toList.map Lean.Name.toString))]
    logInfo s!"FRESH_REFERENCE_AUDIT|{{record.compress}}"
freshReferenceAudit
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--lean-bin", required=True, type=Path)
    parser.add_argument("--output-name", required=True)
    parser.add_argument("--reuse-provider-run")
    args = parser.parse_args()
    root = args.root.resolve()
    leanbin = args.lean_bin.resolve()
    base = Path(__file__).resolve().parent
    if not re.fullmatch(r"run-[0-9]{3}", args.output_name):
        raise ValueError("new output directory must be named run-NNN")
    out = base / args.output_name
    out.mkdir(exist_ok=False)
    providers = out / "providers"
    providers.mkdir()
    (out / "logs").mkdir()
    (out / "harnesses").mkdir()
    bench = root / "benchmarks/quantumcomputingbench"
    sys.path.insert(0, str(bench / "src"))
    sys.path.insert(0, str(root / "website/scripts"))
    from qcb_lean import (build_harness, evaluate_report, validate_proof_grammar,
                          APPROVED_AXIOMS)
    from qcb_nl import check_baseline
    from proof_inputs import proof_input_digest, lean_module_targets

    def scrub(value):
        text = str(value)
        for path, label in [(root, "<repository>"), (out, "<observation>"),
                            (base, "<probe>"), (leanbin.parent, "<lean-runtime>")]:
            text = text.replace(str(path), label).replace(path.as_posix(), label)
        return text

    def write_json(path, value):
        path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    def head():
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()

    initial_head = head()
    if initial_head != EXPECTED_HEAD or proof_input_digest(root) != EXPECTED_PROOF:
        raise ValueError("new-context source identity differs from assigned scope")
    gatepath = root / "_out/lean433/lean-gate.json"
    gate = json.loads(gatepath.read_text(encoding="utf-8"))
    if not (gate.get("passed") is True and gate.get("commit") == EXPECTED_HEAD
            and gate.get("proofInputsSha256") == EXPECTED_PROOF
            and gate.get("compiledModules") == lean_module_targets(root)):
        raise ValueError("complete current source-bound repository gate missing")

    pipeline_paths = ["benchmarks/quantumcomputingbench/src/qcb_lean.py",
        "benchmarks/quantumcomputingbench/src/qcb_nl.py", "website/scripts/proof_inputs.py",
        "benchmarks/quantumcomputingbench/scripts/check_references.py",
        "benchmarks/quantumcomputingbench/scripts/native_views.py",
        "benchmarks/quantumcomputingbench/src/qcb_formal_views.py"]
    input_paths = ["benchmarks/quantumcomputingbench/data/authored/repairs-v3.json",
        "benchmarks/quantumcomputingbench/tracks/lean/views/native-v1.json",
        "benchmarks/quantumcomputingbench/lean/ReferenceChecks.lean"]
    all_inputs = {p: file_hashes(root / p) for p in pipeline_paths + input_paths}
    script_hashes = file_hashes(Path(__file__))
    repairs = json.loads((root / input_paths[0]).read_text(encoding="utf-8"))
    batch = json.loads((root / input_paths[1]).read_text(encoding="utf-8"))
    cases = [{"id": i["key"], "group": "legacy_warmup_formal", "formal_context":
        {k: i["formal"][k] for k in ("imports", "target")},
        "reference_proof": i["formal"]["reference_proof"]} for i in repairs if i.get("formal")]
    cases += [{"id": v["view_id"], "group": "native_v1", "formal_context": v["formal_context"],
        "reference_proof": v["reference_proof"], "core_id": v["core_id"],
        "contract_hash": v["contract_hash"], "item_digest": v["item_digest"],
        "split": v["split"], "snapshot_id": v["snapshot_id"], "boundary": v["boundary"]}
        for v in batch["views"]]
    if len(cases) != 6:
        raise ValueError("fixed six-application scope changed")
    for case in cases:
        validate_proof_grammar(case["reference_proof"])
    old_bindings = []
    for binding in batch["source_bindings"]:
        actual = file_hashes(root / binding["path"])
        old_bindings.append({"path": binding["path"], "historical_sha256_lf": binding["sha256_lf"],
            **actual, "historical_binding_matches_current": actual["sha256_lf"] == binding["sha256_lf"]})

    env = os.environ.copy()
    package_roots = sorted((root / ".lake/packages").iterdir())
    lean_paths = [providers, root / ".lake/build/lib/lean"]
    lean_paths += [p / ".lake/build/lib/lean" for p in package_roots
                   if (p / ".lake/build/lib/lean").is_dir()]
    lean_paths += [leanbin.parent / "lib/lean"]
    env["LEAN_PATH"] = os.pathsep.join(str(p) for p in lean_paths)
    env["PATH"] = str(leanbin) + os.pathsep + env.get("PATH", "")
    lean = leanbin / "lean.exe"
    report = {
        "schema_version": "qcb.fresh_context_fixed_reference_diagnostic.v1",
        "execution_class": "trusted_local_fixed_reference_diagnostic",
        "status": "running", "isolated": False, "benchmark_admitted": False,
        "source_alignment_reviewed_current_context": False,
        "historical_reviews_relabelled": False, "model_performance_measured": False,
        "new_cores": 0, "new_canonical_formal_admissions": 0,
        "source_commit": initial_head, "proof_inputs_sha256": EXPECTED_PROOF,
        "script_hashes": script_hashes, "inputs": all_inputs,
        "repository_gate_path": "_out/lean433/lean-gate.json",
        "repository_gate_hashes": file_hashes(gatepath), "repository_gate": gate,
        "runtime_binary_hashes": file_hashes(lean),
        "provider_search_roots": [scrub(p) for p in lean_paths],
        "historical_native_source_bindings": old_bindings,
        "inherited_project_providers": [], "providers": [], "runs": [], "views": [], "failures": [],
        "limits": {"lean_memory_mib": 2048, "lean_threads": 1, "wall_seconds": 300,
                   "minimum_free_bytes_before_launch": 6 * 1024**3 + 2048 * 1024**2},
        "limitations": [
            "Fresh own-source direct providers; transitive library/runtime/native artifacts are inherited, not clean-rebuilt.",
            "Diagnostic new-context compilation is not an admitted migration/reference or isolated benchmark result.",
            "No frozen question, core, split, scoring, policy, loader, production source or historical receipt is changed.",
            "Exact full formal types and transitive axioms do not establish current natural-language/source equivalence.",
            "No course-v7, scientific root, physical resource, PURIFIED or model-performance claim."]}

    def save():
        write_json(out / "receipt.json", report)

    def run(label, arguments):
        available = free_bytes()
        if available < report["limits"]["minimum_free_bytes_before_launch"]:
            report["failures"].append({"label": label, "failure_class": "ENV_BLOCKED", "reason": "memory_reserve"})
            save()
            raise RuntimeError("memory reserve prevents Lean launch")
        command = [str(lean), "-M2048", "-j1", *map(str, arguments)]
        started = time.monotonic()
        timed_out = False
        try:
            result = subprocess.run(command, cwd=root, env=env, capture_output=True, timeout=300)
            code, stdout, stderr = result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired as error:
            timed_out = True
            code, stdout, stderr = 124, error.stdout or b"", error.stderr or b""
        stdout = scrub(stdout.decode("utf-8", errors="replace"))
        stderr = scrub(stderr.decode("utf-8", errors="replace"))
        log = "COMMAND " + canonical([scrub(c) for c in command]) + "\nSTDOUT\n" + stdout + "\nSTDERR\n" + stderr
        logpath = out / "logs" / (label + ".log")
        logpath.write_text(log, encoding="utf-8", newline="\n")
        row = {"label": label, "command": [scrub(c) for c in command], "exit_code": code,
               "wall_seconds": round(time.monotonic() - started, 3), "free_bytes_before": available,
               "timed_out": timed_out, "log": logpath.relative_to(out).as_posix(), **file_hashes(logpath)}
        report["runs"].append(row)
        save()
        print(canonical({"label": label, "exit_code": code, "wall_seconds": row["wall_seconds"]}), flush=True)
        return code, stdout, stderr, row

    try:
        try:
            check_baseline(root)
        except ValueError as error:
            report["frozen_loader_observation"] = {"rejected": True, "reason": str(error)}
        else:
            raise RuntimeError("old frozen loader unexpectedly accepted new context")
        save()
        # Lean chooses the first directory containing a package namespace; a
        # partial namespace overlay cannot fall through to a later search root.
        # Copy inherited artifacts explicitly, excluding every fresh target.
        cache = root / ".lake/build/lib/lean"
        for cached in sorted((cache / "QuantumBlockEncoding").rglob("*.olean*")):
            relative = cached.relative_to(cache)
            module = relative.as_posix().split(".olean", 1)[0].replace("/", ".")
            if module in PROVIDERS or cached.name.endswith(".hash"):
                continue
            destination = providers / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(cached, destination)
            hashes = file_hashes(cached)
            if file_hashes(destination) != hashes:
                raise RuntimeError("inherited artifact copy digest mismatch")
            report["inherited_project_providers"].append({
                "source": cached.relative_to(root).as_posix(),
                "provider": destination.relative_to(out).as_posix(), "hashes": hashes,
                "fresh_compile_claimed": False})
        save()
        for module in PROVIDERS:
            source = root / (module.replace(".", "/") + ".lean")
            output = providers / (module.replace(".", "/") + ".olean")
            output.parent.mkdir(parents=True, exist_ok=True)
            if args.reuse_provider_run:
                if not re.fullmatch(r"run-[0-9]{3}", args.reuse_provider_run):
                    raise ValueError("reuse provider run must be an owned run-NNN")
                prior_dir = base / args.reuse_provider_run
                prior = json.loads((prior_dir / "receipt.json").read_text(encoding="utf-8"))
                prior_row = next(p for p in prior["providers"] if p["module"] == module)
                artifact = prior_dir / prior_row["provider"]
                compile_run = next(r for r in prior["runs"] if r["label"] == prior_row["compile_run"])
                if not (prior["source_commit"] == EXPECTED_HEAD and prior["proof_inputs_sha256"] == EXPECTED_PROOF
                        and prior_row["compiled"] and prior_row["source_hashes"] == file_hashes(source)
                        and prior_row["provider_hashes"] == file_hashes(artifact)
                        and compile_run["exit_code"] == 0
                        and compile_run["sha256_bytes"] == file_hashes(prior_dir / compile_run["log"])["sha256_bytes"]):
                    raise ValueError("fresh owned provider reuse identity failed")
                shutil.copyfile(artifact, output)
                report["providers"].append({**prior_row, "compiled_in_this_run": False,
                    "compile_observation_run": args.reuse_provider_run,
                    "compile_observation_receipt_hashes": file_hashes(prior_dir / "receipt.json"),
                    "compile_observation_log": args.reuse_provider_run + "/" + compile_run["log"],
                    "compile_observation_log_sha256": compile_run["sha256_bytes"]})
                save()
                continue
            code, stdout, stderr, execution = run("provider-" + module.split(".")[-1],
                ["-R", root, "-o", output, source])
            row = {"module": module, "source": source.relative_to(root).as_posix(),
                   "source_hashes": file_hashes(source), "compile_run": execution["label"],
                   "compiled": code == 0, "compiled_in_this_run": True,
                   "provider": output.relative_to(out).as_posix()}
            if code == 0 and output.is_file():
                row["provider_hashes"] = file_hashes(output)
            else:
                report["failures"].append({"label": execution["label"], "failure_class":
                    "ENV_BLOCKED" if code in (124, 137) or "does not exist" in stdout
                    else "IMPLEMENTATION_FAILED"})
            report["providers"].append(row)
            save()
            if code != 0:
                raise RuntimeError("fresh direct provider failed; dependent replays not launched: " + module)

        pack = out / "harnesses/ReferenceChecks.lean"
        pack.write_bytes((root / input_paths[2]).read_bytes())
        code, stdout, stderr, row = run("legacy-fixed-pack", ["-R", out / "harnesses", "-o", providers / "ReferenceChecks.olean", pack])
        pack_axioms = {}
        for line in stdout.splitlines():
            if line.startswith("QCB_REFERENCE_AXIOMS|"):
                _, name, axioms = line.split("|")
                if name in pack_axioms:
                    raise ValueError("duplicate pack root marker")
                pack_axioms[name] = sorted(filter(None, axioms.split(",")))
        expected_pack = {"QuantumComputingBench.ReferenceChecks." + n for n in PACK_ROOTS}
        report["fixed_pack"] = {"source_hashes": file_hashes(pack), "run": row["label"],
            "axioms": pack_axioms, "expected_roots": sorted(expected_pack),
            "passed": code == 0 and set(pack_axioms) == expected_pack and
                all(not (set(v) - APPROVED_AXIOMS) for v in pack_axioms.values())}
        if code == 0:
            audit = out / "harnesses/PackAudit.lean"
            audit.write_text("import ReferenceChecks\n" + audit_source(sorted(expected_pack)), encoding="utf-8", newline="\n")
            ac, ao, ae, ar = run("legacy-pack-full-type-audit", [audit])
            report["fixed_pack"]["type_audit_run"] = ar["label"]
            report["fixed_pack"]["type_audits"] = [json.loads(line.split("FRESH_REFERENCE_AUDIT|", 1)[1])
                for line in ao.splitlines() if "FRESH_REFERENCE_AUDIT|" in line]
            report["fixed_pack"]["type_audit_passed"] = ac == 0 and len(report["fixed_pack"]["type_audits"]) == 16

        for index, case in enumerate(cases):
            nonce = "freshReference20261201_" + str(index)
            source, name = build_harness(case, case["reference_proof"], nonce)
            own_lemma = case["reference_proof"].removeprefix("by exact ")
            source += audit_source([name, own_lemma])
            path = out / "harnesses" / ("View" + str(index) + ".lean")
            path.write_text(source, encoding="utf-8", newline="\n")
            dc, deps, de, dr = run("view-" + str(index) + "-providers", ["--deps", path])
            imports = {}
            for module in case["formal_context"]["imports"]:
                expected = providers / (module.replace(".", "/") + ".olean")
                normalized = deps.replace("\\", "/")
                selected = "<observation>/" + expected.relative_to(out).as_posix()
                imports[module] = {"expected": selected, "own_provider_selected": selected in normalized,
                                   "hashes": file_hashes(expected) if expected.exists() else None}
            code, stdout, stderr, rr = run("view-" + str(index) + "-positive", [path])
            outcome = evaluate_report(code, stdout, stderr, nonce)
            audits = [json.loads(line.split("FRESH_REFERENCE_AUDIT|", 1)[1])
                for line in stdout.splitlines() if "FRESH_REFERENCE_AUDIT|" in line]
            record = {**case, "proof_sha256": sha(case["reference_proof"].encode()),
                "formal_context_sha256_canonical": sha(canonical(case["formal_context"]).encode()),
                "harness": path.relative_to(out).as_posix(), "harness_hashes": file_hashes(path),
                "root": name, "positive_run": rr["label"], "diagnostic_evaluator_outcome": outcome,
                "type_audits": audits, "provider_audit_run": dr["label"], "direct_imports": imports,
                "positive_diagnostic_passed": outcome["status"] == "certified" and len(audits) == 2
                    and dc == 0 and all(v["own_provider_selected"] for v in imports.values()),
                "canonical_admitted": False, "negative_controls": {}}
            # Engineering controls bypass only the candidate grammar, never the axiom policy.
            # They preserve the exact same target/imports and the exact proof slot.
            bare_source, _ = build_harness(case, case["reference_proof"], nonce)
            if bare_source.count(case["reference_proof"]) != 1:
                raise ValueError("cannot identify unique proof slot")
            for kind, proof in [("sorry", "by sorry"), ("wrong_type", "by exact True.intro")]:
                negative = bare_source.replace(case["reference_proof"], proof, 1)
                negative_path = out / "harnesses" / ("View" + str(index) + "_" + kind + ".lean")
                negative_path.write_text(negative, encoding="utf-8", newline="\n")
                nc, no, ne, nr = run("view-" + str(index) + "-" + kind, [negative_path])
                result = evaluate_report(nc, no, ne, nonce)
                expected_reason = "sorry_axiom" if kind == "sorry" else "unproven"
                record["negative_controls"][kind] = {"proof": proof, "proof_sha256": sha(proof.encode()),
                    "harness_hashes": file_hashes(negative_path), "run": nr["label"],
                    "outcome": result, "expected_rejection_observed": result.get("reason") == expected_reason
                        and result.get("status") == "rejected" and (kind == "sorry" or nc != 0)}
            report["views"].append(record)
            save()

        ambient_path = out / "harnesses/AmbientAudit.lean"
        ambient_path.write_text("\n".join("import " + m for m in PROVIDERS) + "\n" + audit_source(AMBIENT), encoding="utf-8", newline="\n")
        ac, ao, ae, ar = run("ambient-full-type-audit", [ambient_path])
        report["ambient_type_audits"] = [json.loads(line.split("FRESH_REFERENCE_AUDIT|", 1)[1])
            for line in ao.splitlines() if "FRESH_REFERENCE_AUDIT|" in line]
        report["ambient_type_audit_passed"] = ac == 0 and len(report["ambient_type_audits"]) == len(AMBIENT)
        report["source_commit_after"] = head()
        report["proof_inputs_sha256_after"] = proof_input_digest(root)
        report["bound_inputs_unchanged"] = all(file_hashes(root / p) == hashes for p, hashes in all_inputs.items())
        report["helper_unchanged"] = file_hashes(Path(__file__)) == script_hashes
        report["diagnostic_passed"] = (all(p["compiled"] for p in report["providers"])
            and report["fixed_pack"]["passed"] and report["fixed_pack"].get("type_audit_passed")
            and len(report["views"]) == 6 and all(v["positive_diagnostic_passed"] and
                all(n["expected_rejection_observed"] for n in v["negative_controls"].values()) for v in report["views"])
            and report["ambient_type_audit_passed"] and report["bound_inputs_unchanged"] and report["helper_unchanged"]
            and report["source_commit_after"] == EXPECTED_HEAD and report["proof_inputs_sha256_after"] == EXPECTED_PROOF)
        report["status"] = "diagnostic_passed" if report["diagnostic_passed"] else "diagnostic_incomplete_or_failed"
    except Exception as error:
        report["status"] = "diagnostic_incomplete_or_failed"
        report["failures"].append({"failure_class": "IMPLEMENTATION_FAILED", "reason": scrub(repr(error))})
        save()
        raise
    save()
    print(canonical({"status": report["status"], "receipt_hashes": file_hashes(out / "receipt.json")}), flush=True)


if __name__ == "__main__":
    main()
