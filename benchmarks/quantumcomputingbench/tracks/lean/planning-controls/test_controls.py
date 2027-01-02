"""Synthetic planning controls. No course data, answers or model calls."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "planning-visibility")]
import controls as c
from visibility import project
from qcb_proof_session import TASK_SCHEMA


def fixture(seed=13):
    def row(core, count, split="dev"):
        cards = [dict(id=f"tile{i}", target=f"Tile{i} ≠ Slate", depends_on=[])
                 for i in range(count)]
        goal = dict(id="panel", target="Panel ≠ Blank", depends_on=[n["id"] for n in cards])
        if count == 3:
            cards[2]["depends_on"] = ["tile0", "tile1"]
            goal["depends_on"] = ["tile0", "tile2"]
        return project({
            "schema_version": TASK_SCHEMA, "core_id": core, "contract_hash": c.digest(core),
            "family": f"tiles_{split}", "split": split, "snapshot_id": "toy",
            "library_revision": "toy_revision", "alignment_status": "fixture",
            "imports": ["Toy.Mosaic"], "question": f'Inspect the “β” panel with {count} tiles.',
            "assumptions": [], "conventions": [], "interfaces": [],
            "root_id": "panel", "nodes": [goal, *cards],
        }, seed=seed)

    return dict(course_id="toy", course_digest=c.digest("toy"), runtime_revision="toy_revision",
                qualification_digest=c.digest("fixture"), seed=seed, rows=[
                    row("A", 2), row("B", 3), row("C", 2), row("D", 1),
                    row("E", 2, "train"), row("F", 0, "test_public")])


class ControlTests(unittest.TestCase):
    def setUp(self):
        self.packet = fixture()
        self.seal = c.digest(self.packet)
        self.slots = c.assign(self.packet, expected_digest=self.seal)
        self.ids = {(s["core_id"], s["arm"]): key for key, s in self.slots.items()}

    def test_assignment_and_prompt_isolation(self):
        self.assertEqual(self.packet, fixture())
        self.assertEqual(self.slots, c.assign(fixture(), expected_digest=self.seal))
        self.assertEqual(len(self.slots), 4 * 7 + 4)
        self.assertEqual(len(self.ids), len(self.slots))
        for row in self.packet["rows"]:
            op, prompts = row["operator"], row["prompts"]
            slots = {s["arm"]: s for s in self.slots.values() if s["core_id"] == op["core_id"]}
            if op["skip"]:
                self.assertEqual(slots, {})
                continue
            cards = prompts["flat"]["cards"]
            suffixes = ("", "_reverse") if len(cards) > 1 else ("",)
            expected = {"question": prompts["question"]}
            for suffix in suffixes:
                order = cards[::-1] if suffix else cards
                flat = expected["flat" + suffix] = dict(prompts["flat"], cards=order)
                expected["structured" + suffix] = dict(prompts["structured"], cards=order)
                neutral = slots["neutral" + suffix]["prompt"]
                structured = slots["structured" + suffix]["prompt"]
                self.assertEqual(len(neutral.encode()), len(structured.encode()))
                padding = json.loads(neutral)["padding"]
                self.assertIsInstance(padding, str)
                self.assertEqual(set(padding), {"."})
                expected["neutral" + suffix] = dict(flat, padding=padding)
            self.assertEqual(set(slots), set(expected))
            for arm, slot in slots.items():
                self.assertEqual((slot["split"], slot["family"]), (op["split"], op["family"]))
                payload = json.loads(slot["prompt"])
                self.assertEqual(payload, expected[arm])
                self.assertEqual(slot["prompt"], json.dumps(payload, separators=(",", ":"), ensure_ascii=False))

    def test_order_is_reproducible_and_rotated_within_stratum(self):
        reloaded = json.loads(json.dumps(self.packet, sort_keys=True))
        self.assertEqual(list(self.slots), list(c.assign(reloaded, expected_digest=self.seal)))
        orders = {}
        for slot in self.slots.values():
            if slot["split"] == "dev" and slot["core_id"] != "D":
                orders.setdefault(slot["core_id"], []).append(slot["arm"])
        first, second, third = orders.values()
        self.assertEqual(second, first[1:] + first[:1])
        self.assertEqual(third, first[2:] + first[:2])

    def test_projection_seal_and_internal_consistency(self):
        with self.assertRaises(ValueError):
            c.assign(self.packet, expected_digest=c.digest("unrelated"))
        for case in ("duplicate", "seed", "flat", "structured", "head", "cycle", "repeat", "alias"):
            with self.subTest(case=case):
                packet = fixture()
                row = packet["rows"][1]
                prompts = row["prompts"]
                edges = prompts["structured"]["edges"]
                if case == "duplicate":
                    packet["rows"].append(deepcopy(row))
                elif case == "seed":
                    row["operator"]["seed"] += 1
                elif case in ("flat", "structured"):
                    prompts[case]["cards"][0]["statement"] = "changed"
                elif case == "head":
                    edges.pop(0)  # Remove the target while retaining a nonempty list.
                elif case == "cycle":
                    edges.append(dict(head=edges[1]["requires"][0], requires=[edges[1]["head"]]))
                elif case == "repeat":
                    edges.append(deepcopy(edges[0]))
                else:
                    edges[0]["requires"][0] = "C99"
                with self.assertRaises(ValueError):
                    c.assign(packet, expected_digest=c.digest(packet))

    def test_seed_types_and_reordered_schedule(self):
        from unittest.mock import patch

        for value in (13.0, True, -1, 2**32):
            packet = fixture()
            packet["seed"] = value
            for r in packet["rows"]:
                r["operator"]["seed"] = value
            with self.assertRaises(ValueError):
                c.assign(packet, expected_digest=c.digest(packet))
        with patch.object(c, "PROJECTION", self.seal), \
                patch.object(c, "SCHEDULE", c.digest(list(reversed(self.slots)))):
            with self.assertRaises(ValueError):
                c.tally(self.packet, [], expected_digest=self.seal)

    def verdict(self, core, arm, **changes):
        row = dict(id=self.ids[core, arm], target=True, derivation=True, closure=True)
        return {**row, **changes}

    def test_paired_counts_per_split_and_eligible_order(self):
        rows = [self.verdict("A", "structured"), self.verdict("A", "neutral", closure=False),
                self.verdict("B", "structured", target=False), self.verdict("B", "neutral"),
                self.verdict("C", "neutral_reverse"), self.verdict("C", "neutral"),
                self.verdict("D", "neutral", derivation=False),
                self.verdict("D", "structured", closure=False)]
        report = c.tally(self.packet, rows, expected_digest=self.seal)
        self.assertEqual(set(report), {"dev", "train"})
        self.assertEqual(report["train"]["by_arm"]["neutral"]["missing"], 1)
        dev = report["dev"]
        self.assertEqual(dev["families"], 1)
        self.assertEqual(dev["by_arm"]["structured"]["target"], 2)
        self.assertEqual(dev["by_arm"]["structured"]["derivation"], 3)
        self.assertEqual(dev["by_arm"]["structured"]["closure"], 2)
        self.assertEqual(dev["coverage"]["neutral_reverse_vs_neutral"],
                         dict(eligible=3, unavailable=1))
        self.assertEqual(dev["comparisons"]["structured_vs_neutral_multicard"],
                         dict(win=1, loss=1, tie=0, incomplete=1))
        for arm, counts in [("structured", (4, 3, 1, 1)), ("neutral", (4, 4, 2, 0)),
                            ("neutral_reverse", (3, 1, 1, 2)), ("question", (4, 0, 0, 4))]:
            actual = dev["by_arm"][arm]
            self.assertEqual(tuple(actual[k] for k in ("assigned", "reviewed", "passed", "missing")), counts)
        self.assertEqual(dev["comparisons"]["structured_vs_neutral"],
                         dict(win=1, loss=1, tie=1, incomplete=1))
        self.assertEqual(dev["comparisons"]["neutral_reverse_vs_neutral"],
                         dict(win=0, loss=0, tie=1, incomplete=2))

    def test_reject_duplicate_stale_and_malformed_verdicts(self):
        valid = self.verdict("A", "structured")
        newer = fixture(seed=14)
        with self.assertRaises(ValueError):
            c.tally(newer, [valid], expected_digest=c.digest(newer))
        with self.assertRaises(ValueError):
            c.tally(newer, [], expected_digest=self.seal)
        for rows in ([valid, valid], [dict(valid, target=1)], [dict(valid, closure="false")],
                     [dict(valid, derivation=None)], [dict(valid, score=True)], [{"id": valid["id"]}]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                c.tally(self.packet, rows, expected_digest=self.seal)


if __name__ == "__main__":
    unittest.main()
