"""Synthetic responses only. These tests supply no model measurements."""
from collections import Counter
from itertools import product
from pathlib import Path
import tempfile
import unittest

import omissions as control
from omissions import pilot, study

CONFIG = dict(seed=42, model="fixture", decoding="synthetic", max_output_tokens=100,
              timeout_seconds=10, attempts=1)


class PanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups, cls.items = pilot.load()
        cls.pid, cls.rows, cls.views, cls.files = control.assignment(CONFIG, cls.groups, cls.items)
        cls.keys = {(cls.views[r["uid"]]["slot"], cls.views[r["uid"]]["omitted"], r["condition"]): k
                    for k, r in cls.rows.items()}

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name)/"journal.jsonl"

    def fixture(self, key, correct=True):
        row = self.rows[key]
        ref = self.views[row["uid"]]["reference"]
        selected = ref["valid_choices"][0] if correct else ref["reject_example"]
        labels = [i for i, old in row["labels"].items() if old in selected]
        return dict(study.unlogged(key), status="ok", input_tokens=42,
                    response=dict(choice=labels, argument="synthetic"))

    def collect(self, records):
        self.path.write_bytes(study.jsonl(records))
        return study.collect(self.rows, self.views, self.path, CONFIG)

    def report(self, records):
        attempts, answers = self.collect(records)
        return control.report(self.pid, self.rows, self.views, attempts, answers, {})

    def test_matched_deletion(self):
        original = pilot.requests(self.groups, self.items, CONFIG["seed"])
        parents = {(r["uid"], r["condition"]): r for r in original.values()}
        self.assertEqual((len(self.rows), len(self.views), len(self.keys)), (105, 35, 105))
        for row in self.rows.values():
            item = self.views[row["uid"]]
            parent = parents[item["proposal"], row["condition"]]
            visible = [v for v in parent["labels"].values() if v != item["omitted"]]
            self.assertEqual(row["labels"], {str(i+1): v for i, v in enumerate(visible)})
            opts = self.items[item["proposal"]]["problem"]["choices"]
            wanted = {i: opts[v] for i, v in row["labels"].items()}
            self.assertEqual(study.encode(row["prompt"]),
                             study.encode(dict(parent["prompt"], choices=wanted)))
        for line in self.files["requests.jsonl"].decode().splitlines():
            row = study.parse(line)
            self.assertEqual(set(row), {"id", "prompt"})
            self.assertEqual(row["prompt"], self.rows[row["id"]]["prompt"])

    def test_every_subset_and_replaced_negative(self):
        counts = Counter()
        projected_correct = set()
        for view in self.views.values():
            parent = self.items[view["proposal"]]["reference"]
            gold = set(parent["valid_choices"][0])
            opts = set(view["problem"]["choices"])
            counts[len(opts), len(opts & gold)] += 1
            if opts & set(parent["reject_example"]) == opts & gold:
                projected_correct.add((view["slot"], view["omitted"]))
            negative = view["reference"]["reject_example"]
            self.assertTrue(set(negative) <= opts)
            self.assertFalse(pilot.correct(view, negative))
            for bits in product((0, 1), repeat=len(opts)):
                pick = [v for v, chosen in zip(opts, bits) if chosen]
                self.assertEqual(pilot.correct(view, pick), set(pick) == opts & gold)
        self.assertEqual(counts, {(4, 2): 7, (3, 1): 14, (3, 2): 14})
        self.assertEqual(projected_correct, {("product1", "G"), ("lift2", "M"),
                                           ("branch2", "J"), ("envelope2", "Y"), ("merge1", "D")})

    def test_missing_and_perfect(self):
        blank = self.report([])
        perfect = self.report(self.fixture(k) for k in self.rows)
        self.assertEqual(blank["telemetry"]["status"]["unlogged"], 105)
        for cond in pilot.CONDITIONS:
            self.assertEqual(blank["by_condition"][cond]["retained"]["incomplete"], 28)
            result = perfect["by_condition"][cond]
            self.assertEqual(result["choice"]["all_five"]["passed"], 7)
            self.assertEqual(result["both_rubric_criteria"]["all_five"]["missing"], 7)
            self.assertEqual(result["retained"], dict(assigned=28, incomplete=0, changed=0, unchanged=28,
                                                     retained_decisions=84, introduced=0, repaired=0))

    def test_constant_cardinality(self):
        rows = [self.fixture(k) for k in self.rows]
        for row in rows:
            row["response"]["choice"] = ["1", "2"]
        for arm in self.report(rows)["by_condition"].values():
            self.assertEqual(arm["choice"]["by_form"]["one_correct"]["failed"], 14)
            self.assertEqual(arm["choice"]["all_five"]["passed"], 0)

    def test_option_changes(self):
        visible, truth = set("ABC"), set("AC")
        for pattern in product((False, True), repeat=7):
            full = {x for x, b in zip("ABCD", pattern) if b}
            reduced = {x for x, b in zip("ABC", pattern[4:]) if b}
            change = control.comparison(full, reduced, visible, truth)
            flips = [x for x in sorted(visible) if (x in full) != (x in reduced)]
            repaired = sum((x in reduced) == (x in truth) for x in flips)
            self.assertEqual(change["flips"], flips)
            self.assertEqual(change["repaired"], repaired)
            self.assertEqual(change["introduced"], len(flips)-repaired)
            self.assertEqual(change["restricted_full_correct"], (full-{"D"}) == truth)

    def test_incomplete_contrasts(self):
        wrong = self.keys["branch2", "H", "flat"]
        missing = self.keys["merge1", None, "structured"]
        r = self.report(self.fixture(k, k != wrong) for k in self.rows if k != missing)
        self.assertEqual(r["paired_stems"]["flat_vs_question"], dict(win=0, loss=1, tie=6, incomplete=0))
        self.assertEqual(r["paired_stems"]["structured_vs_flat"], dict(win=1, loss=0, tie=5, incomplete=1))
        self.assertEqual(r["by_condition"]["structured"]["retained"]["incomplete"], 4)
        self.assertEqual(r["by_condition"]["flat"]["retained"]["introduced"], 1)

    def test_operator_and_reviewer(self):
        key = self.keys["merge1", "G", "structured"]
        attempts, choices = self.collect([self.fixture(key)])
        files = study.review_pack(self.rows, self.views, attempts)
        packet = study.parse(files["packets.jsonl"].decode())
        self.assertEqual(len(packet["question"]["choices"]), 3)
        self.assertNotIn("G", packet["displayed_to_source"].values())
        self.assertNotIn("relations", packet["question"])
        self.assertIn("only if", packet["reference"]["rubric"][1])
        mark = study.parse(files["reviews.jsonl"].decode())
        mark.update(criteria_met=[True, False], notes="fixture", reviewer="synthetic")
        self.path.write_bytes(study.jsonl([mark]))
        reviews = study.read_reviews(self.path, attempts)
        result = control.report(self.pid, self.rows, self.views, attempts, choices, reviews)
        self.assertEqual(result["records"][key]["criteria_met"], [True, False])
        attempts[key]["response"]["argument"] += " changed"
        self.assertRaisesRegex(ValueError, "stale", study.read_reviews, self.path, attempts)

    def test_plan_identity_and_invalid_responses(self):
        pid, reqs, _, _ = control.assignment(dict(CONFIG, model="other"), self.groups, self.items)
        self.assertNotEqual(pid, self.pid)
        self.assertFalse(reqs.keys() & self.rows.keys())
        self.assertRaises(ValueError, self.collect, [study.unlogged(next(iter(reqs)))])
        row = self.fixture(self.keys["product2", "F", "question"])
        self.assertRaises(ValueError, self.collect, [row, row])
        for bad in (["4"], ["1", "1"], [1]):
            row["response"]["choice"] = bad
            self.assertRaises(ValueError, self.collect, [row])


if __name__ == "__main__":
    unittest.main()
