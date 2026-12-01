"""Python-only NON-ADMITTING release tests; synthetic replay != execution.

Actual immutable public tasks/plans are used for identity tests. Generated nonce,
reply and source records below are disclosed synthetic consistency fixtures, not
actual gate/reference success. No compiler, provider or private export required.
"""
from copy import deepcopy
import hashlib
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from types import SimpleNamespace

B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(B / "src"))
from qcb_core import digest, read_json
from qcb_proof_session import proof_sha
import qcb_current_release as release


def synthetic_case():
    original = {"schema_version": "qcb.proof_obligation_task.v1", "core_id": "synthetic-core",
        "contract_hash": "synthetic-contract", "family": "synthetic-family", "split": "train",
        "snapshot_id": "synthetic-snapshot", "library_revision": release.inputs.OLD_RUNTIME,
        "imports": ["Mathlib"], "question": "SYNTHETIC consistency fixture, not actual proof evidence.",
        "assumptions": [], "conventions": [], "root_id": "root",
        "nodes": [{"id": "root", "target": "True", "depends_on": []}], "interfaces": [],
        "alignment_status": "synthetic_not_semantic_evidence"}
    pair = release.inputs.pair_task(original)
    return {"task": pair["runtime_task"], "task_pair": pair, "view_id": "synthetic-view",
            "references": {"root": "by trivial"}, "controls": {"whole": "by exact True.intro"},
            "negative_controls": {"wrong_target": "by exact False.elim", "sorry_axiom": "by sorry"},
            "allowed_proofs": {"root": ["by trivial", "by exact True.intro", "by exact False.elim", "by sorry"]}}


def synthetic_observation(task, allowed, *, nonce="1" * 32, final=False, proof="by trivial"):
    from qcb_authored_session import AuthoredReferenceVerifier
    request = {"schema_version": "qcb.obligation_check.v1", "task_hash": digest(task), "request_id": "2" if final else "1",
        "node_id": task["root_id"], "imports": task["imports"], "target": task["nodes"][-1]["target"],
        "universe_parameters": task.get("universe_parameters", []), "library_revision": task["library_revision"],
        "proof": proof, "dependency_order": [], "dependencies": {}, "final_replay": final,
        "timeout_seconds": 120, "deadline_monotonic": 123456.0}
    context = SimpleNamespace(task=task, nodes={n["id"]: n for n in task["nodes"]},
        allowlist={key: frozenset(proof_sha(p) for p in values) for key, values in allowed.items()})
    source = AuthoredReferenceVerifier._source(context, request, nonce)
    replay = {"node_id": task["root_id"], "request_hash": digest(request), "execution_id": nonce,
        "final_replay": final, "proof_sha256": proof_sha(proof), "source_sha256": hashlib.sha256(source.encode()).hexdigest(),
        "runtime_checkout_commit": release.inputs.association.SOURCE_COMMIT,
        "proof_inputs_sha256": release.inputs.association.PROOF_DIGEST, "actual_lean_version": "Lean (version 4.33.0, synthetic)",
        "pipeline_sha256": "a" * 64, "exit_code": 0, "status": "verified", "axioms": [], "failure": None,
        "elapsed_seconds": 0.01, "execution_class": "trusted_local_authored_reference", "isolated": False}
    reply = {key: deepcopy(replay[key]) for key in ("request_hash", "proof_sha256", "execution_id", "status",
                                                  "axioms", "execution_class", "isolated")}
    reply.update(kernel_checked=True, failure_class=None)
    return {"request": request, "replay": replay, "reply": reply}


class CurrentReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Serialized actual immutable inputs only. No runtime observation is
        # faked here, and this read does not claim source validation/admission.
        cls.packet = read_json(release.R / release.inputs.INPUT_FILE)
        cls.history = read_json(release.R / release.inputs.HISTORY_FILE)

    def test_unknown_release_version_fails_before_any_input_read(self):
        with patch.object(release, "recorded_inputs", side_effect=AssertionError("must not read")):
            for value in (None, "", "current", "qcb-current-lean433-v2", "../qcb-current-lean433-v1"):
                with self.subTest(version=value), self.assertRaisesRegex(ValueError, "unknown current release"):
                    release.build_requirements(value)

    def test_every_actual_case_has_exact_proof_role_allowlist(self):
        for scope, value in self.packet["scopes"].items():
            for case in value.get("cases", []):
                with self.subTest(scope=scope, case=release.case_id(case)):
                    self.assertTrue(release.proof_roles(case))

    def test_variant_is_pending_and_task_never_changes(self):
        case = synthetic_case(); original = deepcopy(case)
        variant = release.prepare_proof_variant(case, [{"role": "reference:root", "original_proof_sha256": proof_sha("by trivial"),
                                                       "replacement_proof": "by constructor"}])
        self.assertEqual(case, original)
        self.assertEqual(variant["task_pair"], case["task_pair"])
        self.assertFalse(variant["approved"])
        self.assertEqual(variant["status"], release.STATUS)
        self.assertEqual(variant["allowed_proofs"]["root"], ["by constructor", "by exact True.intro", "by exact False.elim", "by sorry"])
        self.assertIn("preserved failed predecessor outcomes", variant["required"])

    def test_unknown_protected_or_unbound_proof_replacement_fails(self):
        base = {"role": "reference:root", "original_proof_sha256": proof_sha("by trivial"), "replacement_proof": "by constructor"}
        for change in ({"role": "negative:sorry_axiom"}, {"role": "unknown"}, {"original_proof_sha256": "0" * 64},
                       {"replacement_proof": ""}, {"replacement_proof": "by trivial"}, {"approved": True}):
            row = {**base, **change}
            with self.subTest(change=change), self.assertRaises(ValueError):
                release.prepare_proof_variant(synthetic_case(), [row])
        with self.assertRaisesRegex(ValueError, "unique"):
            release.prepare_proof_variant(synthetic_case(), [base, base])

    def test_changed_task_negative_or_extra_allowlist_is_not_a_proof_variant(self):
        case = synthetic_case(); case["task"]["nodes"][0]["target"] = "False"
        with self.assertRaises(ValueError):
            release.prepare_proof_variant(case, [])
        for mutate in (lambda c: c["allowed_proofs"]["root"].append("by new_axiom"),
                       lambda c: c["negative_controls"].update(sorry_axiom="by trivial"),
                       lambda c: c["allowed_proofs"].update(extra=["by trivial"])):
            case = synthetic_case(); mutate(case)
            with self.assertRaisesRegex(ValueError, "allowlist"):
                release.proof_roles(case)

    def test_actual_paired_course_uses_unchanged_course_guards(self):
        expected = [9, 13, 18, 21, 23, 25, 29]
        for number, count in enumerate(expected, 1):
            value = release._course_inputs(number, release.R, self.packet, self.history)
            self.assertEqual(len(value["task_pairs"]), count)
            self.assertFalse(value["admitted"])
            original = read_json(release.R / release.B / ("tracks/lean/curriculum/course-v" + str(number) + ".json"))
            restored = deepcopy(value["plan"])
            for before, after in zip(original["entries"], restored["entries"]):
                after["task_hash"] = before["task_hash"]
            self.assertEqual(restored, original)
            self.assertEqual(value["coverage"]["distinct_shared_cores"], count)

    def test_paired_course_cannot_add_drop_relabel_or_change_old_task(self):
        plan = read_json(release.R / release.B / "tracks/lean/curriculum/course-v1.json")
        graph = {n["id"]: n for n in read_json(release.R / release.B / "manifests/release-v3/snapshot.json")["nodes"]}
        cases = [case for scope in ("obligation-pilot", "sequential-pilot", "course-v1")
                 for case in self.packet["scopes"][scope]["cases"]]
        for changed in (cases[:-1], cases + [cases[0]]):
            with self.assertRaisesRegex(ValueError, "exact original membership"):
                release.paired_course(plan, changed, self.history["catalog"], graph)
        for field, value in (("split", "test_public"), ("contract_hash", "changed"), ("task_hash", "0" * 64)):
            changed = deepcopy(plan); changed["entries"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                release.paired_course(changed, cases, self.history["catalog"], graph)

    def test_course_version_has_no_float_bool_or_implicit_unknown_alias(self):
        for value in (0, 8, True, 7.0, "7"):
            with self.assertRaisesRegex(ValueError, "unknown course version"):
                release.prepare_course(value)

    def test_synthetic_pair_checks_consistency_never_claims_execution(self):
        case = synthetic_case(); task = case["task"]; allowed = case["allowed_proofs"]
        observations = [synthetic_observation(task, allowed), synthetic_observation(task, allowed, nonce="2" * 32, final=True)]
        seen = set()
        value = release.validate_fresh_root_pair(task, allowed, observations, pipeline_sha256_raw="a" * 64, seen_execution_ids=seen)
        self.assertEqual(seen, {"1" * 32, "2" * 32})
        self.assertTrue(value["consistency_only"])
        self.assertFalse(value["authenticated_execution"])
        self.assertFalse(value["admitted"])

    def test_missing_reused_or_swapped_final_never_counts_as_fresh_pair(self):
        case = synthetic_case(); task = case["task"]; allowed = case["allowed_proofs"]
        a = synthetic_observation(task, allowed); b = synthetic_observation(task, allowed, nonce="2" * 32, final=True)
        for observations in ([a], [a, a], [b, a]):
            with self.assertRaises(ValueError):
                release.validate_fresh_root_pair(task, allowed, observations, pipeline_sha256_raw="a" * 64, seen_execution_ids=set())
        b = synthetic_observation(task, allowed, final=True)
        with self.assertRaisesRegex(ValueError, "fresh actual execution nonce"):
            release.validate_fresh_root_pair(task, allowed, [a, b], pipeline_sha256_raw="a" * 64, seen_execution_ids=set())

    def test_replay_wrong_runtime_pipeline_source_nonce_or_status_rejected(self):
        case = synthetic_case(); task = case["task"]; allowed = case["allowed_proofs"]
        mutations = {"runtime_checkout_commit": release.inputs.OLD_RUNTIME, "proof_inputs_sha256": "0" * 64,
            "actual_lean_version": "Lean (version 4.29.1, old)", "pipeline_sha256": "0" * 64,
            "source_sha256": "0" * 64, "proof_sha256": "0" * 64, "request_hash": "0" * 64,
            "execution_id": "not-a-nonce", "final_replay": 0, "exit_code": True,
            "failure": "timeout", "elapsed_seconds": math.nan, "status": "api_error", "isolated": True,
            "axioms": ["sorryAx"], "execution_class": "fixture"}
        for field, value in mutations.items():
            observation = synthetic_observation(task, allowed); observation["replay"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                release.validate_replay_binding(task, allowed, observation["request"], observation["replay"],
                    pipeline_sha256_raw="a" * 64, seen_execution_ids=set())

    def test_kernel_reply_cannot_be_a_success_flag_or_unbound_summary(self):
        case = synthetic_case(); task = case["task"]; allowed = case["allowed_proofs"]
        for change in ({"kernel_checked": False}, {"request_hash": "0" * 64}, {"failure_class": "ENV_BLOCKED"}):
            observations = [synthetic_observation(task, allowed), synthetic_observation(task, allowed, nonce="2" * 32, final=True)]
            observations[1]["reply"].update(change)
            seen = set()
            with self.assertRaisesRegex(ValueError, "bound kernel-check"):
                release.validate_fresh_root_pair(task, allowed, observations, pipeline_sha256_raw="a" * 64, seen_execution_ids=seen)
            self.assertEqual(seen, set(), "a failed pair must not partially qualify its nonce set")

    def test_resealed_request_still_cannot_change_targets_imports_or_pin(self):
        case = synthetic_case(); task = case["task"]; allowed = case["allowed_proofs"]
        for key, value in (("target", "False"), ("imports", ["Lean"]), ("library_revision", release.inputs.OLD_RUNTIME),
                           ("universe_parameters", ["u"]), ("task_hash", "0" * 64)):
            observation = synthetic_observation(task, allowed); observation["request"][key] = value
            observation["replay"]["request_hash"] = digest(observation["request"])
            with self.assertRaisesRegex(ValueError, "request/task identity"):
                release.validate_replay_binding(task, allowed, observation["request"], observation["replay"],
                    pipeline_sha256_raw="a" * 64, seen_execution_ids=set())

    def test_negative_control_requires_real_rejection_shape_not_timeout(self):
        case = synthetic_case(); task = case["task"]; allowed = case["allowed_proofs"]
        for proof, code, axioms in (("by sorry", 0, ["sorryAx"]), ("by exact False.elim", 1, [])):
            observation = synthetic_observation(task, allowed, proof=proof)
            replay = observation["replay"]; replay.update(exit_code=code, status="compile_error", axioms=axioms)
            value = release.validate_replay_binding(task, allowed, observation["request"], replay,
                pipeline_sha256_raw="a" * 64, seen_execution_ids=set(), expected_status="compile_error")
            self.assertFalse(value["admitted"])
            replay["failure"] = "timeout"
            with self.assertRaisesRegex(ValueError, "failed or malformed"):
                release.validate_replay_binding(task, allowed, observation["request"], replay,
                    pipeline_sha256_raw="a" * 64, seen_execution_ids=set(), expected_status="compile_error")

    def test_extra_dependency_and_incomplete_and_tail_refused(self):
        case = synthetic_case(); task = case["task"]; allowed = case["allowed_proofs"]
        task["nodes"] = [{"id": "a", "target": "True", "depends_on": []},
                         {"id": "b", "target": "True", "depends_on": ["a"]},
                         {"id": "root", "target": "True", "depends_on": ["b"]}]
        allowed.update(a=["by trivial"], b=["by trivial"])
        observation = synthetic_observation(task, allowed)
        observation["request"]["dependency_order"] = ["b"]
        observation["request"]["dependencies"] = {"b": {"target": "True", "proof": "by trivial",
                                                        "receipt_hash": "0" * 64, "proof_sha256": proof_sha("by trivial")}}
        with self.assertRaisesRegex(ValueError, "incomplete supplied dependency AND tail"):
            release.validate_replay_binding(task, allowed, observation["request"], observation["replay"],
                pipeline_sha256_raw="a" * 64, seen_execution_ids=set())

    def test_pending_candidate_cannot_be_promoted_by_resealing(self):
        requirements = {"requirements_digest": "1" * 64, "source_catalog_hash": release.inputs.association.SOURCE_CATALOG_HASH,
                        "runtime_association_digest": release.inputs.PREPARATION_DIGEST, "validation_class": "synthetic"}
        candidate = release.candidate(requirements)
        self.assertEqual(sum(v.startswith("reference:") for v in candidate["missing"]), 12)
        self.assertIsNone(candidate["qualification_digest"])
        self.assertFalse(candidate["stable"])
        with patch.object(release, "build_requirements", return_value=deepcopy(requirements)), \
             patch.object(release, "_read", side_effect=[requirements, candidate]):
            with self.assertRaisesRegex(ValueError, "PENDING"):
                release.load_current_release(release.VERSION)
        bad = deepcopy(candidate); bad.update(status="ADMITTED", admitted=True, current_benchmark_pass=True)
        bad.pop("candidate_digest"); bad = release._seal(bad, "candidate_digest")
        with patch.object(release, "build_requirements", return_value=deepcopy(requirements)), \
             patch.object(release, "_read", side_effect=[requirements, bad]):
            with self.assertRaisesRegex(ValueError, "tried to admit"):
                release.audit_release(release.VERSION)

    def test_requirements_inventory_exact_ids_epochs_and_no_green_placeholders(self):
        with patch.object(release, "recorded_inputs", return_value=(deepcopy(self.packet), deepcopy(self.history))):
            requirements = release.build_requirements(release.VERSION)
        self.assertEqual(set(requirements["reference_scopes"]), set(release.SCOPES))
        self.assertEqual(len(requirements["course_plan_pairs"]["course-v7"]["task_pairs"]), 29)
        self.assertEqual(len(requirements["reference_scopes"]["learning-validity"]["cases"]), 16)
        self.assertTrue(all(value is None for value in requirements["required_reviews"].values()))
        self.assertTrue(all(value["observation"] is None for value in requirements["historical_supplements"].values()))
        self.assertFalse(requirements["readiness"]["stable"])
        self.assertNotEqual(requirements["requirements_digest"], requirements["source_catalog_hash"])
        self.assertIn("HISTORICAL", requirements["feature_epochs"]["sealed_assessments_and_family_profiles"])

    def test_missing_source_is_refused_never_converted_into_pending_pass(self):
        with patch.object(release.inputs, "build_inputs", side_effect=FileNotFoundError("synthetic missing source")):
            with self.assertRaises(FileNotFoundError):
                release.recorded_inputs()

    def test_all_four_base_pilots_retained_in_every_cumulative_plan(self):
        pilot_cases = [case for scope in ("obligation-pilot", "sequential-pilot")
                       for case in self.packet["scopes"][scope]["cases"]]
        expected = {case["task"]["core_id"]: case["task_pair"]["original_task_hash"] for case in pilot_cases}
        self.assertEqual(set(expected), {"qcb-core-la-102", "qcb-core-sp-005", "qcb-core-sp-007", "qcb-core-sp-008"})
        for version in range(1, 8):
            course = release._course_inputs(version, release.R, self.packet, self.history)
            actual = {row["core_id"]: row["original_task_hash"] for row in course["task_pairs"] if row["core_id"] in expected}
            self.assertEqual(actual, expected)
            self.assertTrue(all(row["view_id"].startswith("qcb-agentic-")
                                for row in course["task_pairs"] if row["core_id"] in expected))

    def test_public_course_api_requires_recorded_source_check(self):
        with patch.object(release, "recorded_inputs", side_effect=FileNotFoundError("synthetic unavailable source")):
            with self.assertRaises(FileNotFoundError):
                release.prepare_course(7)

    def test_reader_data_preserves_projection_identities_and_all_current_inputs(self):
        with patch.object(release, "recorded_inputs", return_value=(deepcopy(self.packet), deepcopy(self.history))):
            value = release.prepare_reader_inputs(release.VERSION)
        self.assertFalse(value["admitted"])
        self.assertFalse(value["stable"])
        self.assertIsNone(value["historical_supplements"])
        self.assertEqual(value["items"], self.history["items"])
        special = value["items"][release.inputs.PRIVATE_CORE]
        self.assertNotEqual(special["original_item_digest"], special["projection_digest"])
        self.assertEqual(len(value["course"]["task_pairs"]), 29)
        self.assertEqual(len(value["diagnostics"]["cases"]), 16)
        self.assertEqual(value["native"], self.packet["scopes"]["native-formal"])
        self.assertEqual(len(value["warmups"]["warmups"]), 3)
        release.inputs.check_public(value)


if __name__ == "__main__":
    unittest.main()
