"""Exercise count boundaries using only invented graphs and simulated checks."""

import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from copy import deepcopy

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))
try:
    from qcb_core import digest
    from qcb_lean_course import topology
    from qcb_model_loop import fixture_config, run_episode
    from qcb_proof_session import TASK_SCHEMA, UNIVERSE_TASK_SCHEMA, ProofSession, SessionLimits, bound_reply
    from completion_budget import completion_budget, course_budget, validated_budget
finally:
    sys.path.pop(0)


def task():
    # The shared prerequisite occurs on both paths to the root.
    parents = {"a": [], "b": ["a"], "c": ["a"], "root": ["b", "c"]}
    return dict(schema_version=TASK_SCHEMA, core_id="toy", contract_hash="f" * 64,
                family="toy", split="train", snapshot_id="toy", library_revision="a" * 40,
                imports=["Init"], assumptions=[], conventions=[], question="FICTIONAL_MARKER",
                alignment_status="toy", root_id="root", interfaces=[],
                nodes=[dict(id=node, target="True", depends_on=deps) for node, deps in parents.items()])


def profile(mode="proof_dag", exposure="approved_interface", calls=8):
    return dict(schema_version="qcb.agentic_run_config.v1",
                condition=dict(purpose="formal_proof", mode=mode, exposure=exposure),
                limits=dict(max_calls=calls), adapter=None, model=None,
                session_limits=dict(max_actions=8, max_verifier_calls=6, max_searches=1))


def course(*sizes):
    return dict(schema_version="qcb.lean_course.v1", entries=[
        dict(core_id=f"FICTIONAL_MARKER_{i}", view_id=f"FICTIONAL_VIEW_{i}",
             topology=dict(evidence_class="evaluator_supplied_AND_obligation_graph", obligation_nodes=n))
        for i, n in enumerate(sizes)])


class CountTests(unittest.TestCase):
    def test_single_root_chain_and_provider_maximum(self):
        for size in (1, 3, 31, 32):
            item = task()
            item["nodes"] = [dict(id=f"n{i}", target="True", depends_on=[f"n{i-1}"] if i else [])
                             for i in range(size)]
            item["root_id"] = f"n{size-1}"
            p = profile(calls=32)
            p["session_limits"].update(max_actions=40, max_verifier_calls=40)
            row = completion_budget(item, p)["scenarios"]["minimum"]
            self.assertEqual(row["required"]["provider_calls"], size+1)
            self.assertEqual(row["fits_counts"], size < 32)

    def test_shared_prerequisite_once_and_explicit_replay(self):
        item = task()
        item["nodes"].reverse()
        rows = completion_budget(item, profile(calls=4))["scenarios"]
        self.assertEqual(rows["minimum"]["required"],
                         dict(provider_calls=5, actions=5, verifier_calls=5, searches=0))
        self.assertEqual(rows["minimum"]["exceeds"], ["provider_calls"])
        self.assertTrue(completion_budget(item, profile(calls=5))["scenarios"]["minimum"]["fits_counts"])
        item.update(schema_version=UNIVERSE_TASK_SCHEMA, universe_parameters=["u"])
        root = completion_budget(item, profile("root_only", calls=2))["scenarios"]
        self.assertTrue(root["minimum"]["fits_counts"])
        self.assertFalse(root["one_explanation"]["fits_counts"])

    def test_extra_actions_and_checks_bind_separately(self):
        p = profile()
        p["session_limits"].update(max_actions=6, max_verifier_calls=5)
        rows = completion_budget(task(), p)["scenarios"]
        self.assertTrue(rows["one_search"]["fits_counts"])
        self.assertTrue(rows["one_explanation"]["fits_counts"])
        self.assertEqual(rows["one_failed_check"]["exceeds"], ["verifier_calls"])
        self.assertEqual(rows["all_three"]["exceeds"], ["actions", "verifier_calls"])
        closed = completion_budget(task(), profile(exposure="closed_book"))["scenarios"]
        self.assertIsNone(closed["one_search"])
        self.assertIsNone(closed["all_three"])
        self.assertTrue(closed["explanation_and_failed_check"]["fits_counts"])

    def test_task_validation_precedes_counting_even_in_root_only(self):
        for change in (lambda t: t["nodes"][0].update(depends_on=["root"]),
                       lambda t: t["nodes"][1].update(depends_on=["missing"]),
                       lambda t: t["nodes"][-1].update(depends_on=["b"]),
                       lambda t: t["nodes"][1].update(id="a"),
                       lambda t: t.update(reference_answer="FICTIONAL_MARKER")):
            item = task()
            change(item)
            with self.assertRaisesRegex(ValueError, "^Invalid evaluator task$"):
                completion_budget(item, profile("root_only"))

    def test_invalid_limits_and_conditions(self):
        for key, field, value in (("limits", "max_calls", True), ("limits", "max_calls", 33),
                                  ("session_limits", "max_actions", 0),
                                  ("session_limits", "max_verifier_calls", 2.0),
                                  ("session_limits", "max_searches", 100001),
                                  ("condition", "purpose", "explanation_only"),
                                  ("condition", "mode", "unknown"), ("condition", "exposure", "unknown")):
            p = profile()
            p[key][field] = value
            with self.assertRaises(ValueError):
                course_budget(course(1), p)

    def test_course_counts_each_short_entry_once(self):
        roster = course(1, 7, 8, 8)
        p = profile(exposure="closed_book")
        before = deepcopy((roster, p))
        result = course_budget(roster, p)
        self.assertEqual((roster, p), before)
        self.assertNotIn("FICTIONAL", json.dumps(result))
        self.assertIsNone(result["scenarios"]["one_search"])
        self.assertEqual(result["scenarios"]["minimum"], dict(
            fits_counts=1, short=3, exceeds=dict(provider_calls=2, actions=2, verifier_calls=3, searches=0)))
        self.assertEqual(course_budget(roster, profile("root_only"))["scenarios"]["minimum"]["fits_counts"], 4)

    def test_refuse_duplicate_or_unusable_course_metadata(self):
        invalid = [course(), course(0), course(33), course(True), course(1.0)]
        for field in ("core_id", "view_id"):
            plan = course(1, 2)
            plan["entries"][1][field] = plan["entries"][0][field]
            invalid.append(plan)
        wrong = course(1)
        wrong["entries"][0]["topology"]["evidence_class"] = "module_imports"
        for plan in invalid + [wrong]:
            with self.assertRaisesRegex(ValueError, "^Invalid course count metadata$"):
                course_budget(plan, profile())


