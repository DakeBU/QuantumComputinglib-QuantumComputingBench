"""Exercise branch phases, communication layers, modular overlaps and Fourier shifts."""
from copy import deepcopy
from fractions import Fraction as F
from functools import reduce
from itertools import product
from math import gcd
import json
from operator import xor
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_diagonal import HERE, PIN
from packet_audit import digest, export, prompts, read, verify


class IntakeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest, cls.rows, cls.summary = read(HERE, PIN)

    def test_review_boundary(self):
        self.assertEqual(set(self.rows), {"D1", "D2", "D3"})
        self.assertEqual(self.summary["new_cores_admitted"], 0)
        self.assertEqual(len(self.manifest["source_cards"]), 10)
        self.assertEqual(len(self.manifest["core_neighbors"]), 11)
        self.assertEqual(len(self.manifest["proposal_neighbors"]), 12)
        self.assertNotEqual(digest(prompts(self.rows)), self.manifest["revision"]["old_questions_digest"])
        self.assertNotEqual(self.manifest["reviewed_digests"]["author_key"],
                            self.manifest["revision"]["old_key_digest"])

    def test_reject_changed_scope_and_content(self):
        for slot, path in (("D1", ("proposed_contract", "question")),
                           ("D1", ("reference", "steps", 1, "criterion")),
                           ("D2", ("review", "reconstruction")),
                           ("D2", ("split",)), ("D3", ("review", "comparison", "reasoning")),
                           ("D3", ("step_nodes", 0))):
            rows = deepcopy(self.rows)
            obj = rows[slot]
            for part in path[:-1]:
                obj = obj[part]
            obj[path[-1]] = "replaced"
            with self.assertRaises(ValueError):
                verify(self.manifest, rows, HERE, PIN)

    def test_no_solution_in_export(self):
        with TemporaryDirectory() as tmp:
            target = Path(tmp)/"blind"
            export(target, self.rows, PIN)
            self.assertEqual(list(target.iterdir()), [target/"questions.jsonl"])
            questions = [json.loads(s) for s in (target/"questions.jsonl").read_text().splitlines()]
            self.assertEqual(len({q.pop("id") for q in questions}), 3)
            for slot, question in zip(sorted(self.rows), questions, strict=True):
                self.assertEqual(question, {k: self.rows[slot]["proposed_contract"][k]
                                            for k in ("question", "conventions", "assumptions")})
            with self.assertRaises(FileExistsError):
                export(target, self.rows, PIN)


class MathematicsTests(unittest.TestCase):
    def test_two_measurement_gaps(self):
        # For a two-by-two zero-diagonal Hermitian difference, the squared
        # positive eigenvalue is the squared modulus of the off-diagonal.
        self.assertEqual(4*F(3, 4)*F(1, 4), F(3, 4))
        for size in range(1, 10):
            gap2 = [2*F(3, 16)*F(a-b, size)**2
                    for a in range(size+1) for b in range(size+1-a)]
            self.assertEqual(max(gap2), F(3, 8))
        # An input with s=3/5 gives exactly the same accepted component.
        col = (4/5, 3j/5)
        good = (-1j*col[1], col[0])
        bad = (-1j*col[1], -1j*col[0])
        self.assertEqual(good[0], bad[0])
        self.assertNotEqual(good[1], bad[1])

    def test_broadcast_and_reversed_transpose(self):
        for lanes in range(1, 34):
            rounds = [[(i, i+b) for i in range(min(b, lanes-b))]
                      for b in (1 << t for t in range((lanes-1).bit_length()))]
            self.assertEqual(sum(map(len, rounds)), lanes-1)
            for layer in rounds:
                self.assertEqual(len({w for pair in layer for w in pair}), 2*len(layer))
            keys = [1]+[0]*(lanes-1)
            words = [1 << j for j in range(lanes)]
            for layer in rounds:
                for i, j in layer:
                    keys[j] ^= keys[i]
            for layer in reversed(rounds):
                for i, j in layer:
                    words[i] ^= words[j]
            self.assertEqual(keys, [1]*lanes)
            self.assertEqual(words[0], (1 << lanes)-1)
            for layer in rounds:
                for i, j in layer:
                    words[i] ^= words[j]
            self.assertEqual(words, [1 << j for j in range(lanes)])

    def test_overlapping_words(self):
        for m in range(1, 5):
            modulus = 1 << m
            failed = False
            for words in product(range(modulus), repeat=3):
                counts = [sum((w >> j) & 1 for w in words) for j in range(m)]
                discarded = sum((v//2) << (j+1) for j, v in enumerate(counts))
                aggregate = reduce(xor, words)
                self.assertEqual(sum(words)-aggregate, discarded)
                self.assertEqual(aggregate == sum(words) % modulus, discarded % modulus == 0)
                failed |= bool(discarded % modulus)
            self.assertEqual(failed, m > 1)
        self.assertEqual((2 ^ 2), (2+2) % 4)

    def test_shift_orders_and_extremizers(self):
        for m in range(2, 9):
            size = 1 << m
            for k in range(size):
                residues = {r*k % size for r in range(size) if r != 1}
                if size//gcd(k, size) <= 2:
                    self.assertTrue(residues <= {0, size//2})
                elif k < size//2:
                    self.assertIn(3*size//4, residues)
                else:
                    self.assertIn(size//4, residues)

    def test_full_signal_but_zero_clean_amplitude(self):
        # Unnormalized sum of Fourier modes one and three on four words.
        g = (1, 0, -1, 0)
        forward = (g[-1], *g[:-1])
        backward = (*g[1:], g[0])
        self.assertEqual(tuple(-x for x in backward), forward)
        self.assertEqual(sum(x*y for x, y in zip(g, forward)), 0)
        self.assertEqual(sum(x*x for x in forward), sum(x*x for x in g))


if __name__ == "__main__":
    unittest.main()
