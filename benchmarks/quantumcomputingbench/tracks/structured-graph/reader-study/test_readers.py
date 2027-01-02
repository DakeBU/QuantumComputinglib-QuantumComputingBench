"""Public route checks and synthetic observations only."""
from collections import Counter
from itertools import permutations, product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import readers as study

CONFIG = dict(blocks_per_group=1, uncued_ms=1000, search_ms=5000)


def attempt(key, status="completed", success=True, elapsed=2000, *events):
    return dict(id=key, status=status, uncued_success=success, elapsed_ms=elapsed,
                events=[dict(kind=kind, ms=at) for kind, at in events])


class DesignTests(unittest.TestCase):
    def test_every_block_balances_goals_periods_and_arms(self):
        for nonce in ("0" * 32, "e1" * 16):
            config = dict(CONFIG, blocks_per_group=3)
            rows = list(study.schedule(config, nonce))
            self.assertEqual(len(rows), 108)
            self.assertEqual(len({r["seat"] for r in rows}), 36)
            goals = set(study.PARENTS)
            arms = set(study.ARMS.values())
            paired_blocks = Counter()
            for group, block in product(study.GROUPS, range(1, 4)):
                cells = [r for r in rows if r["group"] == group and r["block"] == block]
                observed = Counter((r["goal"], r["period"], r["arm"]) for r in cells)
                self.assertEqual(observed, Counter(product(goals, range(1, 4), arms)))
                orders, transitions = set(), Counter()
                for seat in {r["seat"] for r in cells}:
                    session = [r for r in cells if r["seat"] == seat]
                    self.assertEqual([r["period"] for r in session], [1, 2, 3])
                    orders.add(tuple(r["goal"] for r in session))
                    self.assertEqual({r["arm"] for r in session}, arms)
                    for previous, current in zip(session, session[1:]):
                        transition = (current["goal"], previous["arm"], current["arm"])
                        transitions[transition] += 1
                        if block <= 2:
                            paired_blocks[(group, current["period"], *transition)] += 1
                self.assertEqual(orders, set(permutations(goals)))
                self.assertEqual(transitions, Counter(product(goals, arms, arms)))
            self.assertEqual(paired_blocks, Counter(product(study.GROUPS, (2, 3), goals, arms, arms)))

    def test_questions_are_uncued_and_only_relations_differ(self):
        files, sources = study.materials("2" * 32, CONFIG)
        self.assertEqual(len(files), 9)
        for r in study.paths.ROUTES:
            q = json.loads(files[r.core + "-question.json"])
            flat = json.loads(files[r.core + "-flat.json"])
            guide = json.loads(files[r.core + "-guide.json"])
            self.assertEqual(set(q), {"time_ms", "assumptions", "claims", "instruction"})
            self.assertEqual(q["assumptions"], r.setup)
            self.assertCountEqual(q["claims"], [claim for _, claim in r.probes])
            self.assertEqual(q["time_ms"], CONFIG["uncued_ms"])
            self.assertEqual(set(flat), {"time_ms", "cards", "instruction"})
            self.assertEqual(flat["time_ms"], CONFIG["search_ms"])
            anchors = sources[r.core]["declarations"]
            self.assertEqual(set(anchors), {r.theorem, *(c.name for c in r.cards)})
            self.assertCountEqual(flat["cards"], [dict(id=anchors[c.name]["id"], fact=c.fact)
                                                   for c in r.cards])
            edges = guide.pop("relations")
            self.assertEqual(guide, flat)
            self.assertEqual([e["members"] for e in edges],
                             [[anchors[k]["id"] for k in join] for join in r.joins])
            for message in (q, flat, guide, edges):
                for hidden in (r.theorem, r.core, r.proof, r.witness):
                    self.assertNotIn(hidden, json.dumps(message, ensure_ascii=False))

    def test_pins_cover_source_software_config_and_identity(self):
        nonce = "0" * 32
        pin, slots, files = study.design(CONFIG, nonce)
        self.assertEqual(study.design(CONFIG, nonce), (pin, slots, files))
        for config, other in [(CONFIG, "1" * 32), (dict(CONFIG, uncued_ms=200), nonce),
                              (dict(CONFIG, search_ms=200), nonce)]:
            changed, new_slots, _ = study.design(config, other)
            self.assertNotEqual(pin, changed)
            self.assertTrue(slots.keys().isdisjoint(new_slots))
        with patch.object(study, "ROUTES_SHA256", "0" * 64), self.assertRaises(ValueError):
            study.design(CONFIG, nonce)
        with patch.object(study.paths, "declaration", side_effect=ValueError("drift")):
            with self.assertRaisesRegex(ValueError, "drift"):
                study.design(CONFIG, nonce)

    def test_bad_config_and_json(self):
        for config in [None, {}, dict(CONFIG, name="extra"), dict(CONFIG, search_ms=True),
                       dict(CONFIG, blocks_per_group=0), dict(CONFIG, uncued_ms=-1),
                       dict(CONFIG, blocks_per_group=101), dict(CONFIG, search_ms=86_400_001)]:
            with self.subTest(config=config), self.assertRaises(ValueError):
                study.design(config, "0" * 32)
        for text in ['{"x":1,"x":2}', '{"a":[{"x":1,"x":2}]}', '1e99', 'NaN',
                     'Infinity', '-Infinity', '"\\ud800"', '{"a":', 'true false']:
            with self.subTest(text=text), self.assertRaises(ValueError):
                study.parse(text)


class ReportTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "run"
        self.pin = study.prepare(self.root, CONFIG)["plan_sha256"]
        self.rows = [json.loads(line) for line in (self.root / "schedule.jsonl").read_bytes().splitlines()]
        self.keys = [r["id"] for r in self.rows if r["group"] == "novice" and r["arm"] == "flat"]
        self.journal = self.root / "journal.jsonl"

    def report(self, *rows):
        self.journal.write_bytes(b"".join(study.encode(r) for r in rows))
        return study.report(self.root, self.pin)

    def test_empty_and_mixed_denominators(self):
        empty = self.report()
        self.assertEqual(empty["assigned"], 36)
        self.assertEqual(empty["seats_per_group"], 6)
        for group in empty["by_group"].values():
            for cell in group.values():
                self.assertEqual(cell["assigned"], 9)
                self.assertEqual(cell["first_period"]["assigned"], 3)
                self.assertEqual(cell["first_period"]["status"]["unlogged"], 3)
                self.assertEqual(cell["status"]["unlogged"], 9)
                self.assertIsNone(cell["wrong_turns"])
                self.assertIsNone(cell["first_useful_ms"]["median"])
                self.assertIsNone(cell["completion_ms"]["median"])
        k = self.keys
        result = self.report(
            attempt(k[0], "completed", False, 100, ("first_useful", 0), ("wrong_turn", 100)),
            attempt(k[1], "completed", True, 5000),
            attempt(k[2], "timeout", None, 5000, ("wrong_turn", 100), ("first_useful", 5000)),
            attempt(k[3], "stopped", False, 300, ("wrong_turn", 300)),
            attempt(k[4], "uncued_only", True, None),
            attempt(k[5], "missed", None, None),
            attempt(k[6], "unlogged", None, None))
        cell = result["by_group"]["novice"]["flat"]
        self.assertEqual(cell["status"], dict(completed=2, timeout=1, stopped=1,
                                              uncued_only=1, missed=1, unlogged=3))
        self.assertEqual(cell["uncued"], dict(marked=4, passed=2, unknown=5))
        self.assertEqual(cell["searches"], 4)
        self.assertEqual(cell["wrong_turns"], 3)
        self.assertEqual(cell["first_useful_ms"], dict(observed=2, none_observed=2, median=2500))
        self.assertEqual(cell["completion_ms"], dict(observed=2, median=2550))
        self.assertEqual(result["by_group"]["experienced"], empty["by_group"]["experienced"])
        for row in self.rows:
            for field in ("seat", "id", "goal"):
                self.assertNotIn(row[field], json.dumps(result))

    def test_first_period_excludes_later_exposures(self):
        result = self.report(*(attempt(r["id"], success=r["period"] > 1) for r in self.rows))
        for group in result["by_group"].values():
            for cell in group.values():
                self.assertEqual(cell["uncued"]["passed"], 6)
                first = cell["first_period"]
                self.assertEqual(first["uncued"], dict(marked=3, passed=0, unknown=0))

    def test_full_synthetic_journal(self):
        result = self.report(*(attempt(r["id"]) for r in reversed(self.rows)))
        for group in result["by_group"].values():
            for cell in group.values():
                self.assertEqual(cell["status"]["completed"], 9)
                self.assertEqual(cell["uncued"]["marked"], 9)
                self.assertEqual(cell["wrong_turns"], 0)
                self.assertEqual(cell["first_useful_ms"]["none_observed"], 9)

    def test_reject_bad_records_and_timing(self):
        key = self.keys[0]
        first = ("first_useful", 1)
        for row in [[], {}, attempt("foreign"), attempt(True), attempt(key, "absent"),
                    dict(attempt(key), name="extra"), attempt(key, success=1),
                    attempt(key, elapsed=True), attempt(key, elapsed=5001), attempt(key, elapsed=-1),
                    attempt(key, "stopped", False, 5000), attempt(key, "timeout", False, 4999),
                    attempt(key, "missed", True, None), attempt(key, "uncued_only", True, 0),
                    attempt(key, "unlogged", None, None, first), dict(attempt(key), events=None),
                    dict(attempt(key), events=[dict(kind="wrong_turn", ms=1, name="extra")]),
                    attempt(key, "completed", True, 25, ("unknown", 1)),
                    attempt(key, "completed", True, 25, ("first_useful", False)),
                    attempt(key, "completed", True, 25, ("first_useful", 26)),
                    attempt(key, "completed", True, 25, first, first),
                    attempt(key, "completed", True, 25, ("wrong_turn", 2), first)]:
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, "line 1"):
                self.report(row)
        with self.assertRaisesRegex(ValueError, "line 2"):
            self.report(attempt(key), attempt(key))
        for raw in [b'{"id":"a","id":"b"}\n', b'\n', b'\xff', b'{"ms":NaN}']:
            self.journal.write_bytes(raw)
            with self.assertRaises(ValueError):
                study.report(self.root, self.pin)

    def test_reject_plan_material_and_schedule_drift(self):
        with self.assertRaises(FileExistsError):
            study.prepare(self.root, CONFIG)
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            study.report(self.root, "0" * 64)
        for name in ("plan.json", "schedule.jsonl", "sp-005-guide.json",
                     "be-112-question.json", "sp-007-flat.json"):
            target = self.root / name
            data = target.read_bytes()
            target.write_bytes(b" " + data[1:])
            with self.subTest(name=name), self.assertRaises(ValueError):
                study.report(self.root, self.pin)
            target.write_bytes(data)
        self.journal.unlink()
        with self.assertRaises(FileNotFoundError):
            study.report(self.root, self.pin)

    def test_cli(self):
        cli = [sys.executable, "-B", str(Path(study.__file__))]
        run = self.root.parent / "new"
        config = self.root.parent / "config.json"
        config.write_bytes(study.encode(CONFIG))
        receipt = json.loads(subprocess.check_output([*cli, "prepare", run, "--config", config]))
        command = [*cli, "report", run, "--plan", receipt["plan_sha256"]]
        self.assertEqual(json.loads(subprocess.check_output(command))["assigned"], 36)
        (run / "journal.jsonl").write_bytes(study.encode(attempt(self.keys[0])))
        error = subprocess.run(command, capture_output=True)
        self.assertEqual(error.returncode, 2)
        self.assertEqual(error.stdout, b"")
        self.assertIn(b"unknown or repeated", error.stderr)


if __name__ == "__main__":
    unittest.main()
