"""Live library references are not new benchmark questions or model scores."""
import hashlib
import json
from pathlib import Path
import unittest

from website.scripts import proof_inputs, qcb_epoch_pair as pair

ROOT = Path(__file__).resolve().parents[2]
NAME = "QuantumBlockEncoding.LatticeRotationTree"
REFS = [NAME + "." + s for s in ("firstColumn_error_sq_le", "rotationTree_tableAngles",
                                 "normalized_target_error_sq_le")]


def read(path):
    return json.loads((ROOT / path).read_bytes())


def check_refs(family, route, edge, declarations):
    if not (family["lean_refs"] == REFS == route["lean_refs"]
            and all(sum(d["fullName"] == name and d["kind"] == "theorem" and
                        d["source"] == "QuantumBlockEncoding/LatticeRotationTree.lean" for d in declarations) == 1
                    for name in REFS)):
        raise ValueError("lattice precision theorem references are missing, ambiguous or replaced")
    if not (family["technical_card"]["lean_status"] == "obligation"
            and family["technical_card"]["lean_decl"] == [] and edge["status"] == "proposal"
            and edge["lean_refs"] == [] and edge["tails"] == ["family:conditional-mass-preparation",
            "family:matrix-contract", "family:charged-access"]):
        raise ValueError("uncharged supplier or missing AND condition cannot be admitted by precision alone")


class LiveEditionTests(unittest.TestCase):
    def test_lattice_reader_evidence_not_inherited_as_qa(self):
        atlas = read("website/research/atlas.json")
        family = next(x for x in atlas["families"] if x["id"] == "family:conditional-mass-preparation")
        route = next(x for x in read("website/research/state-preparation-wiki.json")["routes"]
                     if x["id"] == "spw-conditional-mass")
        edge = next(x for x in atlas["hyperedges"] if x["id"] == "transport:conditional-mass-state")
        decls = read("web/library/declarations.json")["declarations"]
        check_refs(family, route, edge, decls)
        # Same unmodified Lean replay, two real runs. The original used a
        # dirty provider; its three exact candidate inputs landed in #132.
        # Do not transplant its observations onto the corrected docstring.
        evidence = Path("reports/external-intake/anthropic-lattices")
        landed = "3bd14197bb0734d200de0c45b3635ce3017f97be"
        corrected = "64dbd11cdaefb0ceab11ae3821844cdc543e6fcf"
        inputs = {"QuantumBlockEncoding/LatticeRotationTree.lean", "ABEISTests/LatticeRotationTree.lean",
                  "experiments/anthropic-lattices/rotation-tree/statement-seal.json"}
        for epoch, folder in ((landed, "qualified-layout-attempt02"), (corrected, "reviewed-reader-64db")):
            report = read(evidence / folder / "result.json")
            with self.subTest(epoch=epoch):
                self.assertEqual((report["status"], report["admission"]), ("FOCUSED_PASS", "FOCUSED_ONLY"))
                self.assertEqual(set(report["source_sha256"]), inputs)
                if epoch == corrected:
                    self.assertEqual(report["provider_commit"], corrected)
                    self.assertIs(report["provider_inputs_differ_from_git"], False)
            for path, expected in report["source_sha256"].items():
                with self.subTest(epoch=epoch, path=path):
                    blob = pair.lanes.git(ROOT, "cat-file", "blob", epoch + ":" + path)
                    self.assertEqual(hashlib.sha256(blob).hexdigest(), expected)
                    if epoch == corrected:
                        self.assertEqual(pair.lanes.git(ROOT, "cat-file", "blob", "HEAD:" + path), blob)
                        self.assertEqual((ROOT / path).read_bytes(), blob)
        with self.assertRaisesRegex(ValueError, "references"):
            check_refs(family, {**route, "lean_refs": REFS[:-1]}, edge, decls)
        with self.assertRaisesRegex(ValueError, "AND condition"):
            check_refs(family, route, {**edge, "tails": edge["tails"][:-1]}, decls)
        self.assertIn(NAME, proof_inputs.lean_module_targets(ROOT))

        # This is a real call against the candidate. Do not change the old
        # mutation suite's expected error to accept any thrown exception.
        from website.scripts import quantumcomputingbench  # installs authored benchmark import path
        import qcb_runtime_association as association
        self.assertNotEqual(proof_inputs.proof_input_digest(ROOT), association.PROOF_DIGEST)
        with self.assertRaisesRegex(association.PreparationError, "unknown pinned path"):
            association.proof_context(ROOT)
        snapshot = read(association.B + "manifests/release-v3/snapshot.json")
        with self.assertRaisesRegex(association.PreparationError,
                                    "frozen source delta differs|differs from the exact pinned integration"):
            association.source_pairs(ROOT, snapshot)
        self.assertFalse(any(NAME in node["id"] for node in snapshot["nodes"]))

    def test_fixture_assignment_fails_closed(self):
        ids = sorted(pair.FIXTURE_ONLY)
        self.assertEqual(len(ids), 4)
        self.assertEqual(pair.partition(ids + ["new.test"]), {"new.test"})
        for wrong in (ids[:-1], ids + ids[:1]):
            with self.assertRaisesRegex(ValueError, "missing|duplicate"):
                pair.partition(wrong)
        log = "\n".join("test_case (" + identity + ") ... ok" for identity in ids) + "\nRan 4 tests in 0s\n"
        self.assertEqual(pair.frozen_success_ids(log), set(ids))
        self.assertEqual(pair.frozen_success_ids(log.replace(") ... ok", ")\nA documented test. ... ok", 1)), set(ids))
        with self.assertRaisesRegex(ValueError, "pinned unit-test results"):
            pair.frozen_success_ids(log.replace(" ... ok", " ... skipped", 1))
