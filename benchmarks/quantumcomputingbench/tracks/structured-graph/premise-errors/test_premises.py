"""Synthetic closed-label fixtures only. No pilot packets or responses are read."""
import copy
from io import StringIO
from itertools import combinations, permutations
import json
import unittest
from unittest.mock import patch

import premises
from premises import pilot


LABELS = ("elm", "ash", "oak", "fir")


def fixture(pair, kind, *routes):
    options = {name: "synthetic option " + name for name in LABELS}
    problem = dict(response_type=kind, choices=options, question="Synthetic prompt", assumptions=[])
    return dict(pair=pair, family="group-" + pair, problem=problem,
                reference=dict(valid_choices=[list(route) for route in routes]))


class PremiseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = {pair: dict(nodes=[], cards=[], edges=[], hyperedges=[]) for pair in ("a", "b")}
        cls.items = {
            "premises": fixture("a", "minimal_set", ("elm", "ash"), ("elm", "oak")),
            "steps": fixture("a", "order", LABELS, ("ash", "elm", "oak", "fir")),
            "claims": fixture("b", "set", ("fir", "oak")),
            "other": fixture("b", "set", ("elm", "fir")),
        }
        cls.requests = pilot.requests(cls.groups, cls.items, 73)
        cls.ids = {(r["condition"], r["uid"]): k for k, r in cls.requests.items()}

    def response(self, key, answer=None):
        row = self.requests[key]
        if answer is None:
            answer = self.items[row["uid"]]["reference"]["valid_choices"][-1]
        displayed = {src: shown for shown, src in row["labels"].items()}
        return dict(id=key, choice=[displayed[src] for src in answer], argument="Private fixture text")

    def grade(self, rows):
        return premises.report(self.requests, self.items, map(json.dumps, rows))

    def test_all_subsets_against_whole_alternatives(self):
        for uid in ("claims", "premises"):
            item = self.items[uid]
            for size in range(len(LABELS) + 1):
                for subset in combinations(LABELS, size):
                    choice = list(reversed(subset))
                    d = premises.differences(item, choice)
                    repairs = [(len(set(r) - set(choice)), len(set(choice) - set(r)))
                               for r in item["reference"]["valid_choices"]]
                    best = min(repairs, key=sum)
                    self.assertEqual((d["omitted"], d["unnecessary"]), best)
                    self.assertEqual(d["tied_nearest"], repairs.count(best) > 1)
                    self.assertEqual(pilot.correct(item, choice), best == (0, 0))

    def test_all_partial_and_complete_orders(self):
        item = self.items["steps"]
        ranks = {"elm": 0, "ash": 0, "oak": 1, "fir": 2}
        for size in range(len(LABELS) + 1):
            for order in permutations(LABELS, size):
                conflict = any(ranks[x] > ranks[y] for x, y in zip(order, order[1:]))
                self.assertEqual(premises.differences(item, list(order)),
                                 dict(omitted=len(LABELS) - size, order_conflict=conflict))

    def test_exact_alternatives_and_no_text_or_labels(self):
        rows = [self.response(k) for k in self.requests]
        result = self.grade(rows)
        self.assertTrue(result["complete"])
        self.assertEqual(result["mathematical_review"], "ungraded")
        self.assertEqual(result["new_admissions"], 0)
        self.assertTrue(all(r["correct"] for r in result["by_id"].values()))
        self.assertEqual(result, self.grade(reversed(rows)))
        for text in (*LABELS, "Private fixture text", "Synthetic prompt", '"choice"', '"argument"'):
            self.assertNotIn(text, json.dumps(result))

    def test_counts_use_source_labels_and_keep_incomplete_families(self):
        changes = {("question", "premises"): [], ("question", "steps"): ["fir", "elm"],
                   ("question", "claims"): ["elm", "oak"],
                   ("structured", "premises"): ["oak", "ash", "elm"],
                   ("structured", "steps"): list(reversed(LABELS))}
        rows = [self.response(key, changes.get(cell)) for cell, key in self.ids.items()
                if cell != ("question", "other")]
        result = self.grade(rows)
        self.assertFalse(result["complete"])
        self.assertIsNone(result["by_id"][self.ids["question", "other"]]["difference"])
        arms = result["by_condition"]
        self.assertEqual(arms["question"]["families"],
                         dict(assigned=2, incomplete=1, neither_correct=1, one_correct=0, both_correct=0))
        q = arms["question"]["by_response_type"]
        self.assertEqual((q["set"]["both"], q["set"]["missing"], q["set"]["families"]), (1, 1, 1))
        self.assertEqual((q["order"]["both"], q["order"]["omitted_labels"]), (1, 2))
        self.assertEqual((q["minimal_set"]["omitted_only"], q["minimal_set"]["omitted_labels"]), (1, 2))
        s = arms["structured"]["by_response_type"]
        self.assertEqual(s["order"]["order_conflict_only"], 1)
        self.assertEqual((s["minimal_set"]["unnecessary_only"], s["minimal_set"]["tied_nearest"]), (1, 1))
        self.assertEqual(result["paired_family_counts"], {
            "flat_vs_question": dict(win=1, loss=0, tie=0, incomplete=1),
            "structured_vs_flat": dict(win=0, loss=1, tie=1, incomplete=0)})

    def test_absence_is_never_an_empty_submission(self):
        result = self.grade([])
        for arm in result["by_condition"].values():
            self.assertEqual((arm["assigned"], arm["missing"]), (4, 4))
            self.assertEqual(arm["families"]["incomplete"], 2)
            for group in arm["by_response_type"].values():
                self.assertEqual(group["omitted_labels"], 0)
                self.assertEqual(group["missing"], group["assigned"])
        for counts in result["paired_family_counts"].values():
            self.assertEqual(counts, dict(win=0, loss=0, tie=0, incomplete=2))

    def test_cli_replays_the_seed_and_counts_one_correct_member(self):
        lines = [self.response(self.ids["question", "steps"]),
                 self.response(self.ids["question", "premises"], ["elm"])]
        data = StringIO("\n".join(map(json.dumps, lines)))
        with (patch.object(pilot, "load", return_value=(self.groups, self.items)),
              patch.object(premises.Path, "open", return_value=data),
              patch("sys.argv", ["premises.py", "--seed", "73", "fixture.jsonl"]),
              patch("sys.stdout", new_callable=StringIO) as output):
            premises.main()
        result = json.loads(output.getvalue())
        self.assertEqual(result["seed"], 73)
        self.assertEqual(result["request_set_sha256"], pilot.digest(sorted(self.requests)))
        q = result["by_condition"]["question"]
        self.assertEqual((q["correct"], q["families"]["one_correct"], q["families"]["incomplete"]), (1, 1, 1))
        with self.assertRaisesRegex(ValueError, "unknown"):
            different = pilot.requests(self.groups, self.items, 74)
            premises.report(different, self.items, map(json.dumps, lines))

    def test_reject_malformed_responses(self):
        row = self.response(next(iter(self.requests)))
        for wrong in (dict(row, id="unassigned"), dict(row, argument=" "), dict(row, solution=True),
                      dict(row, choice=["1", "1"]), dict(row, choice=[1]), dict(row, choice=["0"]),
                      dict(row, choice="1"), dict(row, argument="a\ud800"), None):
            with self.assertRaises(ValueError):
                self.grade([wrong])
        with self.assertRaises(ValueError):
            self.grade([row, row])
        for malformed in ('{"id":1,"id":2}', '{', 'NaN', '""'):
            with self.assertRaises(ValueError):
                premises.report(self.requests, self.items, [malformed])

    def test_reject_uncovered_contracts(self):
        changed = copy.deepcopy(self.items)
        changed["other"]["family"] = changed["premises"]["family"]
        with self.assertRaisesRegex(ValueError, "pair per family"):
            premises.report(self.requests, changed, [])
        with self.assertRaisesRegex(ValueError, "equally sized"):
            premises.differences(fixture("x", "minimal_set", ("elm",), ("ash", "oak")), [])


if __name__ == "__main__":
    unittest.main()
