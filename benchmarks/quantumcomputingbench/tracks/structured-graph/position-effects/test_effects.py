"""Synthetic regression and integration tests for four-view slot use."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from itertools import combinations, permutations, product
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import effects
from effects import pilot, positions, study
from test_positions import fixtures


def panel(kind, choices):
    rows = [(dict(zip("1234", order)), dict(status="ok", response=dict(choice=list(c))), False)
            for order, c in zip(positions.DESIGN, choices, strict=True)]
    status, value = effects.inspect_panel(kind, rows)
    assert status == "eligible"
    return value


class Profiles(unittest.TestCase):
    def test_partial_inclusion(self):
        for kind in ("set", "minimal_set"):
            p = panel(kind, ["12", "21", "13", "14"])
            result = effects.summarize([p])
            self.assertEqual(result["counts"], [[4, 2, 1, 1]])
            self.assertEqual(result["centered"], [[8, 0, -4, -4]])
            self.assertEqual(result["partly_fixed"], 1)
            self.assertEqual(result["fixed_changed_source"], 0)
            self.assertEqual(result["invariant_source"], 0)

    def test_exclusion_without_fixed_inclusion(self):
        p, _ = panel("set", ["12", "12", "13", "23"])
        self.assertFalse(p.partly_fixed)
        self.assertTrue(p.nonuniform)
        self.assertEqual(p.counts, ((3, 3, 2, 0),))

    def test_rank_changes_below_first(self):
        p, _ = panel("order", ["1234", "1342", "1423", "1234"])
        self.assertTrue(p.partly_fixed)
        self.assertEqual(p.counts[0], (4, 0, 0, 0))
        self.assertEqual(p.counts[1], (0, 2, 1, 1))
        self.assertEqual(list(map(sum, zip(*p.counts))), [4] * 4)
        q, _ = panel("order", ["1234", "2134", "3214", "4231"])
        self.assertEqual(q.counts[0], (1, 1, 1, 1))
        self.assertTrue(q.nonuniform)

    def test_all_constant_source_answers(self):
        for kind in ("set", "minimal_set", "order"):
            answers = (permutations("1234") if kind == "order" else
                       (s for n in range(5) for s in combinations("1234", n)))
            for source in answers:
                choices = [[str(order.index(s) + 1) for s in source] for order in positions.DESIGN]
                p, invariant = panel(kind, choices)
                self.assertTrue(invariant)
                self.assertFalse(p.partly_fixed or p.nonuniform)
                expected = ((1,) * 4,) * 4 if kind == "order" else ((len(source),) * 4,)
                self.assertEqual(p.counts, expected)

    def test_balanced_display_can_change_source(self):
        for kind, choices in (("set", "1243"), ("order", positions.DESIGN)):
            p, invariant = panel(kind, choices)
            self.assertFalse(invariant or p.nonuniform)

    def test_opposing_panels_do_not_hide_each_other(self):
        result = effects.summarize([panel("set", ["12", "21"] * 2), panel("set", ["34"] * 4)])
        self.assertEqual(result["nonuniform"], 2)
        self.assertEqual(result["fixed_changed_source"], 2)
        self.assertEqual(result["partly_fixed"], 0)
        self.assertEqual(result["centered"], [[0] * 4])

    def test_partial_counts_by_enumeration(self):
        # All set trajectories. For orders, relabel the first answer to identity.
        sets = [s for n in range(5) for s in combinations("1234", n)]
        orders = list(permutations("1234"))
        self.assertEqual(sum(effects.profile("set", c).partly_fixed
                             for c in product(sets, repeat=4)), 14896)
        self.assertEqual(24 * sum(effects.profile("order", [orders[0], *c]).partly_fixed
                                  for c in product(orders, repeat=3)), 19632)

    def test_outside_profile_domain(self):
        for bad in (["1"] * 3, ["11"] * 4, ["5"] * 4):
            self.assertRaises(ValueError, effects.profile, "set", bad)
        self.assertRaises(ValueError, effects.profile, "order", ["123"] * 4)
        self.assertRaises(ValueError, effects.profile, "other", ["1"] * 4)


class Journal(unittest.TestCase):
    def setUp(self):
        groups, items = fixtures()
        fake = patch.object(pilot, "load", return_value=(groups, items))
        fake.start()
        self.addCleanup(fake.stop)
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "attempts.jsonl"
        self.config = dict(seed=42, model="private", decoding="fixed", max_output_tokens=10,
                           timeout_seconds=2, attempts=1)
        self.path.touch()
        self.pin = positions.report(self.config, self.path)["assignment_sha256"]
        self.reqs = positions.assignment(self.config, groups, items)
        self.records = {}
        for key in self.reqs:
            self.records[key] = dict(study.unlogged(key), status="ok",
                                     response=dict(choice=list("1234"), argument="private"))

    def select(self, uid, condition):
        return [self.records[k] for k, r in self.reqs.items()
                if r["uid"] == "demo-item-" + str(uid) and r["condition"] == condition]

    def read(self):
        self.path.write_bytes(study.jsonl(self.records.values()))
        return effects.report(self.config, self.path, self.pin)

    def test_existing_journal_and_privacy(self):
        for r, choice in zip(self.select(2, "flat"), ["12", "12", "13", "14"]):
            r["response"]["choice"] = list(choice)
        result = self.read()
        old = positions.report(self.config, self.path)
        self.assertEqual(result["assigned"], 120)
        self.assertEqual(result["attempt_status"], old["telemetry"]["status"])
        for c, kinds in result["by_condition"].items():
            self.assertEqual(sum(v["available"]["fixed_changed_source"] for v in kinds.values()),
                             old["by_condition"][c]["same_positions_changed_source"])
            self.assertEqual(kinds["set"]["matched"]["partly_fixed"], int(c == "flat"))
            for v in kinds.values():
                self.assertEqual(v["available"], v["matched"])
        output = study.encode(result)
        self.assertFalse(any(key in output for key in self.records))
        self.assertFalse(any(s in output for s in ("private", "demo", "option a")))
        self.records = dict(reversed(self.records.items()))
        self.assertEqual(self.read(), result)

    def test_matching_uses_item_identity(self):
        for c, uid in zip(pilot.CONDITIONS, (1, 4, 7)):
            self.select(uid, c)[0].update(status="invalid", response=None)
        for kinds in self.read()["by_condition"].values():
            cell = kinds["minimal_set"]
            self.assertEqual(cell["incomplete"], 1)
            self.assertEqual(cell["panels_with_invalid"], 1)
            self.assertEqual(cell["available"]["eligible"], 2)
            self.assertEqual(cell["matched"]["eligible"], 0)
            self.assertIsNone(cell["matched"]["counts"])
            self.assertIsNone(cell["matched"]["centered"])

    def test_incomplete_takes_precedence_over_short_order(self):
        first, second, *_ = self.select(0, "question")
        del self.records[first["id"]]
        second["response"]["choice"] = []
        self.select(3, "question")[0]["response"]["choice"] = ["1"]
        result = self.read()
        self.assertEqual(result["attempt_status"]["unlogged"], 1)
        order = result["by_condition"]["question"]["order"]
        self.assertEqual((order["incomplete"], order["short_order"]), (1, 1))
        self.assertEqual(order["available"]["eligible"], 2)
        self.assertEqual(result["by_condition"]["flat"]["order"]["matched"]["eligible"], 2)

    def test_empty_set_and_missing_are_different(self):
        keep = self.select(2, "structured")
        for r in keep:
            r["response"]["choice"] = []
        self.records = {r["id"]: r for r in keep}
        cell = self.read()["by_condition"]["structured"]["set"]
        self.assertEqual(cell["available"]["counts"], [[0] * 4])
        self.assertEqual(cell["available"]["invariant_source"], 1)
        self.assertIsNone(cell["matched"]["counts"])

    def test_parent_retains_short_orders(self):
        for row in self.records.values():
            row["response"]["choice"] = ["1"]
        result = self.read()
        original = positions.report(self.config, self.path)
        for c, kinds in result["by_condition"].items():
            self.assertEqual(original["by_condition"][c]["same_positions_changed_source"], 10)
            self.assertEqual(kinds["order"]["short_order"], 4)
            self.assertEqual(sum(t["available"]["fixed_changed_source"] for t in kinds.values()), 6)

    def test_reject_drift_and_invalid_records(self):
        self.assertRaises(ValueError, effects.report, self.config, self.path, "0" * 64)
        self.config["seed"] += 1
        self.assertRaises(ValueError, self.read)
        self.config["seed"] -= 1
        row = next(iter(self.records.values()))
        self.path.write_bytes(study.jsonl([row, row]))
        self.assertRaises(ValueError, effects.report, self.config, self.path, self.pin)
        row["response"]["choice"] = ["2", "2"]
        self.assertRaises(ValueError, self.read)

    def test_redacted_cli_failure(self):
        config = self.path.with_suffix(".json")
        config.write_text(study.encode(self.config), encoding="utf-8")
        self.path.write_text('{"private": 1}', encoding="utf-8")
        args = ["effects.py", str(self.path), "--config", str(config), "--assignment-sha256", self.pin]
        out, err = StringIO(), StringIO()
        with patch.object(sys, "argv", args), redirect_stdout(out), redirect_stderr(err):
            with self.assertRaises(SystemExit) as failure:
                effects.main()
        self.assertEqual(out.getvalue() + err.getvalue(), "")
        self.assertNotIn("private", str(failure.exception))
        self.assertIn("Slot analysis failed", str(failure.exception))


if __name__ == "__main__":
    unittest.main()
