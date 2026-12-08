"""Bounded draft metadata/pure tests only; not a release acceptance gate."""
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[4]
WORK = Path(sys.argv[1]).resolve()
HISTORY = Path(sys.argv[2]).resolve()
FILES = ["website/scripts/" + n + ".py" for n in (
    "qcb_current_reader", "quantumcomputingbench", "qcb_lean_downloads", "qcb_lean_qa_reader",
    "qcb_linear_circuit_reader", "qcb_circuit_basics_reader", "qcb_nonlean_browser",
    "test_quantumcomputingbench_browser", "qcb_benchmark_center", "test_qcb_current_reader",
    "qcb_contract_lanes", "test_qcb_contract_lanes")]
FILES += ["scripts/build-website.sh", "scripts/build-website.ps1", ".github/workflows/pages.yml",
          ".github/workflows/quantumcomputingbench.yml", ".github/workflows/qcb-release-contracts.yml"]
sha = lambda raw: hashlib.sha256(raw).hexdigest()
def snapshot():
    return {p: {"sha256_raw": sha((ROOT / p).read_bytes()),
                "sha256_lf": sha((ROOT / p).read_bytes().replace(b"\r\n", b"\n"))} for p in FILES}
before = snapshot()
sys.path.insert(0, str(ROOT))
from website.scripts import qcb_contract_lanes as lanes
from website.scripts import qcb_current_reader as current
from website.scripts.test_qcb_current_reader import CurrentReaderDispatchTests, DisclosedSyntheticProvider
from website.scripts.test_qcb_contract_lanes import ContractLaneTests
suite = unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(c)
                           for c in (CurrentReaderDispatchTests, ContractLaneTests)])
stream = io.StringIO()
result = unittest.TextTestRunner(stream=stream, verbosity=1).run(suite)
commands = lanes.planned_commands(HISTORY, "historical", Path("C:/synthetic-pre-review-output"))
try:
    assignment = lanes.assignment(ROOT)
except ValueError as error:
    assignment = {"status": "FAIL_CLOSED_PENDING_ADMISSION_IMPLEMENTATION", "message": str(error)}
private = WORK / "lean433-qa-map-20261201/historical-supplements/run-004/private"
declarations = json.loads((ROOT / "web/library/declarations.json").read_bytes())["declarations"]
live = {"declaration:" + d["fullName"]: d for d in declarations}
mismatches = []
for version in ("v6", "v7"):
    record = json.loads((private / (version + "-companion.json")).read_bytes())
    manifest, _, _, old_graph = record
    for entry in manifest["entries"]:
        for key in entry["source_node_ids"]:
            old, new = old_graph[key], live[key]
            if (old["source"], old["line"]) != (new["source"], new["line"]):
                    mismatches.append({"version": version, "core_id": entry["core_id"], "id": key,
                                   "source": old["source"], "historical_line": old["line"], "current_line": new["line"]})
fixed_probes = {}
if hasattr(current, "source_anchor"):
    for row in mismatches:
        old = {"source": row["source"], "line": row["historical_line"]}
        live_node = {"source": row["source"], "line": row["current_line"]}
        assert current.source_anchor(live_node, old, historical=True) == old
        assert current.source_anchor(live_node, old, historical=False) == live_node
    fixed_probes["shifted_historical_anchor_selection"] = len(mismatches)
if hasattr(current, "check_evidence_notice"):
    provider = DisclosedSyntheticProvider(); notice = current.evidence_notice(provider)
    current.check_evidence_notice(notice, provider)
    rejected = 0
    for page in ("", notice + notice, notice.replace("Lean 4.33.0", "Lean OTHER")):
        try:
            current.check_evidence_notice(page, provider)
        except ValueError:
            rejected += 1
    assert rejected == 3
    fixed_probes["missing_duplicate_changed_notice_rejected"] = rejected
if hasattr(current, "check_source_links"):
    revision = "b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5"
    path = "QuantumBlockEncoding/RealIsometryCompletion.lean"
    canonical = "https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench/blob/" + revision + "/" + path
    outcomes = {}
    for label, url in {"wrong_owner": canonical.replace("/DakeBU/", "/WRONG/"),
                       "wrong_repository": canonical.replace("QuantumComputinglib-QuantumComputingBench", "WRONG"),
                       "http": canonical.replace("https:", "http:"),
                       "query": canonical + "?synthetic=1"}.items():
        try:
            current.check_source_links('<a href="' + url + '#L107">source</a>', revision, {path: ["L107"]})
        except ValueError:
            outcomes[label] = "REJECTED"
        else:
            outcomes[label] = "ACCEPTED_GAP"
    fixed_probes["source_link_negative_probes"] = outcomes
after = snapshot()
print(json.dumps({"reviewer_identity": "agent-task:lean433-publication-audit",
                  "status": "DRAFT_PRE_REVIEW_NOT_FROZEN_NOT_ACTIVATED",
                  "reviewed_files": before, "same_bytes_after_bounded_checks": before == after,
                  "pure_tests_run": result.testsRun, "pure_tests_passed": result.wasSuccessful(),
                  "real_provider_tests_executed": False,
                  "historical_command_plan": {"commands": len(commands),
                      "CLI_commands": sum(c[1:3] != ["-m", "unittest"] for c in commands),
                      "unittest_invocations": sum(c[1:3] == ["-m", "unittest"] for c in commands),
                      "actual_commands_executed_by_reviewer": 0},
                  "current_epoch_assignment_observation": assignment,
                  "current_notice": current.evidence_notice(DisclosedSyntheticProvider()),
                  "actual_historical_vs_current_declaration_line_differences": mismatches,
                  "new_guard_pure_probes": fixed_probes,
                  "Lean_build_site_generation_browser_or_Git_writes": False,
                  "admission_or_release_approval": False}, indent=2, ensure_ascii=False))
if not result.wasSuccessful() or before != after:
    raise SystemExit(1)
