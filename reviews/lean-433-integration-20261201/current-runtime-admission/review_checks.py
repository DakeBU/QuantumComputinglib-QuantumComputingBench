"""Independent, metadata-only replay of the exact final002 admission packet.

No compiler/model/container is invoked. Positive unit fixtures are synthetic,
not review authority. Run before signing with --phase preapproval, then optionally
after signing with --phase postapproval. JSON observations go only to stdout.
"""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
B = "benchmarks/quantumcomputingbench/"
A = "reports/lean-433-migration/c413-current-main/current-runtime-admission/"
EXPECTED = {
    B + "src/qcb_current_admission.py": "1b260a7699dabd82259a496d5f582e280eb346e1e9e512b601ff83b9ba0aedcd",
    B + "scripts/current_bench.py": "8c638a2a4dc6c4a79154bb99cb08657b2f6c4113dfab443dadfeb711f03d0d23",
    B + "tests/test_current_admission.py": "8ae8360d0102308edf6d7c81434c1b412c09ec83465e3c1f91009aafa729d51f",
    A + "subject-002.json": "205f424cfeec6305bfaba23fe68b602d99c0b69ba3895704d5f24174f3a494a6",
    A + "verification-002.json": "39c62e8c3cfc73b8417893ed0f892d7b602e2c97bd5dc54bf9c20d933b8e6279",
    A + "HANDOFF-002.md": "09331e66d8cb866bc11c53947633f3cb435f47ae614cb5d8f13239def288192a",
}
SUBJECT = "1906d0e47d48cdf93ba62c93b0f08b14cbe256bff4f3ed8b10e04709b34e6a91"
REVIEWER = "agent-task:lean433-publication-audit"
COMMANDS = Counter()
GUARD = Counter()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(value, message):
    if not value:
        raise AssertionError(message)


def audit(event, args):
    if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        path = Path(os.fsdecode(args[0])).resolve()
        if any(part.lower() in {".lake", "_out"} for part in path.parts):
            GUARD["forbidden_live_artifact_attempts"] += 1
            raise AssertionError("live compiler/site artifact access forbidden")
        mode, flags = args[1:3]
        writing = isinstance(mode, str) and any(c in mode for c in "wax+")
        writing = writing or (isinstance(flags, int) and bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC)))
        if writing and path.is_relative_to(ROOT):
            GUARD["repository_write_attempts"] += 1
            raise AssertionError("repository writes forbidden during replay")
    if event in {"os.remove", "os.rename", "os.rmdir", "os.mkdir"}:
        for arg in args[:2] if event == "os.rename" else args[:1]:
            if isinstance(arg, (str, bytes, os.PathLike)) and Path(os.fsdecode(arg)).resolve().is_relative_to(ROOT):
                GUARD["repository_write_attempts"] += 1
                raise AssertionError("repository mutation forbidden during replay")
    if event.startswith("socket."):
        raise AssertionError("network forbidden during replay")
    if event == "subprocess.Popen":
        argv = args[1]
        # Windows audits CreateProcess's already-serialized command line, not
        # the original argument list. Match only five complete known commands;
        # never parse/execute arbitrary strings or accept generic Git options.
        runtime = "32a5cc29db08839cd2429e0d60ad3a386c4223d7"
        authoring_base = "4e83c962dfeb1a3202e0cfcee487876bf9bdba8b"
        tails = {
            "cat-file": ["cat-file", "--batch"],
            "ls-tree": ["ls-tree", "-r", "-z", runtime, "--", B],
            "show": ["show", authoring_base + ":.gitattributes"],
            "rev-parse": ["rev-parse", "--git-path", "info/attributes"],
            "check-attr": ["-c", "core.attributesFile=" + os.devnull, "check-attr",
                           "--source=" + authoring_base, "-z", "--stdin", "text", "eol"],
        }
        allowed = {subprocess.list2cmdline(["git", "-C", str(ROOT), *tail]): name for name, tail in tails.items()}
        command = subprocess.list2cmdline(argv) if isinstance(argv, list) else argv
        require(command in allowed, "unexpected/non-read-only subprocess")
        COMMANDS[allowed[command]] += 1


