"""Independent frozen reader/CI metadata checks; never build a site or run Lean.

Requires PyYAML only for this review's independent workflow parser. Historical
commands are PLANNED, not executed. All observations are emitted to stdout.
"""
from __future__ import annotations
import argparse
from collections import Counter
from contextlib import redirect_stdout, redirect_stderr
import hashlib
import importlib
import io
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[4]
FREEZE = "reports/lean-433-migration/c413-current-main/current-reader-integration/source-freeze-001.json"
FREEZE_SHA = "bc54e37dee38bdee1c16ff2c534d51ec50a717d9c8137a3d8cba3ae7e682b8f6"
OLD = "b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5"
RUNTIME = "32a5cc29db08839cd2429e0d60ad3a386c4223d7"
BASE = "4e83c962dfeb1a3202e0cfcee487876bf9bdba8b"
BENCH = "benchmarks/quantumcomputingbench/"
CALLS, GUARD = Counter(), Counter()
HIST = None


def require(value, reason):
    if not value:
        raise AssertionError(reason)


def sha(value):
    return hashlib.sha256(value).hexdigest()


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args],
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0"})


def audit(event, args):
    if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        path = Path(os.fsdecode(args[0])).resolve()
        if any(p.lower() in {".lake", "_out"} for p in path.parts):
            GUARD["live_artifact_attempts"] += 1
            raise AssertionError("live Lean/site artifacts forbidden")
        mode, flags = args[1:3]
        writing = isinstance(mode, str) and any(c in mode for c in "wax+")
        writing = writing or isinstance(flags, int) and bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC))
        if writing and any(path.is_relative_to(root) for root in (ROOT, HIST)):
            GUARD["source_write_attempts"] += 1
            raise AssertionError("source checkout writes forbidden")
    if event in {"os.remove", "os.rename", "os.rmdir", "os.mkdir"}:
        for arg in args[:2] if event == "os.rename" else args[:1]:
            if isinstance(arg, (str, bytes, os.PathLike)):
                path = Path(os.fsdecode(arg)).resolve()
                if any(path.is_relative_to(root) for root in (ROOT, HIST)):
                    GUARD["source_write_attempts"] += 1
                    raise AssertionError("source checkout mutation forbidden")
    if event.startswith("socket."):
        raise AssertionError("network forbidden")
    if event == "subprocess.Popen":
        argv = subprocess.list2cmdline(args[1]) if isinstance(args[1], list) else args[1]
        cwd = Path(args[2]).resolve() if args[2] else Path.cwd().resolve()
        tails = [
            ["cat-file", "--batch"], ["ls-tree", "-r", "-z", RUNTIME, "--", BENCH],
            ["show", BASE + ":.gitattributes"], ["rev-parse", "--git-path", "info/attributes"],
            ["-c", "core.attributesFile=" + os.devnull, "check-attr", "--source=" + BASE, "-z", "--stdin", "text", "eol"],
            ["ls-tree", "-r", "--name-only", OLD],
            ["ls-tree", "-r", "--name-only", OLD, "website/scripts"],
            ["show", OLD + ":.github/workflows/quantumcomputingbench.yml"], ["rev-parse", "HEAD"],
        ]
        accepted = {}
        for root in (ROOT, HIST):
            for tail in tails:
                name = "check-attr" if tail[0] == "-c" else tail[0]
                accepted[subprocess.list2cmdline(["git", "-C", str(root), *tail])] = name
                if cwd == root:
                    accepted[subprocess.list2cmdline(["git", *tail])] = name
        require(argv in accepted, "unexpected/non-read-only subprocess")
        CALLS[accepted[argv]] += 1


