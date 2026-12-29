"""Synthetic fixtures only. No model responses or mathematical review evidence."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import study

CONFIG = dict(seed=7, model="test-fixture", decoding="synthetic only", attempts=1,
              timeout_seconds=120, max_output_tokens=4096)


class StudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups, cls.items = study.pilot.load()
        cls.plan, cls.reqs, cls.files = study.assignment(CONFIG, cls.groups, cls.items)
        cls.key = {(cls.items[r["uid"]]["slot"], r["condition"]): k for k, r in cls.reqs.items()}

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.journal = self.root / "journal.jsonl"
        self.grades = self.root / "reviews.jsonl"

    def fixture(self, key, correct=True):
        row = self.reqs[key]
        ref = self.items[row["uid"]]["reference"]
        labels = ref["valid_choices"][-1] if correct else ref["reject_example"]
        mapping = {source: shown for shown, source in row["labels"].items()}
        response = dict(choice=[mapping[x] for x in labels], argument="Synthetic test only.")
        return dict(study.unlogged(key), status="ok", response=response, input_tokens=3)

    def collect(self, rows):
        self.journal.write_bytes(study.jsonl(rows))
        return study.collect(self.reqs, self.items, self.journal, CONFIG)

    def review(self, attempts):
        forms = study.review_pack(self.reqs, self.items, attempts)["reviews.jsonl"]
        return [dict(json.loads(line), reviewer="TEST ONLY", criteria_met=[True, True],
                     notes="Synthetic fixture only.") for line in forms.splitlines()]

    def summarize(self, attempts, choices, forms=()):
        self.grades.write_bytes(study.jsonl(forms))
        reviews = study.read_reviews(self.grades, attempts)
        return study.report(self.plan, CONFIG, self.reqs, self.items, attempts, choices, reviews)

    def test_assignment_separation_and_replay(self):
        self.assertEqual(study.assignment(dict(reversed(CONFIG.items())), self.groups, self.items),
                         (self.plan, self.reqs, self.files))
        for changes in (dict(model="other"), dict(seed=8), dict(max_output_tokens=2048),
                        dict(timeout_seconds=60), dict(decoding="other")):
            plan, reqs, _ = study.assignment(dict(CONFIG, **changes), self.groups, self.items)
            self.assertNotEqual(plan, self.plan)
            self.assertFalse(reqs.keys() & self.reqs.keys())
        original = study.pilot.requests(self.groups, self.items, CONFIG["seed"])
        requests = list(map(json.loads, self.files["requests.jsonl"].splitlines()))
        operator = list(map(json.loads, self.files["operator.jsonl"].splitlines()))
        self.assertEqual([r["pilot_id"] for r in operator], list(original))
        self.assertEqual(len(requests), 30)
        for i, (task, record) in enumerate(zip(requests, operator, strict=True), 1):
            self.assertEqual(set(task), {"id", "prompt"})
            self.assertEqual(task["id"], record["id"])
            self.assertEqual(record["position"], i)
            self.assertEqual(task["prompt"], original[record["pilot_id"]]["prompt"])
            self.assertEqual(record["prompt_utf8_bytes"], len(study.encode(task["prompt"]).encode()))

    def test_choice_and_rubric_can_disagree(self):
        wrong = {self.key["product1", "question"], self.key["lift2", "flat"]}
        attempts, choices = self.collect(self.fixture(k, k not in wrong) for k in self.reqs)
        self.assertEqual(choices["paired_family_counts"]["flat_vs_question"],
                         dict(win=1, loss=1, tie=3, incomplete=0))
        self.assertEqual(choices["paired_family_counts"]["structured_vs_flat"],
                         dict(win=1, loss=0, tie=4, incomplete=0))
        forms = self.review(attempts)
        by_id = {r["review_id"]: r for r in forms}
        for slot in ("product2", "branch1"):
            by_id[study.digest(["review", self.key[slot, "question"]])]["criteria_met"][1] = False
        forms.remove(by_id[study.digest(["review", self.key["merge2", "structured"]])])
        report = self.summarize(attempts, choices, forms)
        manual = report["human_rubric"]
        self.assertEqual(report["reviewed"], 29)
        self.assertTrue(report["choice"]["complete"])
        self.assertEqual(manual["criterion_1"]["by_condition"]["question"]["passed"], 10)
        self.assertEqual(manual["criterion_2"]["by_condition"]["question"]["passed"], 8)
        self.assertEqual(manual["both_criteria"]["paired_family_counts"]["flat_vs_question"],
                         dict(win=2, loss=0, tie=3, incomplete=0))
        self.assertEqual(manual["both_criteria"]["paired_family_counts"]["structured_vs_flat"],
                         dict(win=0, loss=0, tie=4, incomplete=1))
        self.assertEqual(report["by_id"][self.key["product1", "question"]]["criteria_met"], [True, True])

    def test_no_argument_grading_and_all_rejected(self):
        for correct in (True, False):
            report = self.summarize(*self.collect(self.fixture(k, correct) for k in self.reqs))
            self.assertEqual(report["reviewed"], 0)
            for cell in report["choice"]["by_condition"].values():
                self.assertEqual(cell["correct"], 10 if correct else 0)
            for cell in report["human_rubric"]["both_criteria"]["paired_family_counts"].values():
                self.assertEqual(cell, dict(win=0, loss=0, tie=0, incomplete=5))

    def test_missing_dispatches_errors_and_unknown_usage(self):
        empty = self.summarize(*self.collect([]))
        self.assertEqual(len(empty["by_id"]), 30)
        self.assertEqual(empty["telemetry"]["flat"]["status"]["unlogged"], 10)
        self.assertIsNone(empty["telemetry"]["flat"]["input_tokens"]["known_sum"])
        attempts = {k: self.fixture(k) for k in self.reqs}
        attempts.pop(self.key["product1", "question"])
        for slot, status in zip(("product2", "lift1", "lift2", "branch1", "branch2"),
                                ("missed", "timeout", "invalid", "error", "unknown")):
            key = self.key[slot, "question"]
            attempts[key] = dict(study.unlogged(key), status=status)
        attempts[self.key["lift1", "question"]].update(elapsed_ms=120005, input_tokens=9)
        attempts[self.key["lift2", "question"]].update(output_tokens=0)
        a, c = self.collect(attempts.values())
        report = self.summarize(a, c, self.review(a))
        stats = report["telemetry"]["question"]
        self.assertEqual(stats["input_tokens"], dict(known=5, unknown=5, known_sum=21))
        self.assertEqual(stats["output_tokens"], dict(known=1, unknown=9, known_sum=0))
        self.assertEqual(stats["status"], dict.fromkeys(study.STATUS, 1) | {"ok": 4})
        self.assertEqual(report["choice"]["by_condition"]["question"]["missing"], 6)
        for metric in (report["choice"], report["human_rubric"]["both_criteria"]):
            self.assertEqual(metric["by_condition"]["question"]["assigned"], 10)
            self.assertEqual(metric["paired_family_counts"]["flat_vs_question"]["incomplete"], 3)
            self.assertEqual(metric["paired_family_counts"]["structured_vs_flat"]["tie"], 5)

    def test_blind_review_and_stale_or_malformed_judgments(self):
        key = next(iter(self.reqs))
        a, c = self.collect([self.fixture(key)])
        packet = json.loads(study.review_pack(self.reqs, self.items, a)["packets.jsonl"])
        self.assertEqual(set(packet), {"review_id", "response_sha256", "question",
                                       "displayed_to_source", "citation_key", "reference", "response"})
        self.assertEqual(set(packet["question"]), {"instruction", "assumptions", "question",
                                                   "response_type", "choices"})
        self.assertEqual(packet["response"], a[key]["response"])
        self.assertNotIn(key, json.dumps(packet))
        form, = self.review(a)
        for changes in (dict(criteria_met=[1, 0]), dict(criteria_met=[True]), dict(notes="  "),
                        dict(reviewer=None), dict(score=1), dict(review_id="unassigned"),
                        dict(response_sha256="wrong")):
            with self.assertRaises(ValueError):
                self.summarize(a, c, [dict(form, **changes)])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.summarize(a, c, [form, form])
        with self.assertRaisesRegex(ValueError, "unknown"):
            self.summarize(*self.collect([]), [form])
        a[key]["response"]["argument"] += " "
        with self.assertRaisesRegex(ValueError, "stale"):
            self.summarize(a, c, [form])

    def test_review_keys_are_complete_and_common_to_all_arms(self):
        a, _ = self.collect(dict(self.fixture(k), elapsed_ms=120000) for k in self.reqs)
        packets = study.review_pack(self.reqs, self.items, a)["packets.jsonl"]
        by_id = {p["review_id"]: p for p in map(json.loads, packets.splitlines())}
        for item in self.items.values():
            keys = [self.key[item["slot"], condition] for condition in study.CONDITIONS]
            source = self.reqs[keys[-1]]["prompt"]
            for k in keys:
                packet = by_id[study.digest(["review", k])]
                self.assertEqual(packet["citation_key"]["relations"], source["relations"])
                cards = sorted(source["cards"], key=lambda c: c["id"])
                self.assertEqual(packet["citation_key"]["cards"], cards)
                self.assertEqual(packet["question"], self.reqs[keys[0]]["prompt"])

    def test_identical_text_in_two_arms_cannot_share_a_review(self):
        keys = [self.key["product1", condition] for condition in ("question", "flat")]
        attempts, choices = self.collect(self.fixture(k) for k in keys)
        first, second = self.review(attempts)
        self.assertEqual(attempts[keys[0]]["response"], attempts[keys[1]]["response"])
        first["review_id"] = second["review_id"]
        with self.assertRaisesRegex(ValueError, "stale"):
            self.summarize(attempts, choices, [first])

    def test_invalid_inputs(self):
        for changes in (dict(seed=False), dict(model=" "), dict(decoding={}), dict(extra=1),
                        dict(attempts=2), dict(attempts=True), dict(timeout_seconds=0),
                        dict(max_output_tokens=-1)):
            with self.assertRaises(ValueError):
                study.assignment(dict(CONFIG, **changes), self.groups, self.items)
        for text in ('{"x": {"a":1,"a":2}}', 'NaN', '1e309', '1.0', '', 'Infinity', '"\\ud800"'):
            with self.assertRaises(ValueError):
                study.parse(text)
        row = self.fixture(next(iter(self.reqs)))
        for changes in (dict(id="foreign"), dict(id=[]), dict(status="timeout"), dict(response=None),
                        dict(status="failed"), dict(input_tokens=True), dict(output_tokens=4097),
                        dict(elapsed_ms=-1), dict(elapsed_ms=120001), dict(retry=False),
                        dict(response=dict(row["response"], choice=["1", "1"])),
                        dict(response=dict(row["response"], choice=[1])),
                        dict(response=dict(row["response"], argument="  ")),
                        dict(response=dict(row["response"], score=True))):
            with self.assertRaises(ValueError):
                self.collect([dict(row, **changes)])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.collect([row, row])

    def test_cli_round_trip_and_tamper_check(self):
        def run(*args, success=True):
            result = subprocess.run([sys.executable, "-B", study.__file__, *args],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0 if success else 2, result.stderr)
            return json.loads(result.stdout) if success else result.stderr

        config, out, pack = (self.root / name for name in ("config.json", "run", "pack"))
        config.write_text(json.dumps(CONFIG), encoding="utf-8")
        self.assertEqual(run("prepare", out, "--config", config)["plan_sha256"], self.plan)
        journal = out / "journal.jsonl"
        self.assertEqual(len(list(study.rows(journal))), 30)
        journal.write_bytes(study.jsonl([self.fixture(next(iter(self.reqs)))]))
        run("prepare", out, "--config", config, success=False)
        self.assertEqual(run("review-pack", out, journal, pack)["reviewable"], 1)
        form, = study.rows(pack / "reviews.jsonl")
        form.update(reviewer="TEST ONLY", notes="Synthetic.", criteria_met=[False, True])
        self.grades.write_bytes(study.jsonl([form]))
        self.assertEqual(run("report", out, journal, "--reviews", self.grades)["reviewed"], 1)
        (out / "operator.jsonl").write_bytes(b"")
        self.assertIn("assignment drift", run("report", out, journal, success=False))


if __name__ == "__main__":
    unittest.main()