class SimulatedChecks:
    execution_class = "fixture"
    isolated = False

    async def verify(self, request):
        status = "compile_error" if request["proof"] == "retry" else "verified"
        return bound_reply(request, status=status, execution_id=request["request_id"])


class SessionTests(unittest.IsolatedAsyncioTestCase):
    async def test_counts_match_session_at_exact_limits(self):
        for mode in ("proof_dag", "root_only"):
            for exposure in ("closed_book", "approved_interface"):
                p = profile(mode, exposure)
                rows = completion_budget(task(), p)["scenarios"]
                for name, row in rows.items():
                    if row is None:
                        continue
                    with self.subTest(mode=mode, exposure=exposure, scenario=name):
                        need = row["required"]
                        limits = SessionLimits(max_actions=need["actions"], max_verifier_calls=need["verifier_calls"],
                                               max_searches=1)
                        session = ProofSession(task(), SimulatedChecks(), mode=mode, exposure=exposure, limits=limits)

                        async def act(kind, **fields):
                            return await session.act(dict(kind=kind, state_id=session.state_id, **fields))

                        if name in ("one_search", "all_three"):
                            await act("search", query="empty")
                        if name in ("one_explanation", "explanation_and_failed_check", "all_three"):
                            await act("explain", answer="toy")
                        nodes = ["root"] if mode == "root_only" else ["a", "b", "c", "root"]
                        if name in ("one_failed_check", "explanation_and_failed_check", "all_three"):
                            await act("submit", node_id=nodes[0], proof="retry")
                        for node in nodes:
                            await act("submit", node_id=node, proof="toy")
                        self.assertFalse(session.report()["protocol_complete"])
                        await act("finish")
                        report = session.report()
                        self.assertTrue(report["protocol_complete"])
                        self.assertFalse(report["formal_root_checked"])
                        metrics = report["metrics"]
                        self.assertEqual(need, dict(actions=metrics["actions"], searches=metrics["retrieval_calls"],
                                                    verifier_calls=metrics["verifier_calls"],
                                                    provider_calls=len(report["events"])))

    async def test_scripted_provider_at_and_below_required_calls(self):
        item = task()
        view = dict(task=item, registry_digest="d" * 64, reference_lineage={},
                    entry=dict(task_hash=digest(item), view_id="toy",
                               allowed_modes=["root_only", "proof_dag"],
                               allowed_exposures=["approved_interface", "closed_book"]))
        with TemporaryDirectory() as tmp:
            for mode in ("root_only", "proof_dag"):
                for exposure in ("approved_interface", "closed_book"):
                    config = fixture_config(mode=mode, exposure=exposure)
                    scenario = "all_three" if exposure == "approved_interface" else "explanation_and_failed_check"
                    floor = completion_budget(item, config)["scenarios"][scenario]["required"]["provider_calls"]
                    for calls in (floor - 1, floor):
                        with self.subTest(mode=mode, exposure=exposure, calls=calls):
                            config["limits"]["max_calls"] = calls
                            path = Path(tmp) / f"{mode}-{exposure}-{calls}"
                            episode = await run_episode(view, config, path, fixture=True)
                            predicted = completion_budget(item, config)["scenarios"][scenario]
                            self.assertEqual(episode["provider_calls"], calls)
                            self.assertEqual(episode["session_report"]["protocol_complete"], predicted["fits_counts"])
                            expected = "fixture_protocol_complete" if calls == floor else "BUDGET_EXHAUSTED"
                            self.assertEqual(episode["status"], expected)
                            self.assertFalse(episode["model_generation_observed"])
                            self.assertFalse(episode["formal_proof_success"])


