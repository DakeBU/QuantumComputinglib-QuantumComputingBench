"""Public review checks. Reject stale evidence without rewriting earlier decisions."""
from copy import deepcopy
import unittest

import supplement as sup


class SupplementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.previous = sup.base.run()
        cls.latest = sup.run()
        cls.packet = sup.read_json(sup.HERE / "diagonal_addition.json")
        cls.intake = sup.read_json(sup.HERE / "intake.json")

    def test_increment_only(self):
        report = self.latest
        old = self.previous
        self.assertEqual(report["parent_intake_commit"], old["intake_commit"])
        self.assertEqual(report["withdrawals"], old["withdrawals"])
        self.assertEqual(report["workbook_groups"], old["workbook_groups"])
        self.assertEqual(report["graph_snapshot_digest"], old["graph_snapshot_digest"])
        self.assertEqual(set(report["index"]) - set(old["index"]),
                         {"39fa70e1/D1", "39fa70e1/D2", "39fa70e1/D3"})
        for name, prior in old["index"].items():
            self.assertEqual(report["index"][name], prior)
        self.assertEqual([c for c in report["comparisons"] if c["group"] != "diagonal"],
                         old["comparisons"])
        extra = {"non-lean/"+u for u in self.packet["intake"]["non-lean"]}
        self.assertEqual(set(report["summary"]["outside_review"]),
                         set(old["summary"]["outside_review"]) - extra)

    def test_no_promotion_or_split_changes(self):
        info = self.latest["summary"]
        self.assertEqual(info["roles"]["candidate"], 51)
        self.assertEqual(info["candidate_splits"][sup.PENDING], 29)
        self.assertEqual(info["candidate_families"], 26)
        self.assertEqual(info["new_admissions"], 0)
        self.assertFalse(info["pooling_authorized"])
        self.assertEqual(info["contacts"], 69)
        self.assertEqual(info["actions"]["review_before_assignment"], 43)
        self.assertEqual(info["actions"]["cross_split_review"], 7)

    def test_direction_and_uuid(self):
        one = sup.base.focus(self.latest, "fb9beb48-a849-45a2-a185-f71e41eb559e")
        self.assertEqual(one["handle"], "39fa70e1/D1")
        self.assertCountEqual(one["same_family"], ["39fa70e1/D2", "39fa70e1/D3"])
        direct = one["direct_comparisons"]
        self.assertTrue(all(r["action"] == "review_before_assignment" for r in direct))
        self.assertEqual([r["target"] for r in direct if r["source"] == one["handle"]],
                         ["graph/branch2"])
        self.assertEqual([r["source"] for r in direct if r["source_split"] == "dev"
                          and r["source"] == "bec907c3/H1"], ["bec907c3/H1"])

    def test_no_in_place_mutation(self):
        copy = deepcopy(self.intake)
        merged = sup.append_intake(copy, self.packet)
        self.assertEqual(copy, self.intake)
        self.assertEqual(len(merged["inboxes"]["non-lean"]), 55)
        self.assertEqual(merged["commit"], self.packet["intake"]["commit"])

    def test_edited_transfer_or_review_refused(self):
        for field in ("review", "intake", "comparisons"):
            packet = deepcopy(self.packet)
            if field == "comparisons":
                packet[field][0]["residual"] += " Changed."
            elif field == "review":
                packet[field]["reviewer"] = packet[field]["author"]
            else:
                packet[field]["non-lean"].popitem()
            with self.assertRaisesRegex(ValueError, "unreviewed"):
                sup.append_intake(self.intake, packet)
        changed = deepcopy(self.intake)
        changed["commit"] = "0"*40
        with self.assertRaisesRegex(ValueError, "wrong base"):
            sup.append_intake(changed, self.packet)


if __name__ == "__main__":
    unittest.main()
