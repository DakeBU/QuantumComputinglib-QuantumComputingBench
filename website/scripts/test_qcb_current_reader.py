"""Explicit-dispatch software tests; synthetic identities are NOT QA evidence."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

# Initialize the unchanged benchmark import root in the normal publisher way.
from website.scripts import quantumcomputingbench as reader
from website.scripts import qcb_current_reader as current
from website.scripts import qcb_lean_downloads as downloads


class DisclosedSyntheticProvider:
    """Test double only. Production CLI obtains its provider from admission."""
    identity = {"version": current.VERSION, "admitted": True,
                "runtime_revision": current.RUNTIME, "qualification_digest": "a" * 64}

    def historical_supplements(self):
        return {"epoch": "HISTORICAL_PINNED_SOURCE_NOT_CURRENT_RUNTIME",
                "historical_source_commit": "b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5",
                "final_payloads": {"workbook": {"test_fixture": True}}}

    def lean_downloads(self):
        return {"train-inputs.json": {"test_fixture": True, "references": False},
                "manifest.json": {"test_fixture": True, "source_commit": "b" * 40}}

    def course_reader(self):
        return ({"test_fixture": True}, {}, {"test_fixture": True})

    def formal_warmups(self):
        return [("test_fixture", "test_fixture")]


class CurrentReaderDispatchTests(unittest.TestCase):
    def setUp(self):
        self.provider = DisclosedSyntheticProvider()

    def test_no_version_does_not_import_or_activate_admission(self):
        self.assertIsNone(current.load_provider(None))

    def test_unknown_version_fails_closed(self):
        with self.assertRaises(ValueError):
            current.load_provider("latest")

    def test_pending_wrong_epoch_and_missing_digest_fail(self):
        for change in ({"admitted": False}, {"version": "old"},
                       {"runtime_revision": "b" * 40}, {"qualification_digest": ""}):
            provider = DisclosedSyntheticProvider()
            provider.identity = {**provider.identity, **change}
            with self.assertRaises(ValueError):
                current.checked_identity(provider)

    def test_identity_is_a_copy(self):
        value = current.checked_identity(self.provider)
        value["admitted"] = False
        self.assertTrue(self.provider.identity["admitted"])

    def test_publication_revision_separate_from_reference(self):
        value = current.publication_context(self.provider, "c" * 40)
        self.assertEqual(value["publication_commit"], "c" * 40)
        self.assertEqual(value["qualification"]["runtime_revision"], current.RUNTIME)
        self.assertEqual(set(value["renderer_sources_sha256_lf"]), set(current.DISPATCH_FILES))
        self.assertTrue(value["recorded_evidence_not_reexecuted_by_renderer"])
        for bad in ("main", "", None):
            with self.assertRaises(ValueError):
                current.publication_context(self.provider, bad)

    def test_historical_epoch_required_and_missing_payload_fails(self):
        with self.assertRaises(ValueError):
            current.historical_payload(self.provider, "missing")
        with patch.object(self.provider, "historical_supplements", return_value={"final_payloads": {}}):
            with self.assertRaises(ValueError):
                current.historical_payload(self.provider, "workbook")

    def test_historical_payload_is_not_restamped_or_mutated(self):
        value = current.historical_payload(self.provider, "workbook")
        self.assertEqual(value, {"test_fixture": True})
        self.assertNotIn("source_commit", value)

    def test_explicit_course_and_warmups_never_call_old_loaders(self):
        with patch.object(reader, "_historical_course_reader", side_effect=AssertionError("old loader")):
            self.assertEqual(reader.course_reader(self.provider), self.provider.course_reader())
        with patch.object(reader, "read_json", side_effect=AssertionError("old reader")):
            self.assertEqual(reader.formal_warmups(self.provider), self.provider.formal_warmups())

    def test_downloads_exact_values_no_new_epoch_stamp(self):
        expected = self.provider.lean_downloads()
        with patch.object(downloads, "payloads", side_effect=AssertionError("old loader")):
            with tempfile.TemporaryDirectory() as directory:
                folder = Path(directory)
                summary = downloads.write_downloads(folder, provider=self.provider)
                self.assertEqual(summary, expected["manifest.json"])
                downloads.check_downloads(folder, summary, provider=self.provider)
                for name, value in expected.items():
                    self.assertEqual((folder / name).read_bytes(), downloads.encoded(value))
                (folder / "unregistered.json").write_text("{}", encoding="utf-8")
                with self.assertRaises(ValueError):
                    downloads.check_downloads(folder, summary, provider=self.provider)

    def test_stale_download_and_summary_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            summary = downloads.write_downloads(folder, provider=self.provider)
            wrong = deepcopy(summary); wrong["source_commit"] = "c" * 40
            with self.assertRaises(ValueError):
                downloads.check_downloads(folder, wrong, provider=self.provider)
            (folder / "train-inputs.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                downloads.check_downloads(folder, summary, provider=self.provider)

    def test_provider_bound_reader_digest_and_notice(self):
        actual = reader.reader_sources(self.provider)
        self.assertNotEqual(actual, reader.reader_sources())
        provider = DisclosedSyntheticProvider()
        provider.identity = {**provider.identity, "qualification_digest": "b" * 64}
        self.assertNotEqual(actual, reader.reader_sources(provider))
        notice = current.evidence_notice(self.provider)
        self.assertIn("data-qcb-evidence-epochs", notice)
        self.assertIn("not fresh Lean 4.33", notice)

    def test_epoch_notice_removal_replacement_and_duplicate_reject(self):
        notice = current.evidence_notice(self.provider)
        current.check_evidence_notice("<main>" + notice + "</main>", self.provider)
        for page in ("<main></main>", notice.replace("4.33.0", "4.29.1"), notice + notice):
            with self.assertRaises(ValueError):
                current.check_evidence_notice(page, self.provider)

    def test_historical_source_uses_frozen_line_not_shifted_live_line(self):
        live = {"source": "Example.lean", "line": 110}
        recorded = {"source": "Example.lean", "line": 107}
        self.assertEqual(current.source_anchor(live, recorded, historical=True), recorded)
        self.assertEqual(current.source_anchor(live, recorded), live)
        with self.assertRaises(ValueError):
            current.source_anchor(live, None, historical=True)

    def test_missing_wrong_revision_and_wrong_source_line_reject(self):
        revision = current.historical_revision(self.provider)
        href = "https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench/blob/" + revision + "/Example.lean#L107"
        page = '<a href="' + href + '">Source</a>'
        current.check_source_links(page, revision, {"Example.lean": {"L107"}})
        for bad in ("", page.replace("L107", "L110"), page.replace(revision, "c" * 40),
                    page.replace("https://", "http://"), page.replace("DakeBU/", "ATTACKER/"),
                    page.replace("#L107", "?raw=1#L107"), page.replace("github.com/", "u@github.com/")):
            with self.assertRaises(ValueError):
                current.check_source_links(bad, revision, {"Example.lean": {"L107"}})

    def test_original_item_identity_is_not_reassigned_to_the_projection(self):
        from qcb_core import digest
        item = {"core_id": "synthetic-item", "question": "Disclosed unit fixture"}
        identities = {"synthetic-item": {"original_item_digest": "a" * 64,
                     "projection_digest": digest(item), "contract_hash": "b" * 64}}
        with patch.object(DisclosedSyntheticProvider, "item_identities", identities, create=True):
            value = reader.reader_item(item, self.provider)
            self.assertEqual(value["source_item_digest"], "a" * 64)
            self.assertEqual(value["projection_item_digest"], digest(item))
            with self.assertRaises(ValueError):
                reader.reader_item({**item, "question": "Changed"}, self.provider)


class QualifiedCurrentReaderParityTests(unittest.TestCase):
    """Real recorded-provider tests; absence of admission is a FAILURE, not skip."""

    @classmethod
    def setUpClass(cls):
        cls.provider = current.load_provider(current.VERSION)
        cls.catalog, cls.items, cls.graph = cls.provider.catalog()

    def test_exact_core_route_and_course_membership(self):
        self.assertEqual(len(self.catalog["cores"]), 198)
        self.assertEqual(len(self.items), 198)
        self.assertEqual(len(self.catalog["withheld_cores"]), 15)
        self.assertEqual(len(self.graph), 5153)
        plan, views, report = self.provider.course_reader()
        self.assertEqual(len(plan["entries"]), 29)
        self.assertEqual(len(views), 29)
        self.assertEqual(report["distinct_shared_cores"], 29)
        self.assertEqual({e["view_id"] for e in plan["entries"]}, set(views))

    def test_all_actual_math_and_premise_source_tokens_preserved(self):
        from website.scripts.qcb_render_test_support import recover_prose_source
        for core in self.catalog["cores"]:
            item = self.items[core["core_id"]]
            values = [item["question"], item["reference_answer"]]
            values += item["assumptions"] + item["conventions"]
            values += [s["claim"] for s in item["semantic_steps"]]
            values += [r["criterion"] for r in item["rubric"]]
            lineage = core.get("question_successor") or {}
            for key in ("original_assumptions", "current_assumptions", "original_conventions", "current_conventions"):
                values += lineage.get(key, [])
            body = reader.core_body(core, item, self.catalog, self.graph, set(self.graph),
                                    "../../../", provider=self.provider)
            for original in values:
                with self.subTest(core=core["core_id"], source=original[:40]):
                    self.assertEqual(" ".join(recover_prose_source(body, original).split()),
                                     " ".join(original.split()))

    def test_current_renderer_retains_all_supplied_obligations(self):
        plan, views, _ = self.provider.course_reader()
        cores = {c["core_id"]: c for c in self.catalog["cores"]}
        for entry in plan["entries"]:
            body = reader.course_panel(cores[entry["core_id"]], "../../../", provider=self.provider)
            for node in views[entry["view_id"]]["task"]["nodes"]:
                self.assertIn(reader.esc(node["target"]), body)
            self.assertIn('id="course"', body)

    def test_diagnostics_warmups_and_notation_guards_still_apply(self):
        packet, qualification = reader.diagnostic_reader(self.provider)
        self.assertEqual(len(packet["probes"]), 16)
        self.assertEqual(qualification["formal_coverage"], "decision_polarity_only")
        self.assertFalse(qualification["actual_model_performance_measured"])
        self.assertEqual(len(reader.formal_warmups(self.provider)), 3)
        reader.math_notation_contract(self.catalog["catalog_hash"])
        from website.scripts import qcb_linear_circuit_reader as linear
        from website.scripts import qcb_circuit_basics_reader as circuit
        self.assertIsNotNone(linear.publication("c" * 40, provider=self.provider))
        self.assertIsNotNone(circuit.publication("c" * 40, provider=self.provider))

    def test_registry_scope_and_historical_evidence_not_relabelled(self):
        registry = self.provider.registry()
        self.assertEqual(len(registry["tasks"]), 235)
        self.assertEqual(sum(t["track"] == "lean" for t in registry["tasks"]), 21)
        for name in ("assessment-v2", "assessment-v3", "assessment-train",
                     "assessment-train-family-holdout", "assessment-training-profiles", "workbook"):
            value = current.historical_payload(self.provider, name)
            self.assertTrue(value)
            if "source_commit" in value:
                self.assertNotEqual(value["source_commit"], current.RUNTIME)
        self.assertFalse(self.provider.readiness(None)["stable"])


if __name__ == "__main__":
    unittest.main()
