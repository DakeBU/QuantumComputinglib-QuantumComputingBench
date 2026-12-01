"""Bounded workflow successor review; no exporter, Lean, site or CI execution.

The supplied executable Python is used only for six unit tests and interpreter
metadata. Its absolute location is deliberately absent from public observations.
"""
from copy import deepcopy
import argparse
import hashlib
import importlib
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[4]
BASE = "293df073e9562c2f82d33f100fc7ac20cb704cb8"
PAGES = ".github/workflows/pages.yml"
EXPECTED = {"sha256_raw": "da84cb41cb50e8a02cc4a87b239891338f8d2b927edf3b377eda5d9e1b2f64fd",
            "sha256_lf": "d734c2a513051cb5f46419db396dc58fc33a6f9f5245ca4af89a530992c37a6a"}
FREEZE = "reports/lean-433-migration/c413-current-main/current-reader-integration/source-freeze-001.json"
FREEZE_SHA = "bc54e37dee38bdee1c16ff2c534d51ec50a717d9c8137a3d8cba3ae7e682b8f6"


def require(value, reason):
    if not value:
        raise AssertionError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def hashes(path):
    raw = path.read_bytes()
    return {"sha256_raw": sha(raw), "sha256_lf": sha(raw.replace(b"\r\n", b"\n"))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--executable-python", required=True, type=Path)
    args = parser.parse_args()
    import yaml
    require(sha((ROOT / FREEZE).read_bytes()) == FREEZE_SHA, "old freeze001 changed")
    frozen = json.loads((ROOT / FREEZE).read_bytes())
    for path, expected in frozen["files"].items():
        if path != PAGES:
            require(hashes(ROOT / path) == expected, "other frozen source changed: " + path)
    require(hashes(ROOT / PAGES) == EXPECTED, "reviewed workflow successor changed")
    base_raw = subprocess.check_output(["git", "-C", str(ROOT), "show", BASE + ":" + PAGES])
    base, current = yaml.safe_load(base_raw), yaml.safe_load((ROOT / PAGES).read_bytes())
    require(sha(base_raw) == frozen["files"][PAGES]["sha256_lf"], "293 baseline does not match old reviewed workflow")
    robin = current["jobs"]["robin-export"]
    require(robin == {"runs-on": "ubuntu-latest", "permissions": {"contents": "read"}, "steps": [
        {"uses": "actions/checkout@v5", "with": {"fetch-depth": 0}},
        {"uses": "actions/setup-python@v5", "with": {"python-version": "3.12"}},
        {"run": "python3 -m pip install --only-binary=numpy -r requirements-executable.txt"},
        {"run": "python3 -X faulthandler tools/export_robin_evolution.py --task QBE-ROBIN-BE-WARM-001 --arm warm"}]},
        "new direct Linux diagnostic job differs")
    require(current["jobs"]["verify"]["needs"] == ["qcb-contracts", "robin-export"], "verify can bypass prerequisites")
    normalized = deepcopy(current)
    del normalized["jobs"]["robin-export"]
    normalized["jobs"]["verify"]["needs"] = "qcb-contracts"
    steps = normalized["jobs"]["verify"]["steps"]
    require(steps[1] == {"uses": "actions/setup-python@v5", "with": {"python-version": "3.12"}}, "Python setup not before all verification commands")
    del steps[1]
    install = next(step for step in steps if step.get("name") == "Install executable-verification dependencies")
    require(install["run"] == "python3 -m pip install --only-binary=numpy -r requirements-executable.txt -r benchmarks/quantumcomputingbench/requirements.txt",
            "dependency policy changed beyond numpy wheel requirement")
    install["run"] = install["run"].replace(" --only-binary=numpy", "")
    require(normalized == base, "some original command, condition, job, trigger or deploy gate changed")
    sys.path.insert(0, str(ROOT))
    modules = [importlib.import_module("website.scripts." + name)
               for name in ("test_qcb_current_reader", "test_qcb_contract_lanes")]
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromModule(module) for module in modules)
    results = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
    require(results.wasSuccessful() and results.testsRun == 29, "current29 regression tests failed")
    command = [str(args.executable_python.resolve()), "-B", "-m", "unittest", "tools.test_robin_export", "tools.test_replay_public_cases", "-v"]
    child = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    require(child.returncode == 0 and "Ran 6 tests" in child.stderr and child.stderr.rstrip().endswith("OK"), "six executable unit regressions failed")
    metadata = subprocess.check_output([str(args.executable_python.resolve()), "-B", "-c",
        "import json,sys,numpy,qiskit;print(json.dumps({'python':sys.version.split()[0],'numpy':numpy.__version__,'qiskit':qiskit.__version__}))"], cwd=ROOT, text=True)
    require(json.loads(metadata)["python"].startswith("3.12."), "unit interpreter does not match supported minor")
    for path, expected in frozen["files"].items():
        require(hashes(ROOT / path) == (EXPECTED if path == PAGES else expected), "source changed across regression checks")
    print(json.dumps({"schema_version": "qcb.independent_pages_python312_robin_observation.v1",
        "reviewer_identity": "agent-task:lean433-publication-audit", "passed": True,
        "base_commit": BASE, "pages_source_hashes": EXPECTED, "old_freeze_sha256_raw": FREEZE_SHA,
        "other_sixteen_frozen_files_raw_and_LF_unchanged": True,
        "all_original_workflow_semantics_preserved_after_exact_allowed_normalization": True,
        "new_robin_job_separate_checkout_contents_read_only_no_artifact_transfer": True,
        "verify_requires_both_contracts_and_direct_robin": True,
        "Python312_before_all_verify_Python_commands": True, "numpy_sdist_forbidden_in_both_jobs": True,
        "current_dispatch_tests": {"count": 29, "real_provider_tests": 5, "passed": True},
        "executable_unit_tests": {"count": 6, "passed": True, "stdout_sha256_utf8": sha(child.stdout.encode()),
                                   "stderr_sha256_utf8": sha(child.stderr.encode()), "environment": json.loads(metadata)},
        "review_check_sha256_raw": sha(Path(__file__).read_bytes()),
        "exporter_main_or_Lean_or_CI_executed_by_reviewer": False,
        "Python314_unique_root_cause_proven": False, "Linux_success_claimed": False,
        "old_freeze_review_or_failure_rewritten": False, "Git_writes": False}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