def frozen():
    raw = (ROOT / FREEZE).read_bytes()
    require(sha(raw) == FREEZE_SHA, "freeze001 changed")
    packet = json.loads(raw)
    require(len(packet["files"]) == 17, "exact seventeen-file scope required")
    for path, expected in packet["files"].items():
        value = (ROOT / path).read_bytes()
        require({"sha256_raw": sha(value), "sha256_lf": sha(value.replace(b"\r\n", b"\n"))} == expected,
                "frozen dispatch source changed: " + path)
    return packet


def main():
    global HIST
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical-root", required=True, type=Path)
    args = parser.parse_args()
    HIST = args.historical_root.resolve()
    sys.addaudithook(audit)
    before = frozen()
    sys.path.insert(0, str(ROOT))
    import yaml
    from website.scripts import qcb_contract_lanes as lanes
    from website.scripts import qcb_current_reader as current
    from website.scripts import quantumcomputingbench as reader
    tests = importlib.import_module("website.scripts.test_qcb_current_reader")
    lane_tests = importlib.import_module("website.scripts.test_qcb_contract_lanes")
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromModule(m) for m in (tests, lane_tests))
    result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
    require(result.wasSuccessful() and result.testsRun == 29, "twenty-nine dispatch tests failed")
    provider = tests.QualifiedCurrentReaderParityTests.provider
    require(provider.identity["qualification_digest"] == before["current_provider_qualification"], "not the actual frozen qualified provider")
    with patch.object(reader, "_historical_course_reader", side_effect=AssertionError("legacy course loader")), \
         patch.object(reader, "read_json", side_effect=AssertionError("legacy warmup loader")):
        reader.course_reader(provider); reader.formal_warmups(provider)
    import qcb_learning_reference, qcb_learning_validity
    with patch.object(qcb_learning_reference, "qualify", side_effect=AssertionError("legacy qualifier")), \
         patch.object(qcb_learning_validity, "load_cohort", side_effect=AssertionError("legacy cohort loader")):
        reader.diagnostic_reader(provider)
    assignment = lanes.assignment(ROOT)
    old_paths = git(ROOT, "ls-tree", "-r", "--name-only", OLD).decode().splitlines()
    old_tests = {p for p in old_paths if p.startswith(BENCH + "tests/test_") and p.endswith(".py")}
    old_web = {p for p in old_paths if p.startswith("website/scripts/") and p.endswith(".py")
               and Path(p).name.startswith(("test_qcb_", "test_quantumcomputingbench"))
               and p != lanes.BROWSER_TEST}
    expected_current = {BENCH + "tests/" + name for name in
        ("test_runtime_association.py", "test_runtime_inputs.py", "test_current_release.py", "test_current_admission.py")}
    expected_current |= {"website/scripts/test_qcb_current_reader.py", "website/scripts/test_qcb_contract_lanes.py"}
    require(set(assignment["historical"]) == old_tests | old_web and set(assignment["current"]) == expected_current,
            "actual exhaustive test epoch assignment differs")
    baseline_raw = git(ROOT, "show", OLD + ":.github/workflows/quantumcomputingbench.yml")
    baseline = yaml.safe_load(baseline_raw)
    expected_commands = [line for step in baseline["jobs"]["contracts"]["steps"] if "run" in step
                         for line in step["run"].splitlines()
                         if line and line != "python -m pip install -r " + BENCH + "requirements.txt"]
    require(lanes.workflow_commands(baseline_raw.decode()) == expected_commands,
            "independent YAML parser found lost/reordered old workflow commands")
    historical_plan = lanes.planned_commands(HIST, "historical", Path("REVIEW_OUTPUT"))
    cli_count = sum(command[1:3] != ["-m", "unittest"] for command in historical_plan)
    require(len(historical_plan) == 36 and cli_count == 33, "full old36/CLI33 plan differs")
    planned_web = {word for command in historical_plan for word in command if word.startswith("website.scripts.test_")}
    require(planned_web == {lanes.module(p) for p in old_web}, "not all frozen old website unittest modules retained")
    current_plan = lanes.planned_commands(ROOT, "current", Path("REVIEW_OUTPUT"))
    require(len(current_plan) == 3 and set(current_plan[0][3:-1]) == {lanes.module(p) for p in expected_current}
            and current_plan[1][-1] == "validate" and "smoke" in current_plan[2], "current test/validate/smoke plan differs")
    workflows = {name: yaml.safe_load((ROOT / ".github/workflows" / name).read_bytes())
                 for name in ("pages.yml", "quantumcomputingbench.yml", "qcb-release-contracts.yml")}
    contracts = workflows["qcb-release-contracts.yml"]["jobs"]
    require(set(contracts) == {"historical-contracts", "current-contracts"}, "contract job omission")
    for job in contracts.values():
        require(job["strategy"]["matrix"]["os"] == ["ubuntu-latest", "windows-latest"], "platform dropped")
        require(job["strategy"]["fail-fast"] is False and not job.get("continue-on-error", False), "contract failures suppressed")
        require(not any(step.get("continue-on-error", False) for step in job["steps"]), "step failure suppressed")
    pages = workflows["pages.yml"]["jobs"]
    require(pages["qcb-contracts"]["uses"] == "./.github/workflows/qcb-release-contracts.yml"
            and pages["verify"]["needs"] == "qcb-contracts" and pages["deploy"]["needs"] == "verify", "Pages bypasses versioned contracts")
    require(workflows["quantumcomputingbench.yml"]["jobs"]["contracts"]["uses"] == pages["qcb-contracts"]["uses"], "QCB CI bypasses shared contracts")
    pages_text = (ROOT / ".github/workflows/pages.yml").read_text(encoding="utf-8")
    for marker in ("run_lean_gate.py", "check_proof_trust.py", "build-blueprint.sh", "container_smoke.py", "build-website.sh"):
        require(marker in pages_text, "original real publication gate lost: " + marker)
    for path in ("scripts/build-website.sh", "scripts/build-website.ps1"):
        source = (ROOT / path).read_text(encoding="utf-8")
        require(source.count("--qa-version qcb-current-lean433-v1") == 3, "publish/check/browser provider mismatch")
        for marker in ("check_research_publications.py", "test_research_browser.py", "test_quantumcomputingbench_browser.py",
                       "check_source_links.py", "sanitize-blueprint-paths.py"):
            require(marker in source, "mandatory source/browser publication guard lost")
    require(frozen() == before, "frozen source changed across review")
    print(json.dumps({"schema_version": "qcb.independent_reader_dispatch_observation.v1",
        "reviewer_identity": "agent-task:lean433-publication-audit", "passed": True,
        "freeze_sha256_raw": FREEZE_SHA, "source_files_raw_and_lf_verified": 17,
        "review_check_sha256_raw": sha(Path(__file__).read_bytes()),
        "actual_tests": {"count": 29, "synthetic_software_tests": 24, "real_qualified_provider_tests": 5, "passed": True},
        "actual_provider_qualification": provider.identity["qualification_digest"],
        "legacy_course_warmup_cohort_loaders_forbidden_with_actual_provider": True,
        "epoch_assignment": assignment,
        "historical_plan_only": {"commands": 36, "CLI_commands": 33, "unittest_commands": 3,
            "independent_YAML_parser_matches_all_old_workflow_commands": True,
            "all_frozen_QCB_website_modules_covered": True, "executed_here": False},
        "current_plan_only": {"test_modules": 6, "validate": True, "smoke": True, "executed_here": False},
        "both_platforms_and_both_epochs_required_before_Pages": True,
        "frozen_source_unchanged": True, "read_only_git_calls": dict(sorted(CALLS.items())),
        "forbidden_live_artifact_attempts": GUARD["live_artifact_attempts"], "source_write_attempts": GUARD["source_write_attempts"],
        "Lean_executed": False, "site_build_executed": False, "browser_executed": False,
        "container_executed": False, "required_CI_executed": False, "deployment_approved": False}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
