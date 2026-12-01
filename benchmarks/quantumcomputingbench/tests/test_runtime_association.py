"""Preparation integrity and refusal tests; no Lean, Git writes or admissions."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

B = Path(__file__).resolve().parents[1]
R = B.parents[1]
sys.path.insert(0, str(B / "src"))
import qcb_runtime_association as runtime
from qcb_core import digest, read_json


def reseal(packet):
    value = deepcopy(packet)
    value.pop("runtime_association_digest", None)
    value["runtime_association_digest"] = digest(value)
    return value


class RuntimeAssociationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # SYNTHETIC observation fixture: no Lean, local gate or build providers.
        # Its hashes/paths are deliberately not usable production evidence.
        # CLI real integration is run and recorded separately by the maintainer.
        pairs = [{"pair_id": "synthetic-pair:" + str(i), "path": "synthetic/" + str(i)} for i in range(58)]
        protected = runtime.B + "data/public/nl-v12/release.json"
        cls.packet = reseal({
            "schema_version": "qcb.runtime_association_preparation.v1", "version": runtime.VERSION,
            "fixture_scope": "SYNTHETIC_UNIT_OBSERVATION_NOT_A_REAL_PREPARATION",
            "status": "PREPARATION_ONLY_PENDING", "admitted": False, "current_benchmark_pass": False,
            "source_catalog_hash": runtime.SOURCE_CATALOG_HASH, "source_pairs": pairs,
            "protected_artifacts": {protected: {"sha256": "synthetic-not-a-hash"}},
            "current_context": {
                "sources": {"synthetic-source-" + str(i): {} for i in range(207)},
                "compiled_modules": ["Synthetic.Module" + str(i) for i in range(202)],
                "local_provider_sha256_raw": {"synthetic-provider-" + str(i): "synthetic-not-a-hash" for i in range(204)},
                "gate": {"record": {"passed": False, "proofInputsSha256": "synthetic-no-execution"}}},
            "operative_bindings": {"use_sites": [{"synthetic": i} for i in range(339)],
                                   "source_groups": [{"synthetic": i} for i in range(31)]},
            "graph_crosswalk": {"qa_nodes": [{"id": "synthetic-node"}], "and_hyperedges_digest": "synthetic",
                                "new_node_admissions": []},
            "native_decoder_relocation": {"historical_packet_digest": "synthetic-identical-text",
                "current_literal_packet_digest": "synthetic-identical-text", "new_decoder_run": False,
                "historical_verdict_promoted_to_current": False, "locators": [{"literal_text": "synthetic"}]},
            "pending_evidence": runtime.pending_evidence(pairs)})

    def assert_refused(self, mutate, message="preparation content/context drift"):
        value = deepcopy(self.packet)
        mutate(value)
        value = reseal(value)
        # Unit-only recomputation observation; never replace production checks.
        with patch.object(runtime, "prepare", return_value=deepcopy(self.packet)):
            with self.assertRaisesRegex(runtime.PreparationError, message):
                runtime.validate_preparation(value, R)

    def test_synthetic_boundary_retains_pending_status_and_expected_scope(self):
        with patch.object(runtime, "prepare", return_value=deepcopy(self.packet)):
            report = runtime.validate_preparation(self.packet, R)
        self.assertEqual(report["status"], "PREPARATION_ONLY_PENDING")
        self.assertIs(report["admitted"], False)
        self.assertIs(report["current_benchmark_pass"], False)
        self.assertEqual(len(self.packet["current_context"]["sources"]), 207)
        self.assertEqual(len(self.packet["current_context"]["compiled_modules"]), 202)
        self.assertEqual(len(self.packet["current_context"]["local_provider_sha256_raw"]), 204)
        self.assertEqual(len(self.packet["source_pairs"]), 58)
        self.assertEqual(len(self.packet["operative_bindings"]["use_sites"]), 339)
        self.assertEqual(len(self.packet["operative_bindings"]["source_groups"]), 31)
        self.assertEqual(len(self.packet["pending_evidence"]["current_reference_runs"]), 12)
        self.assertNotEqual(self.packet["source_catalog_hash"], self.packet["runtime_association_digest"])

    def test_missing_reviews_and_references_can_never_be_admitted(self):
        for p in self.packet["pending_evidence"]["source_pair_reviews"]:
            self.assertEqual(p["status"], "PENDING")
        for r in self.packet["pending_evidence"]["current_reference_runs"]:
            self.assertEqual(r["status"], "NOT_RUN")
            self.assertIsNone(r["receipt"])
        self.assert_refused(lambda p: p.update(admitted=True))
        self.assert_refused(lambda p: p.update(current_benchmark_pass=True))
        self.assert_refused(lambda p: p.update(status="ACCEPTED"))
        self.assert_refused(lambda p: p["pending_evidence"].update(source_pair_reviews=[]))
        self.assert_refused(lambda p: p["pending_evidence"].update(current_reference_runs=[]))

    def test_copied_old_success_flags_and_review_identities_refused(self):
        self.assert_refused(lambda p: p["pending_evidence"]["current_reference_runs"][0].update(
            status="reference_checked", receipt="reports/integration-20261022/lean-reference-checks.json"))
        self.assert_refused(lambda p: p["pending_evidence"]["source_pair_reviews"][0].update(
            status="accept", reviewer="not-a-real-new-review"))

    def test_changed_question_or_core_split_cannot_be_resealed(self):
        target = runtime.B + "data/public/nl-v12/release.json"
        self.assert_refused(lambda p: p["protected_artifacts"][target].update(sha256="0" * 64))
        for field in ("question", "answer", "core_id", "split", "score"):
            self.assert_refused(lambda p, f=field: p.update({f: "changed"}))

    def test_actual_protected_question_bytes_checked_against_git_tree(self):
        target = runtime.B + "data/public/nl-v12/release.json"
        read = runtime._bytes
        def changed(root, path):
            raw = read(root, path)
            if path == target:
                items = json.loads(raw)
                items[0]["question"] += " Changed protected question."
                return json.dumps(items).encode()
            return raw
        with patch.object(runtime, "_bytes", side_effect=changed):
            with self.assertRaisesRegex(runtime.PreparationError, "protected historical artifact changed"):
                runtime.protected_artifacts(R)

    def test_pinned_raw_lf_review_rejects_crlf_mutation(self):
        target = runtime.B + "reports/nonlean-intake-20261104/delivery-first.json"
        read = runtime._bytes
        raw = read(R, target)
        self.assertNotIn(b"\r\n", raw)
        attrs = runtime._git_attributes(R, [target])[target]
        self.assertEqual(attrs, {"text": "unset", "eol": "unset"})
        self.assertEqual(runtime._hash_policy(target, attrs), "raw")
        changed = raw.replace(b"\n", b"\r\n")
        self.assertNotEqual(raw, changed)
        with patch.object(runtime, "_bytes", side_effect=lambda root, path: changed if path == target else read(root, path)):
            with self.assertRaisesRegex(runtime.PreparationError, "protected historical artifact changed.*delivery-first"):
                runtime.protected_artifacts(R)

    def test_pinned_raw_crlf_review_rejects_lf_mutation(self):
        target = runtime.B + "reports/lean-course-v4/diagnostics/analytic-full-decoder-input.json"
        read = runtime._bytes
        raw = read(R, target)
        self.assertIn(b"\r\n", raw)
        self.assertEqual(runtime._hash_policy(target, runtime._git_attributes(R, [target])[target]), "raw")
        changed = raw.replace(b"\r\n", b"\n")
        with patch.object(runtime, "_bytes", side_effect=lambda root, path: changed if path == target else read(root, path)):
            with self.assertRaisesRegex(runtime.PreparationError, "protected historical artifact changed.*analytic-full-decoder"):
                runtime.protected_artifacts(R)

    def test_unpinned_attribute_change_refused(self):
        read = runtime._bytes
        with patch.object(runtime, "_bytes", side_effect=lambda root, path: read(root, path) + b"\n# drift\n"
                          if path == ".gitattributes" else read(root, path)):
            with self.assertRaisesRegex(runtime.PreparationError, "pinned attribute context changed"):
                runtime.protected_artifacts(R)

    def test_actual_source_drift_cannot_create_a_new_same_version_pair(self):
        target = "website/research/sources.json"
        read = runtime._bytes
        def changed(root, path):
            raw = read(root, path)
            return raw + b"\n " if path == target else raw
        frozen = read_json(R / runtime.B / "manifests/release-v3/snapshot.json")
        with patch.object(runtime, "_bytes", side_effect=changed):
            with self.assertRaisesRegex(runtime.PreparationError, "differs from the exact pinned integration"):
                runtime.source_pairs(R, frozen)

    def test_source_pair_extra_unknown_path_or_hash_refused(self):
        self.assert_refused(lambda p: p["source_pairs"][0].update(path="unknown.lean"))
        self.assert_refused(lambda p: p["source_pairs"][0].update(current_sha256_lf="0" * 64))
        self.assert_refused(lambda p: p["source_pairs"].append(deepcopy(p["source_pairs"][0])))
        self.assert_refused(lambda p: p["operative_bindings"]["use_sites"].pop())

    def test_graph_id_and_and_tail_metadata_and_extra_node_admission_refused(self):
        self.assert_refused(lambda p: p["graph_crosswalk"]["qa_nodes"][0].update(id="unknown-node"))
        self.assert_refused(lambda p: p["graph_crosswalk"].update(and_hyperedges_digest="0" * 64))
        self.assert_refused(lambda p: p["graph_crosswalk"].update(new_node_admissions=["new-node"]))

    def test_actual_graph_and_tail_or_missing_node_change_refused(self):
        frozen = read_json(R / runtime.B / "manifests/release-v3/snapshot.json")
        observed = runtime.snapshot(R)
        altered = deepcopy(observed)
        altered["hyperedges"][0]["tails"] = altered["hyperedges"][0]["tails"][1:]
        with patch.object(runtime, "snapshot", return_value=altered):
            with self.assertRaisesRegex(runtime.PreparationError, "AND hyperedge"):
                runtime.graph_crosswalk(R, frozen)
        altered = deepcopy(observed)
        frozen_id = frozen["nodes"][0]["id"]
        next(n for n in altered["nodes"] if n["id"] == frozen_id)["id"] = "unknown-node"
        with patch.object(runtime, "snapshot", return_value=altered):
            with self.assertRaisesRegex(runtime.PreparationError, "graph identity drift"):
                runtime.graph_crosswalk(R, frozen)

    def test_stale_gate_or_provider_hash_refused_even_after_reseal(self):
        self.assert_refused(lambda p: p["current_context"]["gate"]["record"].update(proofInputsSha256=runtime.OLD_PROOF_DIGEST))
        key = next(iter(self.packet["current_context"]["local_provider_sha256_raw"]))
        self.assert_refused(lambda p: p["current_context"]["local_provider_sha256_raw"].update({key: "0" * 64}))

    def test_actual_stale_gate_rejected_without_running_lean(self):
        read = runtime._bytes
        def stale(root, path):
            if path == runtime.GATE:
                # A synthetic rejected observation, not a local gate read.
                return json.dumps({"schemaVersion": 1, "passed": False}).encode()
            return read(root, path)
        with patch.object(runtime, "_bytes", side_effect=stale):
            with self.assertRaisesRegex(runtime.PreparationError, "stale or incomplete full Lean gate"):
                runtime.proof_context(R)

    def test_exact_native_packet_reuse_is_historical_not_new_decoding(self):
        native = self.packet["native_decoder_relocation"]
        self.assertEqual(native["historical_packet_digest"], native["current_literal_packet_digest"])
        self.assertIs(native["new_decoder_run"], False)
        self.assertIs(native["historical_verdict_promoted_to_current"], False)
        self.assert_refused(lambda p: p["native_decoder_relocation"]["locators"][0].update(literal_text="wrong text"))
        self.assert_refused(lambda p: p["native_decoder_relocation"].update(new_decoder_run=True))

    def test_actual_old_native_line_locator_refused(self):
        key = ("QuantumBlockEncoding/RealAmplitudePreparation.lean", 204, 205)
        with patch.dict(runtime.NATIVE_RELOCATIONS, {key: (204, 205)}):
            with self.assertRaisesRegex(runtime.PreparationError, "literal decoder text changed"):
                runtime.native_locators(R)

    def test_unknown_version_and_external_paths_refused(self):
        with self.assertRaisesRegex(runtime.PreparationError, "unknown runtime association version"):
            runtime.prepare(R, "runtime-lean434-v1")
        with self.assertRaisesRegex(runtime.PreparationError, "unknown runtime association version"):
            runtime.validate_preparation(self.packet, R, "release-v3")
        for path in ("../escape", "/absolute", "C:/outside", "folder\\file", "missing.json",
                     "benchmarks//quantumcomputingbench/README.md", "benchmarks/./quantumcomputingbench/README.md"):
            with self.subTest(path=path), self.assertRaises(runtime.PreparationError):
                runtime._path(R, path)
        self.assert_refused(lambda p: p.update(version="unknown"))

    def test_digest_tamper_and_unrecognized_fields_refused(self):
        value = deepcopy(self.packet); value["runtime_association_digest"] = "0" * 64
        with self.assertRaisesRegex(runtime.PreparationError, "preparation digest changed"):
            runtime.validate_preparation(value, R)
        self.assert_refused(lambda p: p.update(CURRENT=True))


if __name__ == "__main__":
    unittest.main()
