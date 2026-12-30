"""In-memory, invented protocol examples only. No file inputs, Lean or model calls."""

import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))
try:
    from qcb_proof_session import ProofSession, SessionLimits, bound_reply
    from repair_audit import audit_repair
finally:
    sys.path.pop(0)


def fictional_task():
    return {
        "schema_version": "qcb.proof_obligation_task.v1",
        "core_id": "imaginary", "contract_hash": "fictional", "family": "toy",
        "split": "dev", "snapshot_id": "invented", "library_revision": "absent",
        "imports": ["Imaginary"], "question": "Synthetic protocol exercise",
        "assumptions": [], "conventions": [], "root_id": "end",
        "nodes": [
            {"id": "left", "target": "Imaginary.Left", "depends_on": []},
            {"id": "right", "target": "Imaginary.Right", "depends_on": []},
            {"id": "end", "target": "Imaginary.Join", "depends_on": ["left", "right"]},
        ],
        "interfaces": [], "alignment_status": "fictional",
    }


class Script:
    execution_class = "fixture"
    isolated = False

    def __init__(self, *statuses, message="private diagnostic"):
        self.script = iter(statuses)
        self.message = message

    async def verify(self, request):
        status = next(self.script)
        if isinstance(status, Exception):
            raise status
        return bound_reply(request, status=status, execution_id=request["request_id"],
                           diagnostics="" if status == "verified" else self.message)


async def act(session, kind, **fields):
    return await session.act({"kind": kind, "state_id": session.state_id, **fields})


async def submit(session, text, node="end"):
    return await act(session, "submit", node_id=node, proof=text)


class RepairAuditTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.task = fictional_task()
        self.policy = dict(mode="root_only", exposure="closed_book",
                           execution_class="fixture", limits=SessionLimits())

    def session(self, *statuses, **kwargs):
        settings = {k: self.policy[k] for k in ("mode", "exposure", "limits")}
        return ProofSession(self.task, Script(*statuses, **kwargs), **settings)

    async def audit(self, report):
        return await audit_repair(self.task, report, **self.policy)

    async def rejected(self, report):
        with self.assertRaises(ValueError) as error:
            await self.audit(report)
        self.assertEqual(str(error.exception), "Invalid or unsupported proof session")
        self.assertIsNone(error.exception.__context__)

    async def completed(self):
        session = self.session("compile_error", "verified", "verified")
        await submit(session, "private first string")
        await submit(session, "private replacement")
        await act(session, "finish")
        return session.report()

    async def test_interleaving_dependencies_and_separate_replay(self):
        self.policy.update(mode="proof_dag", exposure="approved_interface")
        session = self.session("compile_error", "verified", "compile_error",
                               "verified", "verified", "timeout", "verified")
        await submit(session, "premature")
        await submit(session, "first", "left")
        await submit(session, "other", "right")
        await act(session, "explain", answer="private text")
        await act(session, "search", query="private query")
        await submit(session, "another", "left")
        await submit(session, "revision", "left")
        await submit(session, "immutable", "left")
        await submit(session, "join")
        await act(session, "finish")
        await act(session, "finish")
        report = session.report()
        original = copy.deepcopy(report)
        with patch.object(ProofSession, "_check", side_effect=AssertionError("live check")):
            result = await self.audit(report)
        self.assertEqual(report, original)
        self.assertEqual(result["submit_checks"]["compile_error"], 2)
        self.assertEqual(result["submit_checks"]["verified"], 3)
        self.assertEqual(result["first_check_verified"], 2)
        self.assertEqual(result["action_api_blocks"], 2)
        self.assertEqual(result["nodes_with_compile_error"], 1)
        self.assertEqual(result["revised_text_verified"], 1)
        self.assertEqual(result["revised_with_diagnostic_text"], 1)
        self.assertEqual(result["replay_checks"]["timeout"], 1)
        self.assertEqual(result["replay_checks"]["verified"], 1)
        self.assertIsNone(result["progress_label"])
        for tag in ("execution_authenticated", "formal_certificate_issued", "model_performance_measured"):
            self.assertIs(result[tag], False)
        for secret in ("private", "imaginary", "left", "dev", "revision", "fixture_placeholder"):
            self.assertNotIn(secret, json.dumps(result))

    async def test_reverted_or_identical_text_is_distinct_from_revision(self):
        for failed in (["x"], ["x", "y"]):
            with self.subTest(attempts=len(failed)):
                session = self.session(*(["compile_error"] * len(failed)), "verified")
                for text in failed:
                    await submit(session, text)
                await submit(session, "x")
                result = await self.audit(session.report())
                self.assertEqual(result["previously_failed_text_verified"], 1)
                self.assertEqual(result["revised_text_verified"], 0)
                self.assertEqual(result["replay_checks"]["verified"], 0)

    async def test_environment_errors_api_errors_and_rejected_actions(self):
        session = self.session("timeout", OSError(), ValueError(), "verified")
        await session.act({"kind": "submit", "state_id": "stale"})
        await act(session, "search", query="unavailable")
        for i in range(4):
            await submit(session, str(i))
        result = await self.audit(session.report())
        self.assertEqual(result["submit_checks"], {
            "verified": 1, "compile_error": 0, "timeout": 1, "api_error": 1, "verifier_error": 1,
        })
        self.assertEqual(result["verified_after_api_or_environment_only"], 1)
        self.assertEqual(result["action_api_blocks"], 2)
        self.assertEqual(result["revised_text_verified"], 0)

    async def test_unbound_timeout_only_has_the_session_diagnostic(self):
        session = self.session(TimeoutError())
        await submit(session, "first")
        self.assertEqual((await self.audit(session.report()))["submit_checks"]["timeout"], 1)
        # Change every copy consistently. Comparing the event and attempt alone
        # would miss that the session emits a fixed message for this exception.
        edited = json.loads(json.dumps(session.report()).replace(
            "Verification timed out.", "private altered timeout"))
        await self.rejected(edited)

    async def test_unrecorded_action_is_outside_the_audit(self):
        self.policy.update(limits=SessionLimits(max_actions=1))
        session = self.session("compile_error")
        await submit(session, "attempt")
        extra = await submit(session, "outside the log")
        self.assertEqual(extra["failure_class"], "BUDGET_EXHAUSTED")
        report = session.report()
        self.assertEqual(len(report["events"]), 1)
        self.assertEqual((await self.audit(report))["budget_blocks"], 0)

    async def test_call_and_search_limits_leave_unresolved_failures(self):
        self.policy.update(exposure="approved_interface",
                           limits=SessionLimits(max_verifier_calls=1, max_searches=1, max_actions=4))
        session = self.session("compile_error")
        await act(session, "search", query="one")
        await act(session, "search", query="two")
        await submit(session, "first")
        await submit(session, "second")
        report = session.report()
        self.assertEqual(report["metrics"]["repair_attempts"], 1)
        result = await self.audit(report)
        self.assertEqual(result["budget_blocks"], 2)
        self.assertEqual(result["unresolved_after_compile_error"], 1)
        self.assertEqual(result["revised_text_verified"], 0)
        self.assertEqual(sum(result["submit_checks"].values()), 1)

    async def test_wall_expiry_does_not_consume_an_action(self):
        session = self.session()
        session._started -= session.limits.wall_seconds + 1
        await submit(session, "late")
        report = session.report()
        self.assertEqual((await self.audit(report))["budget_blocks"], 1)
        report["metrics"]["wall_seconds"] = 0
        await self.rejected(report)

    async def test_compact_receipts_use_full_attempts(self):
        self.policy.update(limits=SessionLimits(max_observation_chars=8192))
        session = self.session("compile_error", "verified", message="z\x00" * 2000)
        await submit(session, "x")
        await submit(session, "y")
        report = session.report()
        response = report["events"][0]["response"]
        self.assertTrue(response["feedback_truncated"])
        self.assertEqual(len(response["evidence"]["diagnostics"]), 1000)
        self.assertEqual((await self.audit(report))["revised_with_diagnostic_text"], 1)
        report["attempt_evidence"]["end"][0]["diagnostics"] = "a\x00" + "z\x00" * 1999
        await self.rejected(report)

    async def test_only_the_last_compact_replay_has_a_full_receipt(self):
        self.policy.update(limits=SessionLimits(max_observation_chars=8192))
        session = self.session("verified", "compile_error", "verified", message="z\x00" * 2000)
        await submit(session, "x")
        compact = await act(session, "finish")
        self.assertTrue(compact["feedback_truncated"])
        self.assertIn("receipt_hash", compact["final_replay"])
        counts = await self.audit(session.report())
        self.assertEqual(counts["replay_checks"]["compile_error"], 1)
        self.assertEqual(counts["nodes_with_compile_error"], 0)
        await act(session, "finish")
        # The success replaces the only full copy of the earlier receipt.
        # Its digest alone cannot reconstruct the original diagnostics.
        await self.rejected(session.report())

    async def test_no_diagnostic_text_and_failed_replay(self):
        session = self.session("compile_error", "verified", "compile_error", message="")
        await submit(session, "x")
        await submit(session, "y")
        await act(session, "finish")
        result = await self.audit(session.report())
        self.assertEqual(result["revised_text_verified"], 1)
        self.assertEqual(result["revised_with_diagnostic_text"], 0)
        self.assertEqual(result["replay_checks"]["compile_error"], 1)
        self.assertEqual(result["submit_checks"]["compile_error"], 1)

    async def test_blocked_verifier_and_v2(self):
        self.task.update(schema_version="qcb.proof_obligation_task.v2", universe_parameters=["u"])
        self.policy.update(execution_class="blocked")
        session = ProofSession(self.task, mode="root_only", exposure="closed_book")
        await submit(session, "placeholder")
        result = await self.audit(session.report())
        self.assertEqual(result["submit_checks"]["verifier_error"], 1)
        self.assertEqual(result["nodes_with_compile_error"], 0)

    async def test_report_and_budget_mutations(self):
        record = await self.completed()
        for where, value in [
            (("core_id",), "private identity"), (("task_hash",), "0" * 64),
            (("mode",), "proof_dag"), (("exposure",), "approved_interface"),
            (("extra",), "private data"), (("execution_class",), "blocked"),
            (("formal_root_checked",), True), (("model_performance_measured",), True),
            (("metrics", "accepted_obligations"), True), (("metrics", "verifier_calls"), 2),
            (("metrics", "wall_seconds"), float("nan")), (("limits", "max_actions"), 1024),
            (("events", 1, "action", "state_id"), "stale"), (("events", 1, "action", "proof"), "edited"),
            (("events", 0, "response", "evidence", "failure_class"), "API_BLOCKED"),
            (("events", 1, "response", "observation", "remaining_actions"), -1),
            (("final_replay", "proof_sha256"), "a" * 64), (("final_replay", "execution_id"), "1"),
            (("attempt_evidence", "end", 0, "seconds"), -1),
            (("attempt_evidence", "end", 1, "request_hash"), record["attempt_evidence"]["end"][0]["request_hash"]),
            (("attempt_evidence", "end", 1, "axioms"), ["unsupported"]),
            (("attempt_evidence", "end", 1, "kernel_checked"), True),
        ]:
            with self.subTest(where=where):
                report = copy.deepcopy(record)
                target = report
                for key in where[:-1]:
                    target = target[key]
                target[where[-1]] = value
                await self.rejected(report)

    async def test_missing_and_extra_attempts_or_events(self):
        record = await self.completed()
        for key in ("attempt_evidence", "events"):
            for extra in (True, False):
                with self.subTest(key=key, extra=extra):
                    report = copy.deepcopy(record)
                    items = report[key] if key == "events" else report[key]["end"]
                    if extra:
                        items.append(items[-1])
                    else:
                        items.pop()
                    await self.rejected(report)

    async def test_untrusted_shapes_are_rejected_without_echo(self):
        cycle = []
        cycle.append(cycle)
        for value in (None, "secret", object(), {1: "secret"}, {"private": cycle},
                      {"events": [None]}, ["x" * (10 * 1024 * 1024)], {"key": "\ud800"}):
            await self.rejected(value)


if __name__ == "__main__":
    unittest.main()
