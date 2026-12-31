"""Only synthetic responses, randomized labels and fictitious review marks."""
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import series
from series import study

OK = (True, True)
NO = (True, False)
WIN, LOSS, TIE = (NO, OK), (OK, NO), (OK, OK)
CONFIG = dict(model="synthetic", seeds=[31, 31], decoding="fixture", timeout_seconds=1,
              max_output_tokens=10, attempts=1)


def neutral():
    return {p: [TIE, TIE] for p in series.PAIRS}


class Statistics(unittest.TestCase):
    def test_repetition_changes_no_sampling_unit(self):
        panel = neutral()
        panel["product"] = [WIN, WIN]
        result = series.contrast(panel)
        self.assertEqual(result["assigned"], 10)
        self.assertEqual(result["mean_delta"], 0.2)
        self.assertEqual(result["leave_one_family_out"], [0, 0.25])
        self.assertEqual(result["family_bootstrap"]["draws"], 3125)
        self.assertEqual(result["grouped_bootstrap"]["draws"], 256)
        repeated = series.contrast({k: v * 3 for k, v in panel.items()})
        for key in ("family_bootstrap", "grouped_bootstrap", "mean_delta"):
            self.assertEqual(repeated[key], result[key])

    def test_reversal_is_visible(self):
        panel = neutral()
        panel["merge"] = [WIN, LOSS]
        result = series.contrast(panel)
        self.assertEqual([result[k] for k in ("win", "loss", "tie", "incomplete")], [1, 1, 8, 0])
        self.assertEqual(result["families_with_observed_win_and_loss"], 1)
        self.assertEqual(result["family_bootstrap"]["percentiles_95"], [0, 0])

    def test_shared_cluster_keeps_both_families_and_their_weight(self):
        panel = neutral()
        panel.update(branch=[WIN]*2, envelope=[WIN]*2, merge=[LOSS]*2)
        result = series.contrast(panel)
        self.assertEqual(result["without_shared"], dict(assigned=6, net_bounds=[-2, -2]))
        self.assertEqual(result["family_bootstrap"]["percentiles_95"], [-2/5, 4/5])
        self.assertEqual(result["grouped_bootstrap"]["percentiles_95"], [-3/4, 6/7])

    def test_every_missing_pattern(self):
        for marks in product((None, False, True), repeat=4):
            if None not in marks:
                continue
            panel = neutral()
            panel["lift"][0] = marks[:2], marks[2:]
            possibilities = [int(c and d) - int(a and b) for a,b,c,d in
                             product(*[(False, True) if v is None else (v,) for v in marks])]
            result = series.contrast(panel)
            self.assertEqual(result["net_bounds"], [min(possibilities), max(possibilities)])
            self.assertEqual(result["incomplete"], 1)
            for key in ("mean_delta", "family_bootstrap", "grouped_bootstrap", "leave_one_family_out"):
                self.assertIsNone(result[key])

    def test_reject_malformed_panel(self):
        for flaw in ([WIN], [WIN, (OK, [1, True])], [LOSS, (OK, [None])]):
            with self.assertRaises(ValueError):
                series.contrast(dict(neutral(), lift=flaw))
        with self.assertRaises(ValueError):
            series.contrast(dict(neutral(), extra=[TIE, TIE]))


class SeriesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups, cls.items = study.pilot.load()

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "series"
        self.grades = Path(tmp.name) / "grades"

    def start(self, seeds=None):
        config = CONFIG if seeds is None else dict(CONFIG, seeds=seeds)
        receipt = series.prepare(self.root, config, self.groups, self.items)
        self.pin = receipt["plan_sha256"]
        self.plan, self.runs = series.restore(self.root, self.pin, self.groups, self.items)

    def report(self, grades=None):
        return series.summary(self.root, self.plan, self.runs, self.items, grades)

    def journal(self, i):
        return self.root / series.run_name(i) / "journal.ndjson"

    def fill(self, decide):
        for i, runs in enumerate(self.runs, 1):
            answers = []
            for key, row in runs.items():
                item = self.items[row["uid"]]
                reference = item["reference"]
                correct = decide(i, item["pair"], row["condition"])
                answer = reference["valid_choices"][0] if correct else reference["reject_example"]
                labels = {src: shown for shown, src in row["labels"].items()}
                response = dict(choice=[labels[x] for x in answer], argument="Synthetic fixture.")
                answers.append(dict(study.unlogged(key), status="ok", response=response, elapsed_ms=10))
            self.journal(i).write_bytes(study.jsonl(reversed(answers)))

    def test_fixed_presentations_have_unique_assignments(self):
        self.start()
        first, second = self.runs
        self.assertEqual(list(first.values()), list(second.values()))
        self.assertFalse(first.keys() & second.keys())
        self.assertEqual(self.plan["presentation"], "fixed")
        self.assertEqual(self.plan["parents"][0], self.plan["parents"][1])
        other = series.prepare(self.grades, CONFIG, self.groups, self.items)
        self.assertNotEqual(other["plan_sha256"], self.pin)
        with self.assertRaises(ValueError):
            series.restore(self.root, other["plan_sha256"], self.groups, self.items)
        with self.assertRaises(FileExistsError):
            series.prepare(self.root, CONFIG, self.groups, self.items)

    def test_align_by_identity_and_preserve_reversals(self):
        self.start([8, 21])
        self.assertEqual(self.plan["presentation"], "varied")
        self.fill(lambda i, p, c: p != "merge" or (c == "question") == (i == 2))
        result = self.report()
        diff = result["metrics"]["choice"]["flat_vs_question"]
        self.assertEqual([diff[k] for k in ("win", "loss", "tie")], [1, 1, 8])
        self.assertEqual(result["metrics"]["choice"]["structured_vs_flat"]["tie"], 10)
        self.assertEqual(result["metrics"]["both_criteria"]["flat_vs_question"]["incomplete"], 10)
        self.assertEqual(result["telemetry"]["flat"]["elapsed_ms"]["known_sum"], 200)
        self.assertIsNone(result["telemetry"]["flat"]["input_tokens"]["known_sum"])
        encoded = json.dumps(result)
        for value in ["Synthetic fixture.", CONFIG["model"], *self.items, *self.runs[0]]:
            self.assertNotIn(value, encoded)

    def test_empty_or_failed_calls(self):
        self.start()
        k = next(k for k,r in self.runs[0].items() if r["condition"] == "flat")
        self.journal(1).write_bytes(study.jsonl([dict(study.unlogged(k), status="timeout", input_tokens=5)]))
        result = self.report()
        self.assertEqual(result["assigned"], 60)
        self.assertEqual(result["metrics"]["choice"]["by_condition"]["flat"]["missing"], 20)
        diff = result["metrics"]["choice"]["flat_vs_question"]
        self.assertEqual(diff["incomplete"], 10)
        self.assertEqual(diff["net_bounds"], [-10, 10])
        self.assertIsNone(diff["mean_delta"])
        self.assertEqual(result["telemetry"]["flat"]["status"]["timeout"], 1)
        self.assertEqual(result["telemetry"]["flat"]["input_tokens"]["known_sum"], 5)

    def test_manual_review_round_trip_and_stale_marks(self):
        self.start()
        self.fill(lambda *_: False)
        info = series.pack(self.root, self.plan, self.runs, self.items, self.grades)
        self.assertEqual(info["reviewable"], 60)
        for i in (1, 2):
            path = self.grades / series.run_name(i) / "reviews.jsonl"
            rows = [dict(row, reviewer="fixture", notes="No real review.", criteria_met=[True, True])
                    for row in study.rows(path)]
            path.write_bytes(study.jsonl(rows))
        metrics = self.report(self.grades)["metrics"]
        self.assertEqual(metrics["choice"]["by_condition"]["structured"]["failed"], 20)
        self.assertEqual(metrics["both_criteria"]["by_condition"]["structured"]["passed"], 20)
        path.write_bytes(study.jsonl(rows[:-1]))
        partial = self.report(self.grades)
        self.assertEqual(partial["reviewed"], 59)
        rows[0]["response_sha256"] = "changed"
        path.write_bytes(study.jsonl(rows))
        with self.assertRaises(ValueError):
            self.report(self.grades)

    def test_duplicate_and_cross_run_rows(self):
        self.start()
        for payload in (self.journal(2).read_bytes(), self.journal(1).read_bytes() * 2):
            self.journal(1).write_bytes(payload)
            with self.assertRaises(ValueError):
                self.report()

    def test_late_validation_failure_leaves_no_review_directory(self):
        self.start()
        self.journal(2).write_bytes(self.journal(1).read_bytes())
        with self.assertRaises(ValueError):
            series.pack(self.root, self.plan, self.runs, self.items, self.grades)
        self.assertFalse(self.grades.exists())

    def test_same_parent_different_display_bytes(self):
        self.start()
        original = study.assignment

        def reorder(*args):
            parent, reqs, files = original(*args)
            row = next(iter(reqs.values()))
            row["prompt"] = dict(reversed(row["prompt"].items()))
            return parent, reqs, files
        with patch.object(study, "assignment", reorder):
            variant, _ = series.design(CONFIG, self.plan["nonce"], self.groups, self.items)
        self.assertEqual(self.plan["parents"], variant["parents"])
        self.assertNotEqual(self.plan["request_sha256"], variant["request_sha256"])
        self.assertNotEqual(self.pin, variant["plan_sha256"])

    def test_roster_plan_and_request_drift(self):
        self.start()
        for path in (self.root / "series.json", self.root / "run-002" / "requests.ndjson"):
            original = path.read_bytes()
            path.write_bytes(original + b" ")
            with self.assertRaises(ValueError):
                series.restore(self.root, self.pin, self.groups, self.items)
            path.write_bytes(original)
        (self.root / "run-003").mkdir()
        with self.assertRaises(ValueError):
            series.restore(self.root, self.pin, self.groups, self.items)

    def test_invalid_series(self):
        for field, value in (("seeds", []), ("seeds", [1]), ("seeds", [True, True]),
                             ("seeds", [1,1,2]), ("attempts", 2), ("model", "")):
            with self.assertRaises(ValueError):
                series.prepare(self.root, dict(CONFIG, **{field: value}), self.groups, self.items)
            self.assertFalse(self.root.exists())

    def test_cli_suppresses_inputs_on_error(self):
        self.start()
        self.journal(1).write_text('{"confidential":1}\n', encoding="utf-8")
        run = subprocess.run([sys.executable, "-B", series.__file__, "report", self.root, "--plan", self.pin],
                             text=True, capture_output=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertFalse(run.stdout)
        self.assertNotIn("confidential", run.stderr)


if __name__ == "__main__":
    unittest.main()
