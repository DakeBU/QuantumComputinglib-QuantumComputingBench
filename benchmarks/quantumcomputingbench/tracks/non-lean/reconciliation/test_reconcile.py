"""Adversarial checks on the bounded audit without writing any source data."""
from copy import deepcopy
import unittest

import reconcile as audit


class ReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.history = audit.load_history()
        cls.catalog = cls.history["catalog"]
        cls.rows, _ = audit.workbook(cls.history)
        cls.decisions = audit.read_json(audit.HERE / "decisions.json")
        cls.actions = audit.read_json(audit.HERE / "withheld.json")
        cls.legacy = {r["key"]: r["split"] for r in audit.frozen(
            cls.history, audit.B + "data/public/release-v3/release.json")}

    def check_exposure(self, decisions):
        return audit.exposure(self.rows, decisions, self.catalog, self.legacy)

    def test_full_report(self):
        report = audit.audit(self.catalog)
        stats = report["summary"]
        self.assertEqual(stats["unassigned_candidates"], 20)
        self.assertEqual(stats["candidate_families"], 16)
        self.assertEqual(stats["same_core_views"], 4)
        self.assertEqual(stats["original_verdicts"], {"reject": 8, "uncertain": 7})
        self.assertEqual(stats["multiple_active_split_contacts"], 13)
        self.assertEqual(stats["frozen_workbook_declaration_ids"], 89)
        self.assertEqual(stats["missing_live_ids"], [])
        self.assertEqual(stats["new_admissions"], 0)
        self.assertFalse(stats["pooling_authorized"])
        self.assertEqual(report["workbook"]["C1"]["split"], "dev")
        self.assertTrue(report["workbook"]["P1"]["comparisons"]["qcb-core-plan-208"]["withheld"])
        self.assertEqual(report["workbook"]["B3"]["legacy_splits"], {"breadth-hermite-angle-budget": "dev"})

    def test_rehashed_foreign_catalog(self):
        changed = deepcopy(self.catalog)
        changed["cores"][0]["split"] = "unauthorized"
        del changed["catalog_hash"]
        changed["catalog_hash"] = audit.digest(changed)
        with self.assertRaisesRegex(ValueError, "supplied registry"):
            audit.audit(changed)

    def test_same_core_alias_cannot_be_retargeted(self):
        edited = deepcopy(self.decisions)
        edited["views"]["A1"] = "la-015"
        with self.assertRaisesRegex(ValueError, "inherit an active core"):
            self.check_exposure(edited)

    def test_family_cannot_be_separated(self):
        edited = deepcopy(self.decisions)
        group = next(g for g in edited["review_together"] if "G1s" in g)
        group.remove("G1s")
        edited["review_together"].append(["G1s"])
        with self.assertRaisesRegex(ValueError, "family split"):
            self.check_exposure(edited)

    def test_missing_or_duplicate_candidate(self):
        for value in ([], ["A2", "A2"]):
            edited = deepcopy(self.decisions)
            edited["review_together"][0][0:1] = value
            with self.assertRaisesRegex(ValueError, "partition"):
                self.check_exposure(edited)

    def test_unsupported_neighbor(self):
        edited = deepcopy(self.decisions)
        edited["candidates"]["E1"]["compare"].append("plan-9999")
        with self.assertRaisesRegex(ValueError, "unknown comparison"):
            self.check_exposure(edited)

    def test_rehashed_candidate_cannot_enter_train(self):
        row = deepcopy(self.rows["B2"])
        packet = audit.frozen(self.history, row["payload_path"])
        row["split"] = packet["split"] = "train"
        row["proposed_contract"] = audit.core_contract(packet)
        row["contract_hash"] = audit.digest(row["proposed_contract"])
        row["item_digest"] = audit.digest(packet)
        with self.assertRaisesRegex(ValueError, "promoted or reassigned"):
            audit.verify_packet(row, packet, self.catalog["snapshot_id"], set(row["source_nodes"]))

    def test_withheld_scope_and_identity(self):
        actions = deepcopy(self.actions)
        del actions["plan-208"]
        with self.assertRaisesRegex(ValueError, "withdrawal coverage"):
            audit.withdrawals(self.history, actions)
        changed = deepcopy(self.history)
        changed["catalog"]["withheld_cores"][0]["split"] = "train"
        with self.assertRaisesRegex(ValueError, "withdrawal binding"):
            audit.withdrawals(changed, self.actions)

    def test_redirections_in_policy_are_detected(self):
        history = deepcopy(self.history)
        history["source_inventory"][audit.B + "shared/current-policy.json"]["sha256_lf"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "historical source changed"):
            audit.withdrawals(history, self.actions)


if __name__ == "__main__":
    unittest.main()
