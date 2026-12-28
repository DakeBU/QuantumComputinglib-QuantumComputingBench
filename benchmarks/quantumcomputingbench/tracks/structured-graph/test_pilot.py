"""Positive, adverse, alternate-proof and matched-exposure controls."""
import copy
import itertools
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pilot


class PilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups, cls.items = pilot.load()
        cls.reqs = pilot.requests(cls.groups, cls.items, 7)
        cls.by_slot = {item["slot"]: item for item in cls.items.values()}

    def response(self, key, choice=None):
        row = self.reqs[key]
        labels = {source: shown for shown, source in row["labels"].items()}
        if choice is None:
            choice = self.items[row["uid"]]["reference"]["valid_choices"][-1]
        return {"id": key, "choice": [labels[c] for c in choice], "argument": "Fixture only."}

    def grade(self, values):
        return pilot.score(self.reqs, self.items, (json.dumps(x) for x in values))

    def test_all_orderings(self):
        for name, valid in [("lift1", lambda p: p[-1] == "R"),
                            ("branch1", lambda p: p[0] == "D" and p[-1] == "R")]:
            item = self.by_slot[name]
            for choice in itertools.permutations(item["problem"]["choices"]):
                self.assertEqual(pilot.correct(item, list(choice)), valid(choice))

    def test_equivalent_sets_and_missing_premises(self):
        item = self.by_slot["envelope1"]
        for size in range(5):
            for choice in itertools.combinations("WXYZ", size):
                self.assertEqual(pilot.correct(item, list(choice)), set(choice) in (set("XY"), set("XW")))
        self.assertFalse(pilot.correct(item, ["X", "X", "Y"]))
        self.assertFalse(pilot.correct(self.by_slot["product2"], ["G", "H"]))
        self.assertFalse(pilot.correct(self.by_slot["merge1"], ["T", "R", "D"]))

    def test_unchanged_conditions_and_no_reference_fields(self):
        for uid in self.items:
            group = self.groups[self.items[uid]["pair"]]
            rows = {r["condition"]: copy.deepcopy(r["prompt"]) for r in self.reqs.values() if r["uid"] == uid}
            relations = rows["structured"].pop("relations")
            self.assertEqual(rows["structured"], rows["flat"])
            cards = rows["flat"].pop("cards")
            self.assertEqual(rows["flat"], rows["question"])
            self.assertEqual(set(rows["question"]), {"instruction", "assumptions", "question", "choices", "response_type"})
            self.assertTrue(all(set(c) == {"statement", "id"} for c in cards))
            self.assertEqual(len(relations["conceptual"]), len(group["hyperedges"]))
            for h, rel in zip(group["hyperedges"], relations["conceptual"]):
                self.assertEqual(len(rel["all"]), len(h["tails"]))
                self.assertEqual(set(rel), {"type", "all", "outputs"})
            if self.items[uid]["slot"] == "branch1":
                label = next(k for k, v in rows["question"]["choices"].items() if v.startswith("Combine"))
                self.assertIn("Step " + label + " ", rows["question"]["question"])

    def test_incomplete_transport_and_reversed_edge(self):
        snapshot = pilot.read_json(pilot.BENCH / "manifests/release-v3/snapshot.json")
        idx = [{e["id"]: e for e in snapshot[k]} for k in ("nodes", "edges", "hyperedges")]
        original = self.groups["branch"]
        parent = original["related_core"]
        for change in ("reverse", "missing", "split"):
            group = copy.deepcopy(original)
            if change == "reverse":
                edge = group["edges"][0]
                edge["source"], edge["target"] = edge["target"], edge["source"]
            elif change == "missing":
                group["hyperedges"][0]["tails"].pop()
            else:
                group["split"] = "train"
            with self.assertRaises(ValueError):
                pilot.check_slice(group, {parent["core_id"]: parent}, *idx)

    def test_review_does_not_survive_reference_or_contract_drift(self):
        original = pilot.read_json
        def altered(path):
            value = original(path)
            if path.parent.name == "proposals":
                value["reference"]["solution"] += " Unsupported conclusion."
            return value
        with patch.object(pilot, "read_json", side_effect=altered), self.assertRaisesRegex(ValueError, "binding"):
            pilot.load()

    def test_reproducibility_and_separation(self):
        self.assertEqual(len(self.reqs), 30)
        self.assertEqual(pilot.requests(self.groups, self.items, 7), self.reqs)
        self.assertFalse(self.reqs.keys() & pilot.requests(self.groups, self.items, 8).keys())
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "export"
            pilot.export(out, self.reqs, self.items)
            with self.assertRaises(FileExistsError):
                pilot.export(out, self.reqs, self.items)
            read = lambda name: [json.loads(x) for x in (out / name).read_text(encoding="utf-8").splitlines()]
            inputs, refs = read("requests.jsonl"), read("operator.jsonl")
            self.assertEqual([v["id"] for v in inputs], [v["id"] for v in refs])
            self.assertTrue(all(set(v) == {"id", "prompt"} for v in inputs))
            self.assertTrue(all("reference" in v for v in refs))

    def test_positives_negatives_missing_and_incomplete(self):
        good = self.grade([self.response(k) for k in self.reqs])
        self.assertEqual(good["mathematical_review"], "ungraded")
        for summary in good["by_condition"].values():
            self.assertEqual((summary["correct"], summary["both_correct"]), (10, 5))
        bad = self.grade([self.response(k, self.items[r["uid"]]["reference"]["reject_example"])
                          for k, r in self.reqs.items()])
        self.assertEqual(set(bad["outcomes"].values()), {False})
        partial = []
        for k, r in self.reqs.items():
            slot = self.items[r["uid"]]["slot"]
            if r["condition"] == "question" and slot == "product1":
                continue
            wrong = r["condition"] == "flat" and slot == "lift1"
            partial.append(self.response(k, list("RKTM") if wrong else None))
        report = self.grade(partial)
        self.assertEqual(report["by_condition"]["question"]["assigned"], 10)
        self.assertEqual(report["by_condition"]["question"]["missing"], 1)
        self.assertEqual(report["paired_family_counts"]["flat_vs_question"],
                         dict(win=0, loss=1, tie=3, incomplete=1))
        self.assertEqual(report["paired_family_counts"]["structured_vs_flat"]["win"], 1)

    def test_foreign_or_malformed_responses(self):
        row = self.response(next(iter(self.reqs)))
        for wrong in (dict(row, id="foreign"), dict(row, choice=["1", "1"]), dict(row, choice=[1]),
                      dict(row, choice=["unlisted"]), dict(row, argument="  "), dict(row, grade=True)):
            with self.assertRaises(ValueError):
                self.grade([wrong])
        with self.assertRaises(ValueError):
            self.grade([row, row])
        with self.assertRaisesRegex(ValueError, "duplicate field"):
            pilot.score(self.reqs, self.items, ['{"id":"a","id":"b"}'])


if __name__ == "__main__":
    unittest.main()