class AggregateTests(unittest.TestCase):
    def test_peak_is_per_session_and_can_exceed_supported_maximum(self):
        result = course_budget(course(1, 5, 3), profile())
        self.assertFalse(result["topology_rechecked"])
        self.assertEqual(result["peak_required"]["all_three"],
                         dict(actions=9, provider_calls=9, searches=1, verifier_calls=7))
        closed = course_budget(course(32), profile(exposure="closed_book"))
        self.assertIsNone(closed["peak_required"]["one_search"])
        self.assertEqual(closed["peak_required"]["minimum"]["provider_calls"], 33)

    def test_live_course_validator_rechecks_the_graph_and_view_constraints(self):
        item = task()
        identity = {key: item[key] for key in ("core_id", "contract_hash", "family", "split", "snapshot_id")}
        core = dict(identity, item_digest="e" * 64, target_nodes=["anchor"], supporting_nodes=[])
        catalog = dict(cores=[core], catalog_hash="a" * 64, snapshot_id=item["snapshot_id"])
        graph = {"anchor": dict(kind="declaration", open_obligation=False, inventory_status="Compiled")}
        entry = dict(identity, view_id="example", task_hash=digest(item), source_item_digest=core["item_digest"],
                     topology=topology(item), source_node_ids=["anchor"], prerequisite_core_ids=[],
                     skills=["premise_selection"], difficulty=dict(construction_band="D2", rationale="toy",
                     imported_shortcut="none", measured_model_difficulty=None))
        plan = dict(schema_version="qcb.lean_course.v1", entries=[entry], catalog_hash=catalog["catalog_hash"],
                    snapshot_id=item["snapshot_id"], difficulty_status="provisional_author_mathematical_assessment",
                    measured_model_difficulty=None, blind_test=False, new_mathematical_cores=0,
                    prerequisite_edge_kind="pedagogical_not_theorem_dependency", canonical_formal_admissions_changed=False)
        view = dict(task=item, entry={"allowed_modes": ["proof_dag"]})
        provider = SimpleNamespace(course_reader=lambda: (plan, {"example": view}, {}),
                                   catalog=lambda: (catalog, {}, graph))
        report = validated_budget(provider, profile())
        self.assertEqual(report["peak_required"]["minimum"]["provider_calls"], 5)
        with self.assertRaises(ValueError):
            validated_budget(provider, profile("root_only"))
        entry["topology"]["obligation_nodes"] = 3
        with self.assertRaises(ValueError):
            validated_budget(provider, profile())

    def test_validation_is_mandatory_and_conditions_apply_to_every_entry(self):
        plan = course(2, 3)
        views = {entry["view_id"]: {} for entry in plan["entries"]}
        provider = SimpleNamespace(course_reader=lambda: (plan, views, {}), catalog=lambda: ({}, {}, {}))
        with patch("completion_budget.validate_course", return_value=plan) as check:
            result = validated_budget(provider, profile())
            check.assert_called_once_with(plan, views, {}, {})
            self.assertTrue(result["topology_rechecked"])
            self.assertNotIn("FICTIONAL", json.dumps(result))
            for key, value in (("allowed_exposures", ["closed_book"]), ("allowed_modes", ["root_only"]),
                               ("allowed_modes", "proof_dag"), ("allowed_exposures", None)):
                with patch.dict(plan["entries"][-1], {key: value}):
                    with self.assertRaisesRegex(ValueError, "^Course or evaluation condition mismatch$"):
                        validated_budget(provider, profile())
        with patch("completion_budget.validate_course", side_effect=ValueError("FICTIONAL_MARKER")):
            with self.assertRaisesRegex(ValueError, "^Course or evaluation condition mismatch$") as error:
                validated_budget(provider, profile())
            self.assertIsNone(error.exception.__context__)


if __name__ == "__main__":
    unittest.main()
