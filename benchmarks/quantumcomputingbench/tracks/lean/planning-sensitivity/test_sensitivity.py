"""Synthetic review ledgers for the two presentation schedules."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "planning-controls"),
                str(HERE.parent / "planning-length")]
import controls
import lengths
import sensitivity
from test_controls import fixture


def ids(packet, module):
    slots = module.assign(packet, expected_digest=controls.digest(packet))
    return {(s["core_id"], s["arm"]): key for key, s in slots.items()}


def verdict(key, **changes):
    return dict(dict(id=key, target=True, derivation=True, closure=True), **changes)


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tasks = [dict(core_id=k, imports=[f"Toy.Group{i % 2}"],
                           interfaces=[] if k == "C" else ["candidate"])
                      for i, k in enumerate("ABCD")]
        self.packet = dict(rows=[dict(operator=dict(core_id=t["core_id"],
                                                   task_hash=controls.digest(t)))
                                 for t in self.tasks])
        # Contexts interleave in course order. B succeeds only with explicit arguments.
        hits = {(1, 0, 1): ["toy"], (3, 0, 0): [], (3, 0, 1): []}

        def probe(group):
            indices = {i for i, _ in group}
            return {k: v for k, v in hits.items() if k[0] in indices}

        ex = sensitivity.exposure
        self.enterContext(patch.object(controls, "PROJECTION", controls.digest(self.packet)))
        evidence = controls.digest([[*k, hits[k]] for k in sorted(hits)])
        self.enterContext(patch.object(sensitivity, "EVIDENCE", evidence))
        self.enterContext(patch.object(ex, "_course", return_value=self.tasks))
        self.enterContext(patch.object(ex, "_probe", side_effect=probe))
        self.enterContext(patch.object(ex, "proof_input_digest", return_value=ex.SOURCE))
        self.enterContext(patch.object(sensitivity.subprocess, "check_output",
                                       return_value="Lean (version 4.33.0, synthetic)"))

    def test_direct_forms_and_absent_candidates(self):
        self.assertEqual(sensitivity._measure(self.packet),
                         dict(A="listed_miss", B="direct", C="unlisted", D="direct"))

    def test_reject_changed_order_task_evidence_or_sources(self):
        ex = sensitivity.exposure
        changed = [dict(self.tasks[0], interfaces=[]), *self.tasks[1:]]
        for mutation in (patch.object(ex, "_course", return_value=self.tasks[::-1]),
                         patch.object(ex, "_course", return_value=changed),
                         patch.object(ex, "_probe", return_value={}),
                         patch.object(ex, "proof_input_digest", side_effect=[ex.SOURCE, "changed"])):
            with mutation, self.assertRaises(ValueError):
                sensitivity._measure(self.packet)


class SensitivityTests(unittest.TestCase):
    def setUp(self):
        self.packet = fixture()
        self.labels = dict(A="direct", B="unlisted", C="listed_miss", D="listed_miss",
                           E="listed_miss", F="direct")
        self.ids = ids(self.packet, controls)

    def analyze(self, rows, schedule="original"):
        return sensitivity._analyze(self.packet, self.labels, rows, schedule=schedule)

    def test_nested_populations_and_missing_rows(self):
        groups = self.analyze([])["populations"]
        for name, count in [("matched", 4), ("no_direct", 3), ("listed_miss", 2)]:
            split = groups[name]
            self.assertEqual(set(split), {"dev", "train"})  # F has no cards.
            self.assertEqual(split["train"]["cores"], 1)
            dev = split["dev"]
            self.assertEqual((dev["cores"], dev["families"]), (count, 1))
            self.assertEqual(dev["by_arm"]["structured"]["missing"], count)
            self.assertEqual(dev["coverage"]["neutral_reverse_vs_neutral"],
                             dict(eligible=count - 1, unavailable=1))  # D has one card.

    def test_full_tally_preserved_on_both_schedules(self):
        for schedule, module in [("original", controls), ("revised", lengths)]:
            keys = ids(self.packet, module)
            rows = [verdict(key, closure=i % 3 == 0, derivation=i % 5 != 0)
                    for i, key in enumerate(keys.values()) if i % 4]
            report = self.analyze(rows, schedule)
            self.assertEqual(report["populations"]["matched"],
                             module.tally(self.packet, rows, expected_digest=controls.digest(self.packet)))
            if schedule == "original":
                prior = report
            else:
                for name in ("populations", "paired"):
                    self.assertEqual(report[name], prior[name])

    def test_orders_use_the_same_complete_cores(self):
        def pair(core, suffix, after, before):
            return [verdict(self.ids[core, "structured" + suffix], target=after),
                    verdict(self.ids[core, "neutral" + suffix], derivation=before)]

        rows = (pair("A", "", True, False) + pair("A", "_reverse", False, True)
                + pair("B", "", False, True) + pair("C", "_reverse", True, False)
                + pair("D", "", True, True) + pair("E", "", False, False)
                + pair("E", "_reverse", True, True))
        report = self.analyze(rows)
        dev = report["paired"]["matched"]["dev"]
        self.assertEqual(dev["joint"], dict(eligible=3, complete=1, missing=2))
        self.assertEqual(dev["forward"], dict(win=1, loss=0, tie=0))
        self.assertEqual(dev["reverse"], dict(win=0, loss=1, tie=0))
        for pop, count in [("no_direct", 2), ("listed_miss", 1)]:
            paired = report["paired"][pop]
            self.assertEqual(paired["dev"]["joint"], dict(eligible=count, complete=0, missing=count))
            for direction in ("forward", "reverse"):
                self.assertEqual(paired["train"][direction], dict(win=0, loss=0, tie=1))
        # B still contributes a reviewed forward loss to the ordinary tally.
        contrasts = report["populations"]["no_direct"]["dev"]["comparisons"]
        self.assertEqual(contrasts["structured_vs_neutral"], dict(win=0, loss=1, tie=1, incomplete=1))

    def test_labels_cover_the_original_packet(self):
        missing = self.labels.copy()
        del missing["F"]
        for labels in (missing, dict(self.labels, G="unlisted"), dict(self.labels, A="unknown")):
            with self.subTest(labels=labels), self.assertRaises(ValueError):
                sensitivity._analyze(self.packet, labels, [], schedule="original")
        with self.assertRaises(ValueError):
            self.analyze([], "other")

    def test_foreign_and_reassigned_ids_rejected(self):
        filtered = dict(self.packet, rows=self.packet["rows"][1:])
        for schedule, same, other in [("original", controls, lengths), ("revised", lengths, controls)]:
            for source in (ids(filtered, same), ids(self.packet, other)):
                with self.assertRaises(ValueError):
                    self.analyze([verdict(source["C", "neutral"])], schedule)

    def test_validate_even_rows_removed_by_filtering(self):
        direct = verdict(self.ids["A", "neutral"])
        for rows in ([direct, direct], [dict(direct, closure=1)], [dict(direct, arm="flat")],
                     [dict(direct, id="unknown")]):
            with self.assertRaises(ValueError):
                self.analyze(rows)


if __name__ == "__main__":
    unittest.main()
