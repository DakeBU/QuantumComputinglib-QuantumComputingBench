"""Public evidence routing and disjoint counts for maintainer review."""
from collections import Counter
from copy import deepcopy
import unittest
from unittest.mock import patch

import review_units as review
from reconcile import ROOT


class UnitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = review.build()
        cls.units = cls.plan["units"]
        cls.index = cls.plan["index"]
        cls.names = {k for k, row in cls.index.items() if row["split"] == review.PENDING}
        cls.draft = dict(index=cls.index, comparisons=cls.plan["comparisons"],
                         workbook_groups=[x["members"] for x in cls.units
                                          if "family_comparators" not in x])

    def test_partition(self):
        self.assertEqual(len(self.names), 32)
        self.assertEqual(len(self.units), 11)
        self.assertEqual(len(self.draft["workbook_groups"]), 7)
        self.assertEqual(Counter(k for u in self.units for k in u["members"]), Counter(self.names))
        families = Counter(f for u in self.units for f in {self.index[k]["family"] for k in u["members"]})
        self.assertEqual(len(families), 20)
        self.assertEqual(set(families.values()), {1})
        self.assertEqual(sum(bool("family_comparators" in u) for u in self.units), 4)

    def test_directions(self):
        tasks = [c for c in self.plan["comparisons"] if c["action"] == review.BEFORE]
        pending = self.names
        self.assertEqual(Counter((c["source"] in pending, c["target"] in pending) for c in tasks),
                         {(True, True): 21, (True, False): 13, (False, True): 16})
        home = {k: u["members"][0] for u in self.units for k in u["members"]}
        self.assertEqual(Counter((u["members"][0], a, b) for u in self.units for a, b in u["owned"]),
                         Counter((c["owner"], c["source"], c["target"]) for c in tasks))
        for c in tasks:
            self.assertEqual(c["owner"], home[c["target"] if c["target"] in pending else c["source"]])
        pairs = [(a, b) for u in self.units for a, b in u["outbound"]]
        self.assertEqual(len(pairs), 12)
        for a, b in pairs:
            self.assertNotEqual(home[a], home[b])
        self.assertIn(("3703ef46/E2", "1b8f4a7e/L1"), pairs)
        self.assertIn(("1b8f4a7e/L1", "3703ef46/E2"), pairs)

    def test_scope_and_context(self):
        summary = review.summary(self.plan)
        self.assertFalse(summary["pooling_authorized"])
        self.assertEqual(summary["new_admissions"], 0)
        self.assertEqual(summary["actions"], {review.BEFORE: 50, "context_only": 5,
                                              "cross_split_review": 7, "within_split_review": 15})
        self.assertTrue(all(c["owner"] is None for c in self.plan["comparisons"]
                            if c["action"] != review.BEFORE))
        unit = review.focus(self.plan, "9e7be1b2/F1")["units"][0]
        self.assertEqual(unit["direct_split_contacts"]["9e7be1b2/F1"], [])
        self.assertIn(("9e7be1b2/F1", "3703ef46/P1"), unit["context"])
        self.assertFalse(any("9e7be1b2/F1" in pair for pair in unit["owned"]+unit["outbound"]))

    def test_neighbor_scopes(self):
        direct = {k for u in self.units for k in u["mixed_direct"]}
        workbook = {k for u in self.units for k in u["mixed_workbook"]}
        self.assertEqual(direct, {"99e830bd/B2", "39fa70e1/D1", "201275fe/V1", "201275fe/V2"})
        self.assertEqual(len(workbook), 13)
        self.assertEqual(direct & workbook, {"99e830bd/B2"})
        for k, total, distinct in (("cores", 53, 46), ("proposals", 31, 23)):
            names = [n for u in self.units for n in u.get("family_comparators", {}).get(k, {})]
            self.assertEqual((len(names), len(set(names))), (total, distinct))

    def test_focus(self):
        for name in self.names:
            packet = review.focus(self.plan, name)
            unit, = packet["units"]
            members = set(unit["members"])
            self.assertIn(name, members)
            self.assertEqual(set(unit["questions"]), members)
            self.assertEqual(packet["comparisons"], [r for r in self.plan["comparisons"]
                                                     if {r["source"], r["target"]} & members])
            for r in packet["comparisons"]:
                for field in ("source", "target", "owner"):
                    if r[field] is not None:
                        self.assertIn(r[field], packet["index"])
            for key in ("cores", "proposals"):
                for ref in unit.get("family_comparators", {}).get(key, {}):
                    self.assertIn(ref, packet["index"])
            q = unit["questions"][name]
            self.assertEqual(set(q["prompt"]), {"question", "assumptions", "conventions"})
            payload = review.read_json(ROOT / q["reference"])
            self.assertEqual(payload["core_id"], self.index[name]["core_id"])
        for bad in ("C3", "la-016", "graph/product2", "bec907c3/C3", "201275fe"):
            self.assertRaises(ValueError, review.focus, self.plan, bad)

    def test_reserved(self):
        packet = review.focus(self.plan, "3703ef46/P1")
        self.assertEqual(list(packet["withdrawals"]), ["qcb-core-plan-208"])
        self.assertEqual(packet["withdrawals"]["qcb-core-plan-208"]["route"], "reserved_pr114")
        self.assertNotIn("plan-208", packet["index"])
        self.assertFalse(review.focus(self.plan, "201275fe/V2")["withdrawals"])

    def test_reject_input_changes(self):
        for mutate in (lambda r: r["workbook_groups"][0].pop(),
                       lambda r: r["workbook_groups"].append(["99e830bd/A2"]),
                       lambda r: r["comparisons"].append(r["comparisons"][0]),
                       lambda r: r["index"]["99e830bd/B3"].update(family=r["index"]["99e830bd/A2"]["family"])):
            changed = deepcopy(self.draft)
            mutate(changed)
            self.assertRaises(ValueError, review.route, changed)
        with patch.object(review, "audit", return_value=self.draft):
            self.assertRaisesRegex(ValueError, "public review changed", review.build)
        with patch.object(review, "read_json", return_value={"proposed_contract": {}, "proposal_id": ""}):
            self.assertRaisesRegex(ValueError, "pending question changed",
                                   review.question, "201275fe/V2", self.index)


if __name__ == "__main__":
    unittest.main()
