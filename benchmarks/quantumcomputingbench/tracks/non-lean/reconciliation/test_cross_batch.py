"""Check public grouping and fail closed on edited or omitted review inputs."""
from copy import deepcopy
import unittest

import cross_batch as audit


class CrossBatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.run()
        cls.index = cls.report["index"]
        cls.intake = audit.read_json(audit.HERE / "intake.json")
        cls.links = audit.read_json(audit.HERE / "transfers.json")
        cls.reviews = audit.read_json(audit.HERE / "reviews.json")

    def test_disjoint_inventories(self):
        summary = self.report["summary"]
        self.assertEqual(summary["roles"], {"core": 198, "candidate": 48, "diagnostic": 10,
                                            "non-lean_view": 4, "lean_view": 15})
        self.assertEqual(summary["candidate_splits"],
                         {"train": 3, "test_public": 16, "dev": 3, audit.PENDING: 26})
        self.assertEqual(summary["new_admissions"], 0)
        self.assertFalse(summary["pooling_authorized"])
        uids = [r["proposal_id"] for r in self.index.values() if "proposal_id" in r]
        self.assertEqual(len(set(uids)), 77)

    def test_view_identity(self):
        for row in self.index.values():
            if row["role"].endswith("_view"):
                core = self.index[row["core_id"].removeprefix("qcb-core-")]
                for field in ("contract_hash", "split", "family"):
                    self.assertEqual(row[field], core[field])
                self.assertEqual(row["parent_item_digest"], core["item_digest"])
                self.assertEqual(row["role"] == "lean_view", row["item_digest"] == core["item_digest"])

    def test_repeated_short_slots(self):
        for slot in ("C1", "C2", "C3"):
            with self.assertRaisesRegex(ValueError, "qualified"):
                audit.focus(self.report, slot)
            a, b = "99e830bd/" + slot, "bec907c3/" + slot
            self.assertNotEqual(self.index[a]["proposal_id"], self.index[b]["proposal_id"])
            self.assertEqual(audit.focus(self.report, self.index[b]["proposal_id"])["handle"], b)
            self.assertIn("workbook_review", self.index[a])
            self.assertNotIn("workbook_review", self.index[b])

    def test_qualified_workbook_neighbors(self):
        related = audit.focus(self.report, "3703ef46/G1")["item"]["related_handles"]
        self.assertIn("99e830bd/C3", related)
        self.assertNotIn("bec907c3/C3", related)
        for handle in related:
            self.assertIn("workbook_review", audit.focus(self.report, handle)["item"])

    def test_family_partition_preserves_prior_review(self):
        families = self.report["families"]
        self.assertEqual(len(families), 25)
        self.assertCountEqual([s for group in families.values() for s in group],
                              [k for k, row in self.index.items() if row["role"] == "candidate"])
        self.assertEqual(len(self.report["workbook_groups"]), 7)
        self.assertIn("3703ef46/P1", audit.focus(self.report, "99e830bd/B2")["workbook_groups"][0])
        index = deepcopy(self.index)
        index["bec907c3/W2"]["split"] = "dev"
        with self.assertRaisesRegex(ValueError, "mixed"):
            audit.group_candidates(index)

    def test_direction_and_no_transitive_disclosure(self):
        selected = audit.focus(self.report, "sp-111")["direct_comparisons"]
        self.assertEqual([(r["target"], r["material"], r["action"]) for r in selected],
                         [("bec907c3/C3", "prompt", "cross_split_review")])
        self.assertEqual(self.report["summary"]["actions"],
                         {"cross_split_review": 7, "context_only": 4,
                          "review_before_assignment": 35, "within_split_review": 15})
        self.assertEqual(self.report["summary"]["source_material"], {"prompt": 9, "solution": 52})
        self.assertEqual({c["target"] for c in self.report["comparisons"]
                          if c["action"] == "cross_split_review"},
                         {"164462f7/R2", "bec907c3/M1", "bec907c3/M2", "bec907c3/C3"})

    def test_context_does_not_merge_graph_with_inbox(self):
        pair = audit.focus(self.report, "graph/lift2")
        self.assertEqual(pair["item"]["role"], "diagnostic")
        self.assertEqual(pair["direct_comparisons"][0]["action"], "context_only")
        self.assertNotIn("1b8f4a7e/L1", pair["same_family"])

    def test_json_object_order_does_not_affect_report(self):
        reversed_groups = dict(reversed(list(self.links.items())))
        audit.check_reviews(self.intake, reversed_groups, self.reviews)
        self.assertEqual(audit.compare(self.index, reversed_groups), self.report["comparisons"])

    def test_missing_and_duplicate_contacts(self):
        edited = deepcopy(self.links)
        edited["graph"].append(edited["graph"][0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            audit.compare(self.index, edited)
        edited["graph"] = []
        with self.assertRaisesRegex(ValueError, "unexamined"):
            audit.compare(self.index, edited)

    def test_edit_and_self_certification_rejected(self):
        edited = deepcopy(self.links)
        edited["tensors"][0]["material"] = "solution"
        with self.assertRaisesRegex(ValueError, "unreviewed"):
            audit.check_reviews(self.intake, edited, self.reviews)
        review = deepcopy(self.reviews)
        group = review["groups"]["tensors"]
        group["reviewer"] = group["author"]
        group["transfer_digest"] = audit.digest(edited["tensors"])
        with self.assertRaisesRegex(ValueError, "review or intake"):
            audit.check_reviews(self.intake, edited, review)

    def test_content_and_intake_consistency(self):
        row = self.index["1b8f4a7e/L1"]
        data = audit.read_json(audit.HERE.parent / "proposals" / (row["proposal_id"] + ".json"))
        data["reference"]["steps"].pop()
        with self.assertRaisesRegex(ValueError, "inconsistent inline"):
            audit.verify_inline(data, set(data["source_nodes"]), data["snapshot_id"])
        intake = deepcopy(self.intake)
        intake["inboxes"]["non-lean"][row["proposal_id"]] = audit.digest(data)
        with self.assertRaisesRegex(ValueError, "review or intake"):
            audit.check_reviews(intake, self.links, self.reviews)

    def test_outside_proposals_are_reported_only(self):
        inboxes = self.intake["inboxes"]
        live = {key: set(rows) for key, rows in inboxes.items()}
        live["lean"].add("unreviewed")
        self.assertEqual(audit.outside_scope(inboxes, live, False), ["lean/unreviewed"])
        with self.assertRaisesRegex(ValueError, "outside"):
            audit.outside_scope(inboxes, live, True)
        live["non-lean"].pop()
        with self.assertRaisesRegex(ValueError, "missing"):
            audit.outside_scope(inboxes, live, False)

    def test_distinct_repair_ownership(self):
        routes = self.report["withdrawals"]
        self.assertEqual(len(routes), 15)
        self.assertTrue(all(r["disposition"] == "withheld_not_current_gold" for r in routes.values()))
        self.assertEqual({key for key, r in routes.items() if r["route"] == "reserved_pr114"},
                         {"qcb-core-plan-" + str(k) for k in (117, 118, 119, 120, 208)})
        old = routes["qcb-core-plan-208"]
        self.assertFalse(old["verified_from_git"])
        other = routes["qcb-core-plan-117"]
        with self.assertRaisesRegex(ValueError, "predecessor"):
            audit.check_predecessor({"core_id": "qcb-core-plan-208",
                                     "supersedes_item_digest": other["item_digest"]}, old)


if __name__ == "__main__":
    unittest.main()
