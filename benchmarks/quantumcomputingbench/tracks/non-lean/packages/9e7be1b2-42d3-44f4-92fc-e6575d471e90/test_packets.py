"""Question-only export, review integrity and independent mathematical witnesses."""
from copy import deepcopy
from itertools import product
import json
from math import isqrt
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_gradient import HERE, PIN
from packet_audit import export, read, verify


class BindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m, cls.rows, cls.counts = read(HERE, PIN)

    def test_disposition(self):
        self.assertEqual(set(self.rows), {"F1", "F2", "F3"})
        self.assertEqual(self.counts["new_cores_admitted"], 0)
        self.assertEqual(len(self.m["source_cards"]), 11)
        self.assertEqual(len(self.m["proposal_neighbors"]), 5)
        self.assertEqual(len(self.m["core_neighbors"]), 16)
        self.assertNotEqual(self.m["revision"]["old_key_digest"], self.m["reviewed_digests"]["author_key"])

    def test_tampering(self):
        for path, value in (
            (("admission",), "gold"),
            (("split",), "train"),
            (("proposed_contract", "question"), "changed"),
            (("step_nodes",), [[], []]),
            (("reference", "steps", 0, "criterion"), "changed"),
            (("review", "human_approval"), True),
            (("review", "reconstruction"), "changed"),
            (("review", "comparison", "reasoning"), "changed"),
            (("review", "source_checks", "scope"), "changed"),
        ):
            rows = deepcopy(self.rows)
            node = rows["F1"]
            for key in path[:-1]:
                node = node[key]
            node[path[-1]] = value
            with self.assertRaises(ValueError):
                verify(self.m, rows, HERE, PIN)
        changed = deepcopy(self.m)
        changed["source_cards"]["le"]["end_line"] += 1
        with self.assertRaises(ValueError):
            verify(changed, self.rows, HERE, PIN)

    def test_prompt_export(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp)/"respondent"
            export(dest, self.rows, PIN)
            self.assertEqual([p.name for p in dest.iterdir()], ["questions.jsonl"])
            items = [json.loads(x) for x in (dest/"questions.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len({r.pop("id") for r in items}), 3)
            for item, slot in zip(items, sorted(self.rows), strict=True):
                wanted = self.rows[slot]["proposed_contract"]
                self.assertEqual(item, {k: wanted[k] for k in ("assumptions", "conventions", "question")})
            with self.assertRaises(FileExistsError):
                export(dest, self.rows, PIN)


class WitnessTests(unittest.TestCase):
    def test_gaussian_pairs_and_extra_even_pair(self):
        for a, b, c, d in product(range(-4, 5), repeat=4):
            if (a+b) % 2 != 1 or (c+d) % 2 != 1:
                continue
            if (a-c) % 2:
                c, d = -d, c
            self.assertEqual((a-c) % 2, 0)
            self.assertEqual((b-d) % 2, 0)
            u, v = complex(a, b), complex(c, d)
            x, y = (u+v)/2j, (u-v)/2j
            self.assertEqual(2*(x*x.conjugate()+y*y.conjugate()), u*u.conjugate()+v*v.conjugate())
        u = 1+1j
        self.assertEqual(((u+u)/2j, (u-u)/2j), (1-1j, 0))

    def test_unphased_hadamard_obstruction(self):
        units = (1, 1j, -1, -1j)
        for a, b, p, q in product(units, repeat=4):
            # Check output times sqrt(2) to avoid rounding. A terminal unit
            # would have a purely real or purely imaginary scaled amplitude.
            x, y = p*(a+b)/(1+1j), q*(a-b)/(1+1j)
            if x == 0 or y == 0:
                self.assertTrue((x+y).real and (x+y).imag)

    def test_padding_optimality(self):
        # Minimum number of allowed squares by a separate unbounded coin recurrence.
        best = [0]
        for r in range(1, 4096):
            powers = [4**j for j in range(6) if 4**j <= r]
            best.append(1+min(best[r-p] for p in powers))
            self.assertEqual(best[r], sum((r//p) % 4 for p in powers))
        lo, hi = isqrt(128), 1+isqrt(127)
        a, b, c = isqrt(8), isqrt((16+lo)//4), isqrt((16-hi)//4)
        self.assertEqual((lo, hi, a, b, c), (11, 12, 2, 2, 1))
        self.assertEqual(best[16-a*a-b*b-c*c], 4)

    def test_oriented_path_and_two_bit_routing(self):
        for s in range(2, 7):
            for b in range(1, 1 << s):
                for a in range(b):
                    high = 1 << ((a ^ b).bit_length()-1)
                    path = [b]
                    for bit in range(s):
                        mask = 1 << bit
                        if mask < high and (a ^ b) & mask:
                            path.append(path[-1] ^ mask)
                    self.assertEqual(len(path), (a ^ b).bit_count())
                    self.assertTrue(all(x & high for x in path))
                    self.assertEqual(path[-1], a | high)
        pairs = [(1, 0), (0, 2), (2, 1), (0, 2), (1, 0)]
        self.assertEqual(sum(6*abs(x-y)-5 for x, y in pairs), 17)
