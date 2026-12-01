"""Python-only admission/CLI contracts. Synthetic reviews NEVER actual approval.

Actual immutable public metadata is used for data identity tests. Positive review
fixtures below exercise the accepting branch only IN MEMORY with an explicit
synthetic-unit identity. No reviewer/receipt is generated or signed on disk.
"""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(B / "src"))
import qcb_current_admission as admission
from qcb_core import digest

SPEC = importlib.util.spec_from_file_location("current_bench_contract_unit", B / "scripts/current_bench.py")
cli = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(cli)


def review(subject="a" * 64):
    return {"schema_version": "qcb.current_runtime_admission_review.v1",
        "verdict": "ACCEPT_CURRENT_RUNTIME_QUALIFICATION", "subject_digest": subject,
        "reviewer_identity": "SYNTHETIC_UNIT_ONLY_NOT_AN_ACTUAL_REVIEW",
        "scope_acceptance": {scope: True for scope in admission.preparation.SCOPES},
        "opaque_course_temporal_metadata_limit_preserved": True,
        "historical_private_assessment_not_requalified": True}


class AdmissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = admission._json(admission.R, admission.inputs.INPUT_FILE)
        cls.preparation = admission._json(admission.R, admission.inputs.association.MANIFEST)
        cls.history = admission.inputs.load_history(admission.R)
        cls.repairs = admission._json(admission.R, admission.P + "repairs.json")
        cls.selected = admission.apply_successors(cls.original, cls.repairs)
        cls.index, cls.entries = admission._corpus(admission.R)
        _, cls.supplements, cls.site = admission._historical(admission.R)
        cls.evidence = admission._scope_evidence(cls.index, cls.entries, cls.original, cls.selected)
        cls.snapshots = admission._provider_snapshots(admission.R, cls.original, cls.history)

    def provider_fixture(self):
        # Data transformations only. NOT the accepting loader or an actual
        # qualification; code review/gate tests below exercise those separately.
        data = {"root": admission.R, "original": self.original, "selected": self.selected,
            "history": self.history, "preparation": self.preparation, "supplements": self.supplements,
            "site": self.site, "evidence": self.evidence,
            "producer_sources": {p: admission.sha((admission.R / p).read_bytes().replace(b"\r\n", b"\n")) for p in admission.PIPELINE},
            **deepcopy(self.snapshots),
            "cohort": admission._json(admission.R, admission.B + "tracks/lean/learning-validity/v1/cohort.json"),
            "blobs": {binding["path"]: (admission.R / binding["path"]).read_bytes()
                      for binding in admission._json(admission.R, admission.B + "tracks/lean/learning-validity/v1/cohort.json")["source_bindings"]},
            "identity": {"version": admission.VERSION, "runtime_revision": admission.RUNTIME, "admitted": True,
                         "qualification_digest": "a" * 64, "SYNTHETIC_UNIT_ONLY": True}}
        return admission.QualifiedProvider(admission._TOKEN, deepcopy(data))

    def test_unknown_version_rejected_before_reading_artifacts(self):
        with patch.object(admission, "_pinned", side_effect=AssertionError("must not read")):
            for version in (None, "current", "../qcb-current-lean433-v1", "qcb-current-lean433-v2"):
                with self.assertRaisesRegex(ValueError, "unknown current admission"):
                    admission.admission_subject(version)

    def test_all_eleven_proofs_are_narrow_changes_not_task_success_flags(self):
        self.assertEqual(len(self.repairs["repairs"]), 11)
        changes = 0
        for scope in admission.preparation.SCOPES:
            for before, after in zip(self.original["scopes"][scope].get("cases", []), self.selected["scopes"][scope].get("cases", [])):
                self.assertEqual(before["task"], after["task"])
                self.assertEqual(before["task_pair"], after["task_pair"])
                self.assertEqual(before.get("negative_controls"), after.get("negative_controls"))
                for category in ("references", "controls"):
                    changes += sum(before.get(category, {}).get(k) != proof for k, proof in after.get(category, {}).items())
        self.assertEqual(changes, 11)
        self.assertFalse(self.selected["admitted"])
        self.assertFalse(self.selected["current_benchmark_pass"])

    def test_wrong_old_proof_target_import_or_allowlist_slot_rejected(self):
        mutations = (
            lambda r: r["repairs"][0].update(original_proof_sha256="0" * 64),
            lambda r: r["repairs"][0].update(candidate_proof_sha256="0" * 64),
            lambda r: r["repairs"][0]["runtime_task"]["nodes"][0].update(target="True"),
            lambda r: r["repairs"][0]["runtime_task"].update(imports=["Lean"]),
            lambda r: r["repairs"][0].update(category="negative_controls"),
            lambda r: r["repairs"].pop(),
            lambda r: r["repairs"].__setitem__(1, deepcopy(r["repairs"][0])))
        for mutate in mutations:
            value = deepcopy(self.repairs); mutate(value)
            with self.assertRaises((ValueError, KeyError)):
                admission.apply_successors(self.original, value)

    def test_twelve_exact_scope_schemas_not_one_blanket_pass(self):
        self.assertEqual(set(self.evidence), set(admission.preparation.SCOPES))
        self.assertEqual(self.evidence["native-formal"]["execution_class"], "trusted_local_fixed_reference_diagnostic")
        shared = admission._content(self.entries, "observations/course/run-001/public/manifest.json")
        self.assertEqual(shared["status"], "diagnostic_partial")
        for scope in ("obligation-pilot", "sequential-pilot", "course-v3", "course-v5", "course-v6", "course-v7"):
            self.assertEqual(self.evidence[scope]["execution_class"], "trusted_local_authored_reference")
            self.assertIsNone(self.evidence[scope]["v2_integrity"])

    def test_missing_scope_or_relabelled_shared_partial_refused(self):
        index = deepcopy(self.index); index["scopes"] = index["scopes"][:-1]
        with self.assertRaisesRegex(ValueError, "scope omission"):
            admission._scope_evidence(index, self.entries, self.original, self.selected)
        entries = deepcopy(self.entries)
        entries["observations/course/run-001/public/manifest.json"]["content"]["status"] = "diagnostic_passed"
        with self.assertRaisesRegex(ValueError, "original scope result/context"):
            admission._scope_evidence(self.index, entries, self.original, self.selected)

    def test_native_wrong_proof_target_or_extra_view_refused(self):
        path = "observations/fixed-native/run-004/receipt.json"
        for mutate in (lambda v: v["views"][3].update(reference_proof="by trivial"),
                       lambda v: v["views"][3]["formal_context"].update(target="True"),
                       lambda v: v["views"].append(deepcopy(v["views"][3])),
                       lambda v: v["fixed_pack"]["expected_roots"].__setitem__(0, "Other.root"),
                       lambda v: v["inherited_project_providers"][0].update(fresh_compile_claimed=True)):
            entries = deepcopy(self.entries); mutate(entries[path]["content"])
            with self.assertRaises(ValueError):
                admission._scope_evidence(self.index, entries, self.original, self.selected)

    def test_learning_current_packet_cannot_revert_failed_old_proof(self):
        route = next(r for r in self.index["scopes"] if r["scope"] == "learning-validity")
        entries = deepcopy(self.entries)
        changed = entries[route["runtime_input"]]["content"]
        repair = next(r for r in self.repairs["repairs"] if r["scope"] == "learning-validity")
        next(p for p in changed["probes"] if p["probe_id"] == repair["probe_id"])["gold"]["reference_proof"] = repair["original_proof"]
        with self.assertRaisesRegex(ValueError, "proof successor"):
            admission._scope_evidence(self.index, entries, self.original, self.selected)

    def test_changed_raw_current_runtime_class_or_final_bool_refused(self):
        route = next(r for r in self.index["scopes"] if r["scope"] == "course-v1")
        def replay_in(value):
            if isinstance(value, dict):
                if "runtime_checkout_commit" in value: return value
                for child in value.values():
                    found = replay_in(child)
                    if found is not None: return found
            elif isinstance(value, list):
                for child in value:
                    found = replay_in(child)
                    if found is not None: return found
            return None
        for key, value in (("runtime_checkout_commit", admission.inputs.OLD_RUNTIME), ("execution_class", "fixture"),
                           ("final_replay", 1), ("isolated", True), ("failure", "timeout")):
            entries = deepcopy(self.entries); replay_in(entries[route["raw_sessions"]]["content"])[key] = value
            with self.assertRaisesRegex(ValueError, "raw replay"):
                admission._scope_evidence(self.index, entries, self.original, self.selected)

    def test_source_objects_bound_to_pinned_epoch_not_new_library_claim(self):
        context = self.preparation["current_context"]
        blobs = admission._git_blobs(admission.R, context["sources"])
        admission.validate_runtime_objects(context, blobs)
        path = next(iter(blobs)); changed = deepcopy(blobs); changed[path] += b"\n-- changed source\n"
        with self.assertRaisesRegex(ValueError, "source drift"):
            admission.validate_runtime_objects(context, changed)
        bad = deepcopy(context); bad["gate"]["record"]["commit"] = "b" * 40
        with self.assertRaisesRegex(ValueError, "runtime gate"):
            admission.validate_runtime_objects(bad, blobs)
        bad = deepcopy(context); bad["local_provider_sha256_raw"].pop(next(iter(bad["local_provider_sha256_raw"])))
        with self.assertRaisesRegex(ValueError, "provider inventory"):
            admission.validate_runtime_objects(bad, blobs)

    def test_unknown_unsafe_path_and_changed_fixed_bytes_refused(self):
        for value in ("../escape", "/absolute", "C:/drive", "double//slash", "dot/./path", "a\\b"):
            with self.assertRaises(ValueError): admission._path(admission.R, value)
        with patch.object(admission, "_bytes", return_value=b"changed"):
            with self.assertRaisesRegex(ValueError, "artifact changed"):
                admission._pinned(admission.R, "synthetic", "a" * 64)

    def test_missing_stale_false_or_self_signed_review_refuses(self):
        for mutate in (lambda r: r.update(subject_digest="b" * 64), lambda r: r.update(verdict="PENDING"),
                       lambda r: r.update(reviewer_identity=admission.AUTHOR), lambda r: r.update(reviewer_identity=""),
                       lambda r: r["scope_acceptance"].pop("native-formal"),
                       lambda r: r["scope_acceptance"].update(**{"course-v1": False}),
                       lambda r: r.update(opaque_course_temporal_metadata_limit_preserved=False)):
            value = review(); mutate(value)
            with patch.object(admission, "_json", return_value=value), self.assertRaisesRegex(ValueError, "review missing or stale"):
                admission._approval(admission.R, "synthetic-review", "a" * 64, admission.preparation.SCOPES)
        with patch.object(admission, "_json", side_effect=FileNotFoundError("synthetic missing review")):
            with self.assertRaises(FileNotFoundError): admission._approval(admission.R, "synthetic-review", "a" * 64, admission.preparation.SCOPES)

    def test_accepting_branch_only_with_complete_synthetic_review_bindings(self):
        subject = {"producer_sources_sha256_lf": {p: "c" * 64 for p in admission.PIPELINE}}
        coverage = {"index_sha256_raw": admission.PINS[admission.E + "index.json"],
            "corpus_sha256_raw": admission.PINS[admission.E + "evidence-corpus.json.gz"],
            "accepted_scopes": list(admission.SCOPE_MAP), "verdict": "ACCEPT_RECORDED_REFERENCE_COVERAGE_WITH_EXPLICIT_LIMITS",
            "schema_version": "qcb.independent_all12_recorded_reference_coverage.v1",
            "canonical_input002_scope_aliases": admission.SCOPE_MAP,
            "coverage_complete_for_exact_selected_package": True, "runtime_revision": admission.RUNTIME,
            "proof_inputs_sha256": admission.PROOF, "admitted": False, "qa_qualified": False}
        raw = json.dumps(coverage).encode()
        bound_subject = {**subject, "coverage_review_sha256_raw": admission.sha(raw)}
        approval = review(digest(bound_subject)); approval["producer_sources_sha256_lf"] = subject["producer_sources_sha256_lf"]
        with patch.object(admission, "admission_subject", return_value=(deepcopy(subject), {})), \
             patch.object(admission, "_bytes", side_effect=lambda root, path: raw if path == admission.COVERAGE_REVIEW else json.dumps(approval).encode()), \
             patch.object(admission, "_json", return_value=approval):
            provider = admission.load_current_admission(admission.VERSION)
        self.assertTrue(provider.identity["admitted"])
        self.assertEqual(provider.identity["validation_class"], "RECORDED_REVIEWED_EVIDENCE_NOT_EXECUTION")
        self.assertFalse(provider.identity["candidate_isolated_execution_qualified"])
        self.assertRegex(provider.identity["qualification_digest"], r"^[0-9a-f]{64}$")

    def test_provider_catalog_retains_distinct_original_projection_item_hashes(self):
        provider = self.provider_fixture(); catalog, items, graph = provider.catalog()
        self.assertEqual(catalog["catalog_hash"], admission.inputs.association.SOURCE_CATALOG_HASH)
        self.assertEqual(len(items), 198); self.assertEqual(len(graph), 5153)
        row = provider.item_identities[admission.inputs.PRIVATE_CORE]
        self.assertNotEqual(row["original_item_digest"], row["projection_digest"])
        self.assertEqual(digest(items[admission.inputs.PRIVATE_CORE]), row["projection_digest"])

    def test_provider_keeps_current29_diagnostic38_and_historical_epochs_separate(self):
        provider = self.provider_fixture(); plan, views, report = provider.course_reader()
        self.assertEqual(len(plan["entries"]), 29)
        self.assertTrue(all(v["task"]["library_revision"] == admission.RUNTIME for v in views.values()))
        packet, q = provider.diagnostic_reader()
        self.assertEqual(q["cohort_digest"], digest(packet)); self.assertEqual(q["reference_replay_count"], 38)
        self.assertEqual(packet["library_revision"], admission.RUNTIME)
        self.assertFalse(q["actual_model_performance_measured"]); self.assertIsNone(q["learning_gain"])
        historical = provider.historical_supplements()
        self.assertEqual(historical["historical_source_commit"], admission.HISTORICAL)
        self.assertEqual(historical["final_payloads"]["assessment-v2"]["source_commit"], admission.HISTORICAL)
        self.assertEqual(set(historical["final_payloads"]), {"workbook", "assessment-v2", "assessment-v3", "assessment-train",
                                                           "assessment-train-family-holdout", "assessment-training-profiles"})
        self.assertFalse(provider.readiness()["stable"])
        for version, length in (("v5", 3), ("v6", 4), ("v7", 4)):
            value = provider.companion(version)
            self.assertIsInstance(value, tuple); self.assertEqual(len(value), length)
            self.assertEqual(value[0]["source_commit"], admission.HISTORICAL)
        self.assertIn("manifest.json", provider.lean_downloads())

    def test_registry_has_same_roster_splits_scores_but_current_formal_pins(self):
        provider = self.provider_fixture(); registry = provider.registry()
        before = self.supplements["runtime-v4"]
        self.assertEqual([(t["task_id"], t["core_ids"], t["split"]) for t in before["tasks"]],
                         [(t["task_id"], t["core_ids"], t["split"]) for t in registry["tasks"]])
        self.assertEqual(sum(t["track"] == "lean" for t in registry["tasks"]), 21)
        self.assertTrue(all(t["input"]["task"]["library_revision"] == admission.RUNTIME for t in registry["tasks"] if t["track"] == "lean"))
        self.assertEqual(registry["registry_hash"], digest({"tasks": registry["tasks"], "sources": registry["source_identities"], "runtime_sources": registry["runtime_sources"]}))
        self.assertFalse(registry["source_identities"]["producer_execution_at_runtime32_claimed"])
        self.assertFalse(registry["producer_context"]["latest_authoring_checkout_clean_claimed"])
        self.assertIn("not_authoring_checkout", registry["source_tree_status_scope"])
        for a, b in zip(before["tasks"], registry["tasks"]):
            if a["track"] != "lean": self.assertEqual(a["task_hash"], b["task_hash"])

    def test_cli_all_old_commands_and_flags_use_explicit_registry(self):
        provider = self.provider_fixture()
        self.assertTrue({"validate", "list", "show", "export", "prepare-run", "score", "review-template",
                         "review-pack", "smoke", "doctor", "bundle", "downloads"} <= set(cli.COMMANDS))
        with patch.object(admission, "load_current_admission", return_value=provider), redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["--version", admission.VERSION, "validate"]), 0)
        with patch.object(admission, "load_current_admission", side_effect=AssertionError("invalid flag must refuse first")), \
             redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["--version", admission.VERSION, "validate", "--track", "lean"]), 1)

    def test_cli_refuses_missing_qualification_before_any_output_write(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "not-created"
            with patch.object(admission, "load_current_admission", side_effect=FileNotFoundError("synthetic missing final review")), \
                 redirect_stderr(io.StringIO()):
                self.assertEqual(cli.main(["--version", admission.VERSION, "downloads", "--output", str(target)]), 1)
            self.assertFalse(target.exists())

    def test_frozen_stage1_and_input_producer_drift_cannot_be_resigned_as_new_subject(self):
        physical = {}; recorded = {}
        for relative in (admission.inputs.association.MANIFEST, admission.inputs.INPUT_FILE, admission.preparation.REQUIREMENTS_FILE):
            packet = admission._json(admission.R, relative)
            for path, value in packet["pipeline_sha256_lf"].items():
                (physical if path.startswith(admission.B) else recorded)[path] = value
        runtime = admission._git_blobs(admission.R, recorded)
        admission.validate_producer_bindings(admission.R, physical, recorded, runtime)
        observed = admission._bytes
        for relative in (admission.B + "src/qcb_current_release.py", admission.B + "src/qcb_runtime_inputs.py",
                         admission.B + "src/qcb_runtime_association.py"):
            def changed(root, path):
                value = observed(root, path)
                return value + b"\n# changed producer\n" if path == relative else value
            with self.subTest(path=relative), patch.object(admission, "_bytes", side_effect=changed):
                with self.assertRaisesRegex(ValueError, "imported producer drift"):
                    admission.validate_producer_bindings(admission.R, physical, recorded, runtime)

    def test_cached_provider_never_late_reads_changed_files_under_old_qualification(self):
        provider = self.provider_fixture()
        expected_registry = provider.registry()
        with patch.object(admission, "_bytes", side_effect=AssertionError("late file read forbidden")), \
             patch.object(admission, "_json", side_effect=AssertionError("late JSON read forbidden")), \
             patch.object(admission.preparation, "_course_inputs", side_effect=AssertionError("late projection forbidden")):
            self.assertEqual(provider.registry(), expected_registry)
            provider.catalog(); provider.course_reader(); provider.formal_warmups()
            provider.diagnostic_reader(); provider.historical_supplements(); provider.lean_downloads()
            for name in ("v5", "v6", "v7"): provider.companion(name)
            provider.readiness()


if __name__ == "__main__":
    unittest.main()
