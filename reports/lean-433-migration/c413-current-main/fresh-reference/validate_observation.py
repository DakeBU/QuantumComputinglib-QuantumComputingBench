"""Read-only integrity validation of a completed fresh-context diagnostic.

This authenticates no reviewer identities and performs no semantic admission.
It rehashes exact files and re-evaluates the actual saved compiler output.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--run", type=Path, required=True)
    args = parser.parse_args()
    run = args.run.resolve()
    root = args.root.resolve()
    report = json.loads((run / "receipt.json").read_text(encoding="utf-8"))
    sys.path.insert(0, str(root / "benchmarks/quantumcomputingbench/src"))
    sys.path.insert(0, str(root / "website/scripts"))
    from qcb_lean import evaluate_report, APPROVED_AXIOMS
    from proof_inputs import proof_input_digest
    assert report["status"] == "diagnostic_passed" and report["diagnostic_passed"] is True
    assert report["execution_class"] == "trusted_local_fixed_reference_diagnostic"
    for field in ("isolated", "benchmark_admitted", "source_alignment_reviewed_current_context",
                  "historical_reviews_relabelled", "model_performance_measured"):
        assert report[field] is False, field
    assert report["new_cores"] == report["new_canonical_formal_admissions"] == 0
    assert proof_input_digest(root) == report["proof_inputs_sha256"] == report["proof_inputs_sha256_after"]
    assert report["frozen_loader_observation"]["rejected"] is True
    assert sha(run.parent / "fresh_reference_probe.py") == report["script_hashes"]["sha256_bytes"]
    for relative, binding in report["inputs"].items():
        assert sha(root / relative) == binding["sha256_bytes"], relative
    for provider in report["providers"]:
        assert provider["compiled"] and sha(run / provider["provider"]) == provider["provider_hashes"]["sha256_bytes"]
        assert sha(root / provider["source"]) == provider["source_hashes"]["sha256_bytes"]
        if not provider["compiled_in_this_run"]:
            prior_dir = run.parent / provider["compile_observation_run"]
            assert sha(prior_dir / "receipt.json") == provider["compile_observation_receipt_hashes"]["sha256_bytes"]
            assert sha(run.parent / provider["compile_observation_log"]) == provider["compile_observation_log_sha256"]
    for provider in report["inherited_project_providers"]:
        assert provider["fresh_compile_claimed"] is False
        assert sha(run / provider["provider"]) == sha(root / provider["source"]) == provider["hashes"]["sha256_bytes"]
    runs = {entry["label"]: entry for entry in report["runs"]}
    for label, entry in runs.items():
        assert sha(run / entry["log"]) == entry["sha256_bytes"], label
        assert entry["command"][1:3] == ["-M2048", "-j1"]
        assert entry["free_bytes_before"] >= 8 * 1024**3 and not entry["timed_out"]

    def output(label):
        entry = runs[label]
        saved = (run / entry["log"]).read_text(encoding="utf-8")
        stdout, stderr = saved.split("\nSTDOUT\n", 1)[1].split("\nSTDERR\n", 1)
        return entry["exit_code"], stdout, stderr

    assert report["fixed_pack"]["passed"] and report["fixed_pack"]["type_audit_passed"]
    pack_audits = report["fixed_pack"]["type_audits"]
    assert len(pack_audits) == 16
    assert {row["name"] for row in pack_audits} == set(report["fixed_pack"]["expected_roots"])
    assert all(set(row["axioms"]) <= APPROVED_AXIOMS and row["type"] for row in pack_audits)
    assert len(report["views"]) == 6
    for index, view in enumerate(report["views"]):
        assert view["canonical_admitted"] is False and view["positive_diagnostic_passed"] is True
        assert all(p["own_provider_selected"] for p in view["direct_imports"].values())
        path = run / view["harness"]
        assert sha(path) == view["harness_hashes"]["sha256_bytes"]
        nonce = "freshReference20261201_" + str(index)
        observed = evaluate_report(*output(view["positive_run"]), nonce)
        assert observed == view["diagnostic_evaluator_outcome"] and observed["status"] == "certified"
        assert len(view["type_audits"]) == 2
        assert view["type_audits"][0]["name"] == view["root"]
        assert set(view["type_audits"][0]["axioms"]) == set(observed["axioms"])
        assert view["type_audits"][1]["owner_module"] in view["formal_context"]["imports"]
        for kind, negative in view["negative_controls"].items():
            observed = evaluate_report(*output(negative["run"]), nonce)
            assert observed == negative["outcome"] and negative["expected_rejection_observed"]
            assert observed["reason"] == ("sorry_axiom" if kind == "sorry" else "unproven")
    assert report["ambient_type_audit_passed"] and len(report["ambient_type_audits"]) == 11
    result = {"integrity_checks_passed": True, "receipt_sha256": sha(run / "receipt.json"),
        "validator_sha256": sha(Path(__file__)),
        "providers": len(report["providers"]), "inherited_project_artifacts": len(report["inherited_project_providers"]),
        "fixed_pack_roots": 16, "positive_views": 6, "actual_negative_controls": 12,
        "benchmark_admitted": False, "source_alignment_reviewed_current_context": False}
    target = run / "integrity-check.json"
    if target.exists():
        assert json.loads(target.read_text(encoding="utf-8")) == result
    else:
        target.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
