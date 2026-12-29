"""Synthetic controls only. These fixtures supply no model or review evidence."""
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import controls
from controls import study

CONFIG = dict(seed=20261228, model="test fixture", decoding="synthetic only",
              max_output_tokens=80, timeout_seconds=10, attempts=1)


class ControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups, cls.items = controls.pilot.load()
        cls.plan, cls.reqs, cls.files = controls.assignment(CONFIG, cls.groups, cls.items)
        cls.key = {(cls.items[r["uid"]]["slot"], r["arm"]): k for k, r in cls.reqs.items()}

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.journal = self.root / "journal.jsonl"
        self.grades = self.root / "reviews.jsonl"

    def fixture(self, key, correct=True, tokens=100):
        row = self.reqs[key]
        ref = self.items[row["uid"]]["reference"]
        answer = ref["valid_choices"][-1] if correct else ref["reject_example"]
        labels = {v: k for k, v in row["labels"].items()}
        return dict(study.unlogged(key), status="ok", input_tokens=tokens,
                    response=dict(choice=[labels[x] for x in answer], argument="Fixture only."))

    def collect(self, attempts):
        self.journal.write_bytes(study.jsonl(attempts))
        return study.collect(self.reqs, self.items, self.journal, CONFIG)

    def report(self, attempts, reviews=()):
        data, choices = self.collect(attempts)
        self.grades.write_bytes(study.jsonl(reviews))
        checked = study.read_reviews(self.grades, data)
        return controls.report(self.plan, CONFIG, self.reqs, self.items, data, choices, checked)

    def test_exact_interventions(self):
        original = controls.pilot.requests(self.groups, self.items, CONFIG["seed"])
        baseline = {(r["uid"], r["condition"]): r for r in original.values()}
        requests = list(map(json.loads, self.files["requests.jsonl"].splitlines()))
        operator = list(map(json.loads, self.files["operator.jsonl"].splitlines()))
        self.assertEqual(len(requests), 70)
        self.assertEqual(len(set(self.key.values())), 70)
        self.assertFalse(set(original) & set(self.reqs))
        for i, (req, op) in enumerate(zip(requests, operator, strict=True), 1):
            self.assertEqual(set(req), {"id", "prompt"})
            self.assertEqual(req["id"], op["id"])
            self.assertEqual(op["position"], i)
            prompt = req["prompt"]
            self.assertEqual(op["prompt_utf8_bytes"], len(study.encode(prompt).encode()))
            uid, kind, order = op["proposal"], op["condition"], op["card_order"]
            old = baseline[uid, "flat" if kind == "neutral" else kind]
            self.assertEqual(op["displayed_to_source"], old["labels"])
            if kind == "question":
                self.assertEqual(order, "none")
            if kind == "neutral":
                target = baseline[uid, "structured"]["prompt"]
                self.assertEqual(controls.size(prompt), controls.size(target))
                pad = prompt.pop("padding")
                self.assertGreater(len(pad), 0)
                self.assertEqual(pad, (" ." * len(pad))[:len(pad)])
            if order == "reversed":
                prompt["cards"].reverse()
            self.assertEqual(study.encode(prompt), study.encode(old["prompt"]))

    def test_stable_assignments_and_rejected_cross_plan_rows(self):
        self.assertEqual(controls.assignment(dict(reversed(CONFIG.items())), self.groups, self.items),
                         (self.plan, self.reqs, self.files))
        for change in (dict(seed=31), dict(model="other"), dict(decoding="other")):
            plan, reqs, _ = controls.assignment(dict(CONFIG, **change), self.groups, self.items)
            self.assertNotEqual(plan, self.plan)
            self.assertFalse(reqs.keys() & self.reqs.keys())
            with self.assertRaisesRegex(ValueError, "unknown"):
                self.collect([study.unlogged(next(iter(reqs)))])
        for change in (dict(seed=False), dict(attempts=2), dict(extra=True)):
            with self.assertRaises(ValueError):
                controls.assignment(dict(CONFIG, **change), self.groups, self.items)

    def test_bounds_against_every_partial_four_response_pattern(self):
        for pattern in product((True, False, None), repeat=4):
            result = controls.paired_counts({"p": pattern[:2]}, {"p": pattern[2:]})
            allowed = [(0, 1) if v is None else (v,) for v in pattern]
            deltas = [int(all(x[2:])) - int(all(x[:2])) for x in product(*allowed)]
            self.assertEqual(result["net_win_bounds"], [min(deltas), max(deltas)])
            self.assertEqual(result["incomplete"], int(None in pattern))
            if None not in pattern:
                self.assertEqual(result["win"] - result["loss"], deltas[0])

    def test_orders_do_not_collapse_and_four_responses_required(self):
        wrong = {self.key["product1", "structured_original"], self.key["branch2", "neutral_original"]}
        missing = self.key["merge1", "structured_original"]
        rep = self.report(self.fixture(k, k not in wrong) for k in self.reqs if k != missing)
        comparisons = rep["choice"]["paired_family_counts"]
        self.assertFalse(rep["choice"]["complete"])
        self.assertEqual(comparisons["structured_original_vs_neutral_original"],
                         dict(win=1, loss=1, tie=2, incomplete=1, net_win_bounds=[-1, 0]))
        self.assertEqual(comparisons["structured_reversed_vs_structured_original"],
                         dict(win=1, loss=0, tie=3, incomplete=1, net_win_bounds=[1, 2]))
        self.assertEqual(comparisons["structured_reversed_vs_neutral_reversed"]["tie"], 5)
        self.assertEqual(rep["reviewed"], 0)
        for metric in rep["human_rubric"].values():
            for comp in metric["paired_family_counts"].values():
                self.assertEqual(comp, dict(win=0, loss=0, tie=0, incomplete=5, net_win_bounds=[-5, 5]))

    def test_reported_tokens_are_distinct_from_bytes_and_marks(self):
        contrast = "structured_original_vs_neutral_original"
        rows = {k: self.fixture(k) for k in self.reqs}
        self.assertIs(self.report(rows.values())["input_matches"][contrast]["all_equal"], True)
        k = self.key["product1", "neutral_original"]
        rows[k]["input_tokens"] = None
        self.assertIsNone(self.report(rows.values())["input_matches"][contrast]["all_equal"])
        k = self.key["lift1", "structured_original"]
        rows[k] = dict(study.unlogged(k), status="timeout", input_tokens=140, elapsed_ms=10001)
        rep = self.report(rows.values())
        match = rep["input_matches"][contrast]
        self.assertIs(match["all_equal"], False)
        self.assertEqual([match[f] for f in ("equal", "different", "unknown")], [8, 1, 1])
        self.assertEqual(match["delta_by_proposal"][self.reqs[k]["uid"]], 40)
        self.assertEqual(rep["choice"]["paired_family_counts"][contrast]["incomplete"], 1)
        self.assertEqual(rep["telemetry"]["structured_original"]["input_tokens"]["known_sum"], 1040)
        empty = self.report([])
        self.assertEqual(empty["input_matches"][contrast]["unknown"], 10)
        self.assertIsNone(empty["telemetry"]["question"]["input_tokens"]["known_sum"])
        self.assertEqual(empty["choice"]["by_condition"]["question"]["missing"], 10)

    def test_masked_review_and_separate_scoring(self):
        keys = [self.key["product1", arm] for arm in controls.ARMS]
        rows = [self.fixture(k) for k in keys]
        attempts, _ = self.collect(rows)
        pack = study.review_pack(self.reqs, self.items, attempts)
        packets = list(map(json.loads, pack["packets.jsonl"].splitlines()))
        self.assertEqual(len(packets), 7)
        common = []
        for packet in packets:
            packet.pop("review_id")
            packet.pop("response_sha256")
            common.append(packet)
            self.assertNotIn("padding", packet["question"])
            self.assertNotIn("card_order", packet)
            self.assertNotIn("condition", packet)
        self.assertTrue(all(p == common[0] for p in common))
        form = json.loads(pack["reviews.jsonl"].splitlines()[0])
        form.update(reviewer="synthetic", notes="Test only.", criteria_met=[False, True])
        rep = self.report(rows, [form])
        self.assertEqual(rep["reviewed"], 1)
        reviewed, = [r for r in rep["by_id"].values() if r["criteria_met"]]
        self.assertIs(reviewed["choice_correct"], True)
        self.assertEqual(reviewed["criteria_met"], [False, True])
        for row in rows:
            row["response"]["argument"] += " "
        with self.assertRaisesRegex(ValueError, "stale"):
            self.report(rows, [form])

    def test_bad_response_and_measurements(self):
        row = self.fixture(next(iter(self.reqs)))
        for change in (dict(input_tokens=True), dict(output_tokens=81), dict(elapsed_ms=10001),
                       dict(status="error"), dict(response=dict(choice=["1", "1"], argument="test"))):
            with self.assertRaises(ValueError):
                self.collect([dict(row, **change)])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.collect([row, row])

    def test_cli_replay_and_prompt_tamper(self):
        def run(*args, ok=True):
            result = subprocess.run([sys.executable, "-B", controls.__file__, *args],
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 0 if ok else 2, result.stderr)
            return json.loads(result.stdout) if ok else result.stderr

        config, root, pack = (self.root / name for name in ("config.json", "run", "pack"))
        config.write_text(json.dumps(CONFIG), encoding="utf-8")
        self.assertEqual(run("prepare", root, "--config", config)["plan_sha256"], self.plan)
        journal = root / "journal.jsonl"
        self.assertEqual(len(list(study.rows(journal))), 70)
        journal.write_bytes(study.jsonl([self.fixture(self.key["product1", "neutral_reversed"])]))
        self.assertEqual(run("review-pack", root, journal, pack)["reviewable"], 1)
        form, = study.rows(pack / "reviews.jsonl")
        form.update(reviewer="test", notes="Test fixture.", criteria_met=[True, True])
        self.grades.write_bytes(study.jsonl([form]))
        self.assertEqual(run("report", root, journal, "--reviews", self.grades)["reviewed"], 1)
        requests = root / "requests.jsonl"
        requests.write_bytes(requests.read_bytes().replace(b' . .', b'....', 1))
        self.assertIn("assignment drift", run("report", root, journal, ok=False))


if __name__ == "__main__":
    unittest.main()