def frozen_hashes():
    observed = {path: sha((ROOT / path).read_bytes()) for path in EXPECTED}
    require(observed == EXPECTED, "final002 frozen bytes changed")
    for path in list(EXPECTED)[:3]:
        require(sha((ROOT / path).read_bytes().replace(b"\r\n", b"\n")) == EXPECTED[path], "producer LF hash differs")
    return observed


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("preapproval", "postapproval"), required=True)
    args = parser.parse_args()
    sys.addaudithook(audit)
    before = frozen_hashes()
    sys.path.insert(0, str(ROOT / B / "src"))
    import qcb_current_admission as admission
    from qcb_core import digest
    module = load_module("independent_admission_contract_tests", ROOT / B / "tests/test_current_admission.py")
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=0).run(unittest.defaultTestLoader.loadTestsFromModule(module))
    if not result.wasSuccessful():
        print(json.dumps({"failed_test_diagnostics": [{"test": test.id(), "last_line": error.splitlines()[-1]}
            for test, error in result.errors + result.failures]}, sort_keys=True), file=sys.stderr)
    require(result.wasSuccessful() and result.testsRun == 19, "focused contract tests failed")
    subject, data = admission.admission_subject(admission.VERSION)
    coverage_raw = admission._bytes(ROOT, admission.COVERAGE_REVIEW)
    subject["coverage_review_sha256_raw"] = sha(coverage_raw)
    envelope = json.loads((ROOT / A / "subject-002.json").read_bytes())
    require(subject == envelope["subject"] and digest(subject) == envelope["subject_digest"] == SUBJECT,
            "actual complete review subject differs from final002")
    require(len(data["preparation"]["protected_artifacts"]) == 1267, "protected corpus count differs")
    require(len(subject["producer_dependency_bindings"]["imported_release_files_sha256_lf"]) == 11,
            "imported producer dependency count differs")
    require(len(subject["producer_dependency_bindings"]["recorded_runtime_producer_sha256_lf"]) == 4,
            "recorded producer dependency count differs")
    require(set(data["evidence"]) == set(admission.preparation.SCOPES) and len(data["evidence"]) == 12,
            "scope coverage differs")
    stdout, stderr = io.StringIO(), io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        cli_exit = module.cli.main(["--version", admission.VERSION, "validate"])
    if args.phase == "preapproval":
        require(not (ROOT / admission.FINAL_REVIEW).exists(), "preapproval review already exists")
        require(cli_exit == 1 and not stdout.getvalue(), "actual CLI did not fail closed")
        refusal = json.loads(stderr.getvalue())
        require(refusal["status"] == "CURRENT_BENCH_REFUSED" and admission.FINAL_REVIEW in refusal["detail"],
                "actual CLI refusal was not specifically the missing independent review")
        actual = {"qualification_emitted": False, "missing_final_review_refused": True}
    else:
        require(cli_exit == 0 and not stderr.getvalue(), "actual accepted CLI failed")
        validated = json.loads(stdout.getvalue())
        require(validated["passed"] is True and validated["qualification"]["admitted"] is True,
                "actual CLI did not emit qualified recorded evidence")
        require(validated["qualification"]["validation_class"] == "RECORDED_REVIEWED_EVIDENCE_NOT_EXECUTION"
                and validated["qualification"]["local_provider_replayed"] is False
                and validated["qualification"]["candidate_isolated_execution_qualified"] is False,
                "actual CLI widened qualification")
        actual = {"qualification_emitted": True, "registry_hash": validated["registry_hash"],
                  "qualification": validated["qualification"], "validate_passed": True}
    require(frozen_hashes() == before, "frozen source changed across checks")
    print(json.dumps({"schema_version": "qcb.independent_current_admission_observation.v1",
        "reviewer_identity": REVIEWER, "phase": args.phase, "passed": True,
        "review_check_code_sha256_raw": sha(Path(__file__).read_bytes()),
        "final002_frozen_raw_sha256": before, "actual_subject_digest": digest(subject),
        "focused_tests": {"count": result.testsRun, "passed": True, "positive_unit_reviews_are_synthetic": True},
        "actual_cli_exit": cli_exit, "actual_cli": actual,
        "protected_artifact_count": 1267, "source_count": 207, "compiled_module_inventory_count": 202,
        "accepted_scope_names": sorted(data["evidence"]),
        "producer_dependency_counts": {"imported_physical": 11, "separately_recorded_runtime": 4},
        "exact_subject_matches_author_frozen_bytes": True,
        "read_only_git_calls": dict(sorted(COMMANDS.items())),
        "forbidden_live_artifact_attempts": GUARD["forbidden_live_artifact_attempts"],
        "repository_write_attempts": GUARD["repository_write_attempts"],
        "Lean_executed": False, "model_calls": 0, "container_calls": 0,
        "all12_originals_review_reused_not_reperformed": subject["coverage_review_sha256_raw"],
        "execution_authentication_claimed": False, "website_release_approved": False,
        "historical_private_assessment_requalified": False}, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
