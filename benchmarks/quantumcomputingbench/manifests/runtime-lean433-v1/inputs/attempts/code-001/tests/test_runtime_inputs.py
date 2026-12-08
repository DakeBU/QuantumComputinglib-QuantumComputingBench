"""Hermetic pending-input tests: no private export, compiler gate or Lean."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(B / "src"))
from qcb_core import digest
import qcb_runtime_inputs as inputs


def task():
    return {"schema_version": "qcb.proof_obligation_task.v1", "core_id": "synthetic-core",
            "contract_hash": "synthetic-contract", "family": "synthetic-family", "split": "train",
            "snapshot_id": "synthetic-snapshot", "library_revision": inputs.OLD_RUNTIME,
            "imports": ["Mathlib"], "question": "Synthetic unit observation only.", "assumptions": [],
            "conventions": [], "root_id": "root", "nodes": [{"id": "root", "target": "True", "depends_on": []}],
            "interfaces": [], "alignment_status": "synthetic_not_semantic_evidence"}


class RuntimeInputsTests(unittest.TestCase):
    def test_pair_changes_only_library_revision(self):
        original = task(); pair = inputs.pair_task(original)
        self.assertEqual(pair["original_task_hash"], digest(original))
        self.assertEqual(pair["runtime_task_hash"], digest(pair["runtime_task"]))
        self.assertNotEqual(pair["original_task_hash"], pair["runtime_task_hash"])
        self.assertEqual({k for k in original if original[k] != pair["runtime_task"][k]}, {"library_revision"})
        self.assertEqual(inputs.validate_pair(pair), pair["runtime_task"])
        self.assertEqual(pair["semantic_association"], "PENDING")

    def test_new_runtime_or_old_pin_never_silently_selected(self):
        with self.assertRaisesRegex(ValueError, "unknown runtime"):
            inputs.pair_task(task(), "a" * 40)
        wrong = task(); wrong["library_revision"] = inputs.association.SOURCE_COMMIT
        with self.assertRaisesRegex(ValueError, "original task pin"):
            inputs.pair_task(wrong)

    def test_all_nonpin_semantic_mutations_rejected(self):
        mutations = {"question": "different", "assumptions": ["extra premise"], "conventions": ["new order"],
                     "family": "different", "split": "test_public", "core_id": "new-core",
                     "contract_hash": "changed", "snapshot_id": "new-graph", "imports": ["Lean"]}
        for key, value in mutations.items():
            with self.subTest(key=key):
                pair = inputs.pair_task(task()); pair["runtime_task"][key] = value
                pair["runtime_task_hash"] = digest(pair["runtime_task"])
                with self.assertRaisesRegex(ValueError, "sole library_revision"):
                    inputs.validate_pair(pair)
        pair = inputs.pair_task(task()); pair["runtime_task"]["nodes"][0]["target"] = "False"
        pair["runtime_task_hash"] = digest(pair["runtime_task"])
        with self.assertRaises(ValueError):
            inputs.validate_pair(pair)

    def test_universes_and_and_dependencies_preserved(self):
        original = task(); original.update(schema_version="qcb.proof_obligation_task.v2", universe_parameters=["u"])
        original["nodes"] = [{"id": "leaf", "target": "True", "depends_on": []},
                             {"id": "root", "target": "True", "depends_on": ["leaf"]}]
        pair = inputs.pair_task(original)
        for mutate in (lambda p: p["runtime_task"].update(universe_parameters=["v"]),
                       lambda p: p["runtime_task"]["nodes"][1].update(depends_on=[])):
            bad = deepcopy(pair); mutate(bad); bad["runtime_task_hash"] = digest(bad["runtime_task"])
            with self.assertRaises(ValueError):
                inputs.validate_pair(bad)

    def test_no_fake_semantic_acceptance_or_extra_fields(self):
        for change in ({"semantic_association": "ACCEPTED"}, {"admitted": True}, {"new_decoder_run": True}):
            pair = inputs.pair_task(task()); pair.update(change)
            with self.assertRaisesRegex(ValueError, "sole library_revision"):
                inputs.validate_pair(pair)

    def test_private_projection_has_distinct_identity_and_exact_locator(self):
        review = {"provenance": {"reviewed_at_private_path": "Z:/synthetic-secret/value"}}
        source = inputs.B + "reports/synthetic-review.json"
        original = {"core_id": inputs.PRIVATE_CORE, **{k: [] for k in inputs.CONTRACT_FIELDS},
                    "question": "Unchanged synthetic math", "family": "same", "split": "train",
                    "graph_version": "same", "reviews": [review],
                    "textbook_successor": {"review_record": "reports/synthetic-review.json"}}
        catalog = {"cores": [{"core_id": inputs.PRIVATE_CORE, "item_digest": digest(original),
                               "contract_hash": digest(inputs._contract(original))}]}
        inventory = {source: {"sha256_lf": "synthetic-source-hash", "git_blob": "synthetic-git-blob"}}
        result = inputs.project_items(catalog, {inputs.PRIVATE_CORE: original}, inventory, lambda _: review)
        row = result[inputs.PRIVATE_CORE]
        self.assertEqual(row["original_item_digest"], digest(original))
        self.assertNotEqual(row["original_item_digest"], row["projection_digest"])
        self.assertEqual(inputs._contract(original), inputs._contract(row["item"]))
        self.assertEqual(row["redactions"][0]["item_pointer"], inputs.PRIVATE_POINTER)
        self.assertEqual(row["redactions"][0]["source_pointer"], "/provenance/reviewed_at_private_path")
        self.assertNotIn("synthetic-secret", str(result))
        self.assertNotIn("reviewed_at_private_path", row["item"]["reviews"][0]["provenance"])
        inputs.check_public(result)

    def test_unknown_redaction_or_changed_source_refused(self):
        original = {"core_id": "other-core", **{k: [] for k in inputs.CONTRACT_FIELDS},
                    "reviews": [{"reviewed_at_private_path": "Z:/synthetic-secret/value"}]}
        catalog = {"cores": [{"core_id": "other-core", "item_digest": digest(original),
                               "contract_hash": digest(inputs._contract(original))}]}
        with self.assertRaisesRegex(ValueError, "unknown metadata redaction"):
            inputs.project_items(catalog, {"other-core": original}, {}, lambda _: {})

    def test_relative_metadata_not_redacted(self):
        original = {"core_id": "synthetic", **{k: [] for k in inputs.CONTRACT_FIELDS},
                    "reviews": [{"reviewed_at_private_path": "relative/review.json"}]}
        catalog = {"cores": [{"core_id": "synthetic", "item_digest": digest(original),
                               "contract_hash": digest(inputs._contract(original))}]}
        row = inputs.project_items(catalog, {"synthetic": original}, {}, lambda _: {})["synthetic"]
        self.assertEqual(row["original_item_digest"], row["projection_digest"])
        self.assertEqual(row["redactions"], [])

    def test_private_metadata_never_allowed_in_public_payload(self):
        for value in ({"metadata": "Z:/private/example"}, ["\\\\server\\private"], {"Z:/private/key": "x"}):
            with self.assertRaisesRegex(ValueError, "local absolute metadata"):
                inputs.check_public(value)

    def test_unknown_scope_and_candidate_content_seal_refused(self):
        value = inputs._seal({"schema": "synthetic", "admitted": False}, "input_bundle_digest")
        inputs._unseal(value, "input_bundle_digest")
        value["admitted"] = True
        with self.assertRaisesRegex(ValueError, "content seal"):
            inputs._unseal(value, "input_bundle_digest")

    def test_case_api_is_pending_unknown_scope_refused_without_local_runtime(self):
        pair = inputs.pair_task(task())
        case = {"task": pair["runtime_task"], "task_pair": pair}
        packet = inputs._seal({"source_catalog_hash": inputs.association.SOURCE_CATALOG_HASH,
            "scopes": {"synthetic": {"kind": "authored_reference_cases", "cases": [case]},
                       "fixed-pack": {"kind": "fixed_reference_pack"}}}, "input_bundle_digest")
        # Only new-module file/recomputation observations are synthetic. No old
        # loader/source checker/verifier is mocked or called.
        with patch.object(inputs.association, "_path", return_value=Path("synthetic.json")), \
             patch.object(inputs, "read_json", return_value=packet), \
             patch.object(inputs, "build_inputs", return_value=deepcopy(packet)):
            cases, identity = inputs.load_reference_cases("synthetic")
            self.assertIs(identity["admitted"], False)
            self.assertIs(identity["current_benchmark_pass"], False)
            self.assertEqual(cases[0]["task"]["library_revision"], inputs.association.SOURCE_COMMIT)
            with self.assertRaisesRegex(ValueError, "unknown reference scope"):
                inputs.load_reference_cases("unknown")
            with self.assertRaisesRegex(ValueError, "not an authored-task"):
                inputs.load_reference_cases("fixed-pack")

    def test_source_item_and_original_sealed_task_are_not_caller_relabelled(self):
        original = task(); pair = inputs.pair_task(original)
        self.assertEqual(pair["original_task"], original)
        bad = deepcopy(pair); bad["original_task_hash"] = "changed-old-task-hash"
        with self.assertRaises(ValueError):
            inputs.validate_pair(bad)

    def test_recorded_mode_checks_sources_and_metadata_not_execution(self):
        # Synthetic observations, not an actual gate/provider or source proof.
        sources = {"synthetic-" + str(i): {"sha256_raw": "raw", "sha256_lf": "lf"} for i in range(207)}
        modules = ["Synthetic.Module" + str(i) for i in range(202)]
        context = {"sources": deepcopy(sources), "proof_inputs_sha256": inputs.association.PROOF_DIGEST,
                   "compiled_modules": modules, "toolchain": "leanprover/lean4:v4.33.0",
                   "gate": {"record": {"passed": True, "commit": inputs.association.SOURCE_COMMIT,
                            "proofInputsSha256": inputs.association.PROOF_DIGEST, "compiledModules": modules}}}
        inputs.validate_recorded_observation(context, sources, inputs.association.PROOF_DIGEST,
                                             modules, "leanprover/lean4:v4.33.0")
        drift = deepcopy(sources); drift["synthetic-0"]["sha256_raw"] = "different"
        with self.assertRaisesRegex(ValueError, "source/configuration"):
            inputs.validate_recorded_observation(context, drift, inputs.association.PROOF_DIGEST, modules, context["toolchain"])
        for wrong_digest, wrong_modules, wrong_toolchain in (("old", modules, context["toolchain"]),
                (inputs.association.PROOF_DIGEST, modules[:-1], context["toolchain"]),
                (inputs.association.PROOF_DIGEST, modules, "leanprover/lean4:v4.29.1")):
            with self.assertRaisesRegex(ValueError, "recorded proof context"):
                inputs.validate_recorded_observation(context, sources, wrong_digest, wrong_modules, wrong_toolchain)
        stale = deepcopy(context); stale["gate"]["record"]["passed"] = False
        with self.assertRaisesRegex(ValueError, "recorded gate metadata"):
            inputs.validate_recorded_observation(stale, sources, inputs.association.PROOF_DIGEST, modules, context["toolchain"])

    def test_recorded_source_missing_is_not_caught_as_success(self):
        with patch.object(inputs.association, "_bytes", side_effect=FileNotFoundError("synthetic missing source")):
            with self.assertRaises(FileNotFoundError):
                inputs._verify_recorded_context(inputs.R, {"sources": {"missing-source": {}}})

    def test_source_binding_never_normalizes_raw_artifacts(self):
        raw = b"one\ntwo\n"; path = inputs.B + "synthetic.json"
        prep = {"protected_artifacts": {path: {"hash_policy": "raw", "sha256": inputs.sha(raw)}}}
        with patch.object(inputs.association, "_bytes", return_value=raw.replace(b"\n", b"\r\n")):
            with self.assertRaisesRegex(ValueError, "protected reference input changed"):
                inputs._source_bytes(Path("."), path, prep)


if __name__ == "__main__":
    unittest.main()
