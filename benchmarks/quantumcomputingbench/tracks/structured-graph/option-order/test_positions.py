"""Synthetic prompts, choices and journal records. No study files or model calls."""
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import positions as pos
from positions import pilot, study


def fixtures():
    groups, items = {}, {}
    for i in range(10):
        pair = f"demo-{i // 2}"
        groups[pair] = dict(nodes=[{"id": "node"}], edges=[], hyperedges=[],
                            cards=[dict(source="node", id="card", statement="synthetic")])
        kind = ("order", "minimal_set", "set")[i % 3]
        valid = {"set": ["ab"], "minimal_set": ["a", "bc"], "order": ["abcd", "bacd"]}[kind]
        problem = dict(response_type=kind, assumptions=[], question=f"demo question {i}",
                       choices={k: "option " + k for k in "abcd"})
        items[f"demo-item-{i}"] = dict(pair=pair, family=pair, split="example", problem=problem,
                                     reference=dict(valid_choices=list(map(list, valid)), rubric=["x", "y"]))
    return groups, items


class TestPositions(unittest.TestCase):
    def setUp(self):
        self.groups, self.items = fixtures()
        fake = patch.object(pilot, "load", return_value=(self.groups, self.items))
        fake.start()
        self.addCleanup(fake.stop)
        self.config = dict(seed=12, model="sample", decoding="fixed", max_output_tokens=20,
                           timeout_seconds=10, attempts=1)
        self.rows = pos.assignment(self.config, self.groups, self.items)
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.journal = Path(folder.name) / "local journal.jsonl"

    def read(self, records):
        self.journal.write_bytes(study.jsonl(records))
        return pos.report(self.config, self.journal)

    def responses(self, vary=False):
        records = []
        for key, row in self.rows.items():
            item = self.items[row["uid"]]
            valid = item["reference"]["valid_choices"]
            labels = {s: k for k, s in row["labels"].items()}
            alternate = vary and labels["a"] == "1" and len(valid) > 1
            choice = [labels[s] for s in valid[int(alternate)]]
            if item["problem"]["response_type"] == "set" and labels["a"] == "1":
                choice.reverse()
            response = dict(choice=choice, argument="private synthetic text")
            records.append(dict(study.unlogged(key), status="ok", response=response))
        return records

    def test_design(self):
        self.assertRaises(ValueError, pos.balanced, ("1234", "2341", "3412", "4123"))
        original = pilot.requests(self.groups, self.items, self.config["seed"])
        exposed = dict(pos.prompts(self.config))
        self.assertEqual(exposed, {key: r["prompt"] for key, r in self.rows.items()})
        self.assertEqual(len(exposed), 120)
        for base in original.values():
            panel = [r for r in self.rows.values() if r["uid"] == base["uid"]
                     and r["condition"] == base["condition"]]
            self.assertIn(base, panel)
            orders = [list(r["labels"].values()) for r in panel]
            self.assertTrue(all(set(col) == set("abcd") for col in zip(*orders)))
            self.assertEqual({p for order in orders for p in zip(order, order[1:])},
                             set(permutations("abcd", 2)))
            for r in panel:
                self.assertEqual(dict(r["prompt"], choices=base["prompt"]["choices"]), base["prompt"])

    def test_prompt_isolation(self):
        expected = {k: study.encode(v["prompt"]) for k, v in self.rows.items()}
        prompts = pos.prompts(self.config)
        key, first = next(prompts)
        self.assertEqual(study.encode(first), expected.pop(key))
        first["assumptions"].append("unexpected")
        first["choices"].clear()
        if "cards" in first:
            first["cards"][0]["statement"] = "changed"
        self.assertEqual({k: study.encode(prompt) for k, prompt in prompts}, expected)

    def test_step_binding(self):
        row = next(iter(self.rows.values()))
        item = self.items[row["uid"]]
        item["problem"]["question"] = "Step a remains bound."
        display = next(k for k, v in row["labels"].items() if v == "a")
        row["prompt"]["question"] = f"Step {display} remains bound."
        for order in permutations("1234"):
            view = pos.reorder(row, order, item)
            self.assertEqual(view["labels"][view["prompt"]["question"].split()[1]], "a")
        row["prompt"]["question"] = "Step 9 remains bound."
        self.assertRaises(ValueError, pos.reorder, row, "1234", item)

    def test_exhaustive(self):
        result = pos.validate(12)
        self.assertEqual((result["assigned"], result["presentations_checked"], result["scoring_checks"]),
                         (120, 720, 46800))
        with patch.object(pilot, "correct", return_value=True):
            self.assertRaises(ValueError, pos.validate, 12)

    def test_assignment_binding(self):
        fingerprint = self.read([])["assignment_sha256"]
        self.assertEqual(fingerprint, self.read(self.responses())["assignment_sha256"])
        self.config["seed"] += 1
        self.assertNotEqual(fingerprint, self.read([])["assignment_sha256"])

    def test_equivalent_answers(self):
        report = self.read(self.responses(vary=True))
        for cond in report["by_condition"].values():
            self.assertEqual(cond["all_correct"], 10)
            self.assertEqual(cond["outcomes"]["invariant_correct"], 3)
            self.assertEqual(cond["outcomes"]["changed_all_correct"], 7)
        data = study.encode(report)
        self.assertFalse(any(k in data for k in self.rows))
        self.assertNotIn("private", data)
        self.assertNotIn("demo", data)

    def test_position_and_order(self):
        labels = [dict(zip("1234", order)) for order in pos.DESIGN]
        def panel(choices, marks):
            return [(mapping, dict(status="ok", response=dict(choice=choice)), mark)
                    for mapping, choice, mark in zip(labels, choices, marks)]
        identical = panel(["1"] * 4, [False] * 4)
        self.assertEqual(pos.panel("set", identical), ("changed_all_wrong", True))
        empty = panel([""] * 4, [False] * 4)
        self.assertEqual(pos.panel("set", empty), ("invariant_wrong", False))
        mixed = panel(["1234"] * 4, [True, False, False, False])
        self.assertEqual(pos.panel("order", mixed), ("changed_mixed", True))

    def test_missing_and_invalid(self):
        blank = self.read([])
        self.assertEqual(blank["telemetry"]["status"]["unlogged"], 120)
        records = self.responses()
        def pick(condition):
            return next(a for a in records if self.rows[a["id"]]["condition"] == condition)
        records.remove(pick("question"))
        pick("structured").update(status="invalid", response=None)
        report = self.read(records)
        for key in ("question", "structured"):
            cond = report["by_condition"][key]
            self.assertEqual(cond["outcomes"]["incomplete"], 1)
            self.assertEqual(cond["all_correct"], 9)
        self.assertEqual(report["by_condition"]["structured"]["panels_with_invalid"], 1)
        for counts in report["paired_family_counts"].values():
            self.assertEqual(counts, dict(win=0, loss=0, tie=4, incomplete=1))

    def test_one_wrong_response(self):
        records = self.responses()
        row = next(a for a in records if self.rows[a["id"]]["condition"] == "flat")
        row["response"]["choice"] = []
        report = self.read(records)
        cond = report["by_condition"]["flat"]
        self.assertEqual(cond["responses"], dict(assigned=40, passed=39, failed=1, missing=0))
        self.assertEqual(cond["families_all_correct"], 4)
        self.assertEqual(cond["outcomes"]["changed_mixed"], 1)
        self.assertEqual(report["paired_family_counts"]["flat_vs_question"]["loss"], 1)
        self.assertEqual(report["paired_family_counts"]["structured_vs_flat"]["win"], 1)

    def test_reject_bad_journals(self):
        row = self.responses()[0]
        for bad in ([row, row], [dict(row, status="invalid")], [dict(row, output_tokens=21)],
                    [dict(row, response=dict(choice=["2", "2"], argument="x"))],
                    [dict(row, response=dict(choice=["9"], argument="x"))]):
            self.assertRaises(ValueError, self.read, bad)
        self.config["decoding"] = "different"
        self.assertRaises(ValueError, self.read, [row])


if __name__ == "__main__":
    unittest.main()
