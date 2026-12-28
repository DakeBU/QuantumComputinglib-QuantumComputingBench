"""Content binding, separation controls and independent finite checks of the references."""
from copy import deepcopy
from fractions import Fraction as F
import itertools
import json
from math import factorial
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import verify


class PacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.batch, cls.stats = verify.load()
        cls.manifest = verify.read_json(verify.HERE / "manifest.json")

    def test_graph_coverage_and_exposure(self):
        self.assertEqual(len(self.batch), 12)
        self.assertEqual(self.stats["new_cores_admitted"], 0)
        self.assertEqual(len({i["family"] for i in self.batch.values()}), 4)
        for f, split in zip("WHCM", ("train", "dev", "test_public", "test_public")):
            group = [i for slot, i in self.batch.items() if slot.startswith(f)]
            self.assertEqual(len(group), 3)
            self.assertEqual({i["split"] for i in group}, {split})
        self.assertEqual({n for i in self.batch.values() for n in i["source_nodes"]},
                         {c["node_id"] for c in self.manifest["source_cards"].values()})

    def test_reject_changes_including_forged_admission(self):
        for key, value in (("split", "test_public"), ("admission", "admitted"),
                           ("dedup_review_required", False), ("source_nodes", [])):
            items = deepcopy(self.batch)
            items["W1"][key] = value
            with self.assertRaises(ValueError):
                verify.verify_items(self.manifest, items)
        for key in ("question", "conventions", "assumptions"):
            items = deepcopy(self.batch)
            items["H3"]["proposed_contract"][key] = ""
            with self.assertRaises(ValueError):
                verify.verify_items(self.manifest, items)

    def test_reject_changed_key_and_review(self):
        for section in ("key", "review", "step", "omission"):
            items = deepcopy(self.batch)
            if section == "key":
                items["C2"]["reference"]["steps"][1]["criterion"] = "First column suffices."
            elif section == "review":
                items["M2"]["review"]["source_checks"] = items["M1"]["review"]["source_checks"]
            elif section == "step":
                items["M3"]["step_nodes"].reverse()
            else:
                del items["C1"]
            with self.assertRaises(ValueError):
                verify.verify_items(self.manifest, items)

    def test_separate_files_and_labels(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            verify.export(self.batch, out)
            seen = set()
            for folder in out.iterdir():
                def rows(name):
                    return [json.loads(line) for line in
                            (folder / name).read_text(encoding="utf-8").splitlines()]
                questions, keys = rows("questions.jsonl"), rows("operator.jsonl")
                self.assertEqual(len(questions), len(keys))
                for q, k in zip(questions, keys):
                    self.assertEqual(set(q), {"id", "assumptions", "question", "conventions"})
                    self.assertEqual(q["id"], k["id"])
                    self.assertNotIn(q["id"], seen)
                    seen.add(q["id"])
                    self.assertEqual(k["split"], folder.name)
                    self.assertEqual(self.batch[k["slot"]]["split"], folder.name)
                    self.assertFalse(any(x in str(q) for x in ("declaration:", "candidate:", "Lean")))
            self.assertEqual(len(seen), 12)
            with self.assertRaises(FileExistsError):
                verify.export(self.batch, out)


class WitnessTests(unittest.TestCase):
    def test_single_wire_mean_can_vanish(self):
        # Flat column signs at t=1, grouped by the low spectator bit.
        diag = (1, -1, 1, -1)
        self.assertEqual([s*s for s in diag], [1]*4)
        self.assertEqual([sum(diag[2*j:2*j+2]) for j in range(2)], [0, 0])
        self.assertEqual(diag[0] + diag[1], 0)

    def test_correlated_measurements_can_agree_on_all_pass(self):
        law = {bits: F(1, 8) + (F((-1)**(bits[1]+bits[2]), 16) if bits[0] else 0)
               for bits in itertools.product(range(2), repeat=3)}
        self.assertEqual(sum(law.values()), 1)
        self.assertGreater(min(law.values()), 0)
        for i in range(3):
            self.assertEqual(sum(p for bits, p in law.items() if bits[i]), F(1, 2))
        self.assertEqual(law[0, 0, 0], F(1, 2)**3)
        self.assertNotEqual(law[1, 0, 0], F(1, 2)**3)

    def test_exact_cubic_masses_and_conditional_ratios(self):
        def total(t):
            num = (t-1)*t*(2*t-1)*(3*t**4-6*t**3+3*t+1)
            self.assertEqual(num % 42, 0)
            return num // 42

        for n in range(1, 10):
            size = 1 << n
            values = [j**6 for j in range(size)]
            mass = F(sum(values), size**6)
            self.assertLessEqual(size / mass, 128)
            if n == 1:
                self.assertEqual(size / mass, 128)
            for r in range(n):
                length = size >> r
                for a in range(1 << r):
                    lo = a*length
                    m, hi = lo + length//2, lo + length
                    p = F(total(m)-total(lo), total(hi)-total(lo))
                    self.assertEqual(p, F(sum(values[lo:m]), sum(values[lo:hi])))
                    self.assertEqual(p == 0, a == 0 and length == 2)

    def test_return_rank_and_permutation_counts(self):
        # Count labeled completions independently by classifying the two unused
        # failure outputs and the two failure inputs that stay in failure.
        pairs = list(itertools.combinations(range(8), 2))
        self.assertEqual({8-len(set(a+b)) for a in pairs for b in pairs}, {4, 5, 6})
        count = len(pairs)**2 * factorial(6)**2 * factorial(2)
        self.assertEqual(count, 812851200)
        self.assertEqual((4**2 * factorial(3)**2)**2, 331776)

    def test_dilation_first_forbidden_return(self):
        for h in range(1, 14):
            image = {6: 0, 7: 1}
            for s in range(6):
                path = [s] + list(range(8+s*h, 8+(s+1)*h)) + [s+2]
                image.update(zip(path, path[1:]))
            self.assertEqual(set(image.values()), set(range(8+6*h)))
            positions = list(range(8))
            for j in range(1, h+2):
                positions = [image[i] for i in positions]
                clean = {i: v for i, v in enumerate(positions) if v < 8}
                expected = {6: 0, 7: 1} if j == 1 else {}
                if j == h+1:
                    expected = {s: s+2 for s in range(6)}
                self.assertEqual(clean, expected)


if __name__ == "__main__":
    unittest.main()
