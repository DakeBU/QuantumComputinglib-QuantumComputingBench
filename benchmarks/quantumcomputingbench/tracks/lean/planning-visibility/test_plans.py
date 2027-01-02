"""In-memory tests of planning assignments and manually adjudicated counts."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_visibility import example
import visibility
import plans


def projected(core, family="alpha", split="dev", *, singleton=False):
    task = example()
    task.update(core_id=core, family=family, split=split)
    if singleton:
        root = next(n for n in task["nodes"] if n["id"] == task["root_id"])
        task["nodes"] = [dict(root, depends_on=[])]
    return visibility.project(task, seed=0)


def review(identifier, target=True, derivation=True, closure=True):
    return dict(id=identifier, target=target, derivation=derivation, closure=closure)


class PlanningTests(unittest.TestCase):
    def test_assignment_identity_and_packet_binding(self):
        packet = {"seed": 0, "rows": [
            projected("a"), projected("b", "beta", "test_public"),
            projected("c", singleton=True),
        ]}
        assigned = plans.assign(packet)
        self.assertIsInstance(assigned, dict)
        self.assertEqual(assigned, plans.assign(deepcopy(packet)))
        self.assertCountEqual(assigned.values(), [
            (split, family, core, arm)
            for split, family, core in (("dev", "alpha", "a"), ("test_public", "beta", "b"))
            for arm in ("question", "flat", "structured")
        ])
        for identifier in assigned:
            self.assertRegex(identifier, r"^[0-9a-f]{64}\Z")
        for index in (1, 2):
            with self.subTest(changed_row=index):
                changed = deepcopy(packet)
                changed["rows"][index] = projected("other", singleton=index == 2)
                self.assertTrue(assigned.keys().isdisjoint(plans.assign(changed)))
                with self.assertRaises(ValueError):
                    plans.tally(changed, [review(next(iter(assigned)))])

    def test_strict_review_validation(self):
        packet = {"seed": 0, "rows": [projected("a")]}
        valid = review(next(iter(plans.assign(packet))))
        for key in valid:
            incomplete = valid.copy()
            del incomplete[key]
            with self.subTest(missing=key), self.assertRaises(ValueError):
                plans.tally(packet, [incomplete])
        for key in ("target", "derivation", "closure"):
            for value in (1, 0, 1.0, "false", None, [], {}):
                with self.subTest(field=key, value=value), self.assertRaises(ValueError):
                    plans.tally(packet, [dict(valid, **{key: value})])
        for label, rows in (
            ("unknown", [valid, review("0" * 64)]),
            ("extra field", [dict(valid, passed=True)]),
            ("duplicate", [valid, valid.copy()]),
            ("conflicting duplicate", [valid, dict(valid, closure=False)]),
        ):
            with self.subTest(label=label), self.assertRaises(ValueError):
                plans.tally(packet, iter(rows))

    def test_no_contrast_and_no_reviews(self):
        packet = {"seed": 0, "rows": [projected("skip", family="unused", singleton=True)]}
        self.assertEqual(plans.assign(packet), {})
        self.assertEqual(plans.tally(packet, []), {})
        packet["rows"].append(projected("a"))
        self.assertEqual(plans.tally(packet, []), {"dev": {
            "families": 1,
            "by_arm": {
                arm: dict(assigned=1, reviewed=0, passed=0, missing=1,
                          target=0, derivation=0, closure=0)
                for arm in ("question", "flat", "structured")
            },
            "comparisons": {
                name: dict(win=0, loss=0, tie=0, incomplete=1)
                for name in ("flat_vs_question", "structured_vs_flat")
            },
        }})

    def test_paired_counts_by_core_within_split(self):
        packet = {"seed": 0, "rows": [
            projected("a"), projected("b"), projected("c", "beta"), projected("d", "beta"),
            projected("e", "alpha", "test_public"), projected("skip", "unused", singleton=True),
        ]}
        ids = {(core, arm): key for key, (_, _, core, arm) in plans.assign(packet).items()}
        rows = [
            review(ids["a", "question"], target=False),
            review(ids["a", "flat"]),
            review(ids["a", "structured"], closure=False),
            review(ids["b", "question"]),
            review(ids["b", "flat"]),
            review(ids["b", "structured"], derivation=False),
            review(ids["c", "question"], derivation=False),
            review(ids["c", "flat"], closure=False),
            review(ids["d", "question"]),
            review(ids["d", "structured"]),
            review(ids["e", "question"]),
            review(ids["e", "flat"], False, False, False),
            review(ids["e", "structured"]),
        ]
        # c and d have complementary gaps. They cannot form a pair even in the same family.
        self.assertEqual(plans.tally(packet, reversed(rows)), {
            "dev": {
                "families": 2,
                "by_arm": {
                    "question": dict(assigned=4, reviewed=4, passed=2, missing=0,
                                     target=3, derivation=3, closure=4),
                    "flat": dict(assigned=4, reviewed=3, passed=2, missing=1,
                                 target=3, derivation=3, closure=2),
                    "structured": dict(assigned=4, reviewed=3, passed=1, missing=1,
                                       target=3, derivation=2, closure=2),
                },
                "comparisons": {
                    "flat_vs_question": dict(win=1, loss=0, tie=2, incomplete=1),
                    "structured_vs_flat": dict(win=0, loss=2, tie=0, incomplete=2),
                },
            },
            "test_public": {
                "families": 1,
                "by_arm": {
                    "question": dict(assigned=1, reviewed=1, passed=1, missing=0,
                                     target=1, derivation=1, closure=1),
                    "flat": dict(assigned=1, reviewed=1, passed=0, missing=0,
                                 target=0, derivation=0, closure=0),
                    "structured": dict(assigned=1, reviewed=1, passed=1, missing=0,
                                       target=1, derivation=1, closure=1),
                },
                "comparisons": {
                    "flat_vs_question": dict(win=0, loss=1, tie=0, incomplete=0),
                    "structured_vs_flat": dict(win=1, loss=0, tie=0, incomplete=0),
                },
            },
        })


if __name__ == "__main__":
    unittest.main()
