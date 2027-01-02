"""Public packet, dependency and exposure controls. Never run learner code."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import packet
import replay


class PacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks, cls.merged = packet.checked()

    def test_projected_observations(self):
        for split, task in self.tasks.items():
            self.assertEqual(task["split"], split)
            self.assertEqual(task["interfaces"], [])
            for mode in packet.MODES:
                view = packet.project(task, mode)
                self.assertEqual(view["mode"], mode)
                self.assertEqual(view["exposure"], "closed_book")
                self.assertEqual(view["task_hash"], packet.digest(task))
                self.assertEqual([node["target"] for node in view["task"]["nodes"]],
                                 [node["target"] for node in task["nodes"]])
                self.assertNotIn("interfaces", view["task"])
                text = json.dumps(view)
                for hidden in ("Reference.lean", "derivation.md", "reference_module",
                               "qcb_step_failure :", "3 / 5", "4 / 5", "reference_answer"):
                    self.assertNotIn(hidden, text)

    def test_proposals_remain_drafts(self):
        self.assertEqual(self.merged["proposals"], 75)
        self.assertEqual(self.merged["new_cores_admitted"], 0)
        self.assertFalse(self.merged["distributed_lock_claimed"])
        self.assertEqual(self.merged["prior_course_digest"],
                         "aa36cbf639ee5baad7708e6dd8bc06124cc2062e9492acf460fa4f7917635b08")
        rows = packet.audit(self.tasks, self.merged)["drafts"]
        self.assertEqual([(r["split"], r["nodes"], r["edges"]) for r in rows],
                         [("train", 4, 3), ("dev", 5, 5)])

    def test_train_references_only(self):
        out = packet.training(self.tasks["train"])
        self.assertEqual(out["reference_module"], replay.pinned("train/Reference.lean"))
        self.assertEqual(out["core_id"], "qcb-core-la-009")
        for hidden in ("la-010", "LA010", "paddedCore", "3/5", "4/5"):
            self.assertNotIn(hidden, json.dumps(out))
        for task in (self.tasks["dev"], dict(self.tasks["dev"], split="train"),
                     dict(self.tasks["train"], nodes=self.tasks["dev"]["nodes"])):
            with self.assertRaises(ValueError):
                packet.training(task)

    def test_swapped_explanation_is_rejected(self):
        original = Path.read_bytes
        path = replay.HERE / "train" / "derivation.md"
        dev = original(replay.HERE / "dev" / "derivation.md")
        with patch.object(Path, "read_bytes", lambda p: dev if p == path else original(p)):
            with self.assertRaisesRegex(ValueError, "unreviewed file train/derivation"):
                packet.training(self.tasks["train"])

    def test_distinct_standalone_roots(self):
        for split, task in self.tasks.items():
            ob, _, preamble, proofs = replay.parts(split)
            source = replay.whole(ob, preamble, proofs)
            self.assertIn("theorem QcbWhole : " + task["nodes"][-1]["target"] + " := by", source)
            self.assertEqual(source.count("\ntheorem "), 1)
            self.assertNotIn("import Reference", source)
            self.assertNotIn("QcbControlPremise", source)
            self.assertEqual(source.count("  have qcb_step_"), len(ob["nodes"]) - 1)
        dim = self.tasks["train"]["nodes"][0]["target"]
        self.assertNotIn("↪", dim)
        self.assertIn("V.transpose * V = 1", dim)

    def test_detect_edited_premise(self):
        task = self.tasks["train"]
        node = task["nodes"][0]
        header = "theorem qcb_step_dimension : " + node["target"] + " := by"
        replay.check_header(node, header)
        with self.assertRaises(ValueError):
            replay.check_header(node, header.replace("r ≤ N", "r < N"))
        with patch.object(Path, "read_bytes", return_value=b"changed"):
            with self.assertRaises(ValueError):
                replay.pinned("dev/Reference.lean")

    def test_duplicate_or_missing_node(self):
        nodes = self.tasks["train"]["nodes"]
        rows = [{"name": "qcb_step_" + n["id"], "axioms": [],
                 "value": ["qcb_step_" + x for x in n["depends_on"]]} for n in nodes]
        replay.inspect_graph(nodes, rows)
        for bad in (rows[:-1], rows + [rows[0]], rows[:-1] + [dict(rows[-1], value=[])],
                    rows[:-1] + [dict(rows[-1], axioms=["Alien"])]):
            with self.assertRaises(ValueError):
                replay.inspect_graph(nodes, bad)

    def test_graph_is_connected(self):
        missing = deepcopy(self.tasks["dev"])
        missing["nodes"][-1]["depends_on"].remove("failure")
        with self.assertRaises(ValueError):
            packet.validate_task(missing)

    def test_axiom_report_bound_to_root(self):
        for text in ("'Other' depends on axioms: [propext]",
                     "'QcbWhole' depends on axioms: [propext, Alien]", ""):
            with self.assertRaises(ValueError):
                replay._axioms(text)

    def test_both_bit_values_contribute(self):
        v = (Fraction(3, 5), 0, Fraction(4, 5), 0)
        self.assertEqual(sum(x*x for x in v), 1)
        self.assertLess(sum(x*x for x in v[:2]), 1)
        self.assertEqual(v[1]*v[1], 0)


if __name__ == "__main__":
    unittest.main()
