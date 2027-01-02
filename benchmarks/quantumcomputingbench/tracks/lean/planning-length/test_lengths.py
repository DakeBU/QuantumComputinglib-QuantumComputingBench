"""Synthetic graph and review fixtures only."""
from collections import defaultdict
from itertools import product
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "planning-controls")]
import controls as old
import lengths as m
from test_controls import fixture


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def enumerate_lengths(n):
    labels = [f"C{i:02}" for i in range(1, n + 1)]
    flat = dict(cards=[dict(id=x, statement="β ≠ γ") for x in labels])
    base = len(compact(flat))
    counts = defaultdict(set)
    # Each vertex may require any subset of the preceding cards. If each
    # card is used, following its users eventually reaches the last vertex.
    for masks in product(*(range(1 << i) for i in range(1, n + 1))):
        used = 0
        for mask in masks:
            used |= mask
        if used != (1 << n) - 1:
            continue
        edges = [dict(head=head, requires=[x for i, x in enumerate(labels) if mask >> i & 1])
                 for head, mask in zip(labels[1:] + ["target"], masks) if mask]
        delta = len(compact(dict(flat, edges=edges))) - base
        counts[delta].add((len(edges), sum(len(e["requires"]) for e in edges)))
    return counts


class InferenceTests(unittest.TestCase):
    def test_all_ordered_dags_through_five_cards(self):
        for n in range(1, 6):
            counts = enumerate_lengths(n)
            self.assertEqual(m.feasible(n), set().union(*counts.values()))
            for delta in range(min(counts) - 1, max(counts) + 2):
                with self.subTest(cards=n, increment=delta):
                    if delta in counts:
                        self.assertEqual(m.infer(n, delta), counts[delta])
                    else:
                        with self.assertRaises(ValueError):
                            m.infer(n, delta)

    def test_ambiguous_increment_and_label_boundary(self):
        self.assertEqual(m.infer(7, 251), {(4, 21), (7, 7)})
        self.assertEqual(m.infer(99, 47 + 6 * 98), {(1, 99)})

    def test_invalid_sizes(self):
        for n in (0, -1, True, 1.0, "1", 100):
            with self.assertRaises(ValueError):
                m.feasible(n)
            with self.assertRaises(ValueError):
                m.infer(n, 47)
        for delta in (-1, 0, 47.0, "47", True, 48):
            with self.assertRaises(ValueError):
                m.infer(1, delta)


class ScheduleTests(unittest.TestCase):
    def setUp(self):
        self.packet = fixture()
        self.seal = old.digest(self.packet)
        self.original = old.assign(self.packet, expected_digest=self.seal)
        self.slots = m.assign(self.packet, expected_digest=self.seal)

    def test_same_order_and_exact_complete_graph_budget(self):
        self.assertEqual(self.packet, fixture())
        reloaded = json.loads(json.dumps(self.packet, sort_keys=True))
        rerun = m.assign(reloaded, expected_digest=self.seal)
        self.assertEqual(list(self.slots.items()), list(rerun.items()))
        self.assertTrue(self.slots.keys().isdisjoint(self.original))
        self.assertEqual(len(self.slots), len(self.original))
        for before, after in zip(self.original.values(), self.slots.values()):
            self.assertEqual(after, dict(before, prompt=after["prompt"]))
            arm = before["arm"]
            if arm == "question" or arm.startswith("flat"):
                self.assertEqual(after["prompt"], before["prompt"])
                continue
            payload = json.loads(before["prompt"])
            if arm.startswith("neutral"):
                del payload["padding"]
            ids = sorted(card["id"] for card in payload["cards"])
            complete = [dict(head=h, requires=ids[:i])
                        for i, h in enumerate(ids[1:] + ["target"], 1)]
            budget = len(compact(dict(payload, edges=complete, padding="")))
            size = budget - len(compact(dict(payload, padding="")))
            self.assertGreaterEqual(size, 0)
            self.assertEqual(after["prompt"].encode(), compact(dict(payload, padding="." * size)))

    def test_only_edges_change(self):
        packet = fixture()
        graph = packet["rows"][0]["prompts"]["structured"]
        graph["edges"].append(dict(head="C02", requires=["C01"]))
        updated = m.assign(packet, expected_digest=old.digest(packet))

        def prompts(slots):
            return {s["arm"]: s["prompt"] for s in slots.values() if s["core_id"] == "A"}

        before, after = prompts(self.slots), prompts(updated)
        for suffix in ("", "_reverse"):
            self.assertEqual(before["neutral" + suffix], after["neutral" + suffix])
            arm = "structured" + suffix
            self.assertNotEqual(before[arm], after[arm])
            self.assertEqual(len(before[arm].encode()), len(after[arm].encode()))
            self.assertEqual(json.loads(after[arm])["padding"], "")

    def test_reject_changed_input_and_layout(self):
        with self.assertRaises(ValueError):
            m.assign(self.packet, expected_digest=old.digest("unrelated"))
        for arm in ("flat", "structured"):
            packet = fixture()
            packet["rows"][0]["prompts"][arm]["padding"] = "."
            with self.assertRaises(ValueError):
                m.assign(packet, expected_digest=old.digest(packet))

    def test_synthetic_audit_and_stale_order(self):
        with patch.object(old, "project_course", return_value=self.packet), \
                patch.object(old, "PROJECTION", self.seal), \
                patch.object(old, "SCHEDULE", old.digest(list(self.original))), \
                patch.object(m, "SCHEDULE", old.digest(list(self.slots))):
            report = m.audit()
            self.assertEqual((report["matched_cores"], report["excluded_cores"]), (5, 1))
            self.assertEqual(report["pairs"], 9)
            self.assertEqual(report["by_split"]["dev"]["unique_only_with_length"], 3)
            with patch.object(m, "SCHEDULE", old.digest(list(reversed(self.slots)))):
                with self.assertRaises(ValueError):
                    m.tally(self.packet, [], expected_digest=self.seal)

    def test_paired_tally_and_rejected_verdicts(self):
        def reviews(slots):
            return [dict(id=k, target=True, derivation=i % 2 == 0, closure=i % 3 != 0)
                    for i, k in enumerate(slots) if i % 5]

        new, prior = reviews(self.slots), reviews(self.original)
        self.assertEqual(m.tally(self.packet, new, expected_digest=self.seal),
                         old.tally(self.packet, prior, expected_digest=self.seal))
        for rows in ([prior[0]], [new[0], new[0]], [dict(new[0], closure=1)]):
            with self.assertRaises(ValueError):
                m.tally(self.packet, rows, expected_digest=self.seal)


if __name__ == "__main__":
    unittest.main()
