"""Public review controls and independent small mathematical witnesses."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
import json
from math import gcd, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_truncation import export, read, verify


class BindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m, cls.rows, cls.counts = read()

    def test_public_disposition(self):
        self.assertEqual(set(self.rows), {"T1", "T2", "T3", "T4"})
        self.assertEqual(self.counts["new_cores_admitted"], 0)
        self.assertEqual(len(self.m["source_cards"]), 9)
        self.assertEqual(len(self.m["proposal_neighbors"]), 9)
        self.assertEqual(self.m["revision"]["slot"], "T1")
        self.assertNotEqual(self.m["revision"]["old_question_digest"],
                            self.rows["T1"]["review"]["question_digest"])

    def test_manifest_and_packet_mutations(self):
        for k, v in (("dedup_review_required", False), ("split", "train"), ("admission", "gold"),
                     ("step_nodes", [[], []]), ("item_digest", "1"*64)):
            changed = deepcopy(self.rows)
            changed["T1"][k] = v
            with self.assertRaises(ValueError):
                verify(self.m, changed)
        for key in ("human_approval", "reconstruction", "comparison", "source_checks"):
            changed = deepcopy(self.rows)
            review = changed["T3"]["review"]
            if key == "comparison":
                review[key]["reasoning"] = "replacement"
            else:
                review[key] = True
            with self.assertRaises(ValueError):
                verify(self.m, changed)
        changed = deepcopy(self.rows)
        changed["T4"]["reference"]["steps"][0]["derivation"] += " edited"
        with self.assertRaises(ValueError):
            verify(self.m, changed)
        altered = deepcopy(self.m)
        altered["source_cards"]["gram"]["end_line"] += 1
        with self.assertRaises(ValueError):
            verify(altered, self.rows)

    def test_clean_question_export(self):
        with TemporaryDirectory() as tmp:
            target = Path(tmp)/"public"
            export(target, self.rows)
            self.assertEqual([f.name for f in target.iterdir()], ["questions.jsonl"])
            items = [json.loads(x) for x in (target/"questions.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len({q["id"] for q in items}), 4)
            for q, name in zip(items, sorted(self.rows), strict=True):
                self.assertEqual(set(q), {"id", "assumptions", "conventions", "question"})
                self.assertEqual(q["question"], self.rows[name]["proposed_contract"]["question"])
            with self.assertRaises(FileExistsError):
                export(target, self.rows)


def dot(u, v):
    return sum(a*b for a, b in zip(u, v, strict=True))


def project(u, line):
    return [dot(u, line)*v/dot(line, line) for v in line]


class WitnessTests(unittest.TestCase):
    def test_prefix_and_multiple_drops(self):
        # Nested subspaces of a three-bit word table. Check all increments.
        x = [F(i) for i in (1, 2, 0, -1, -2, 3, 1, 6)]
        y2 = [v if i % 2 == 0 else 0 for i, v in enumerate(x)]
        y1 = []
        for i in (0, 4):
            y1.extend(project(y2[i:i+4], [1, 0, -1, 0]))
        y0 = project(y1, [1, 0, -1, 0]*2)
        increments = [[b-a for a, b in zip(u, v)] for u, v in ((y0, y1), (y1, y2), (y2, x))]
        pieces = [y0, *increments]
        for i, a in enumerate(pieces):
            self.assertGreater(dot(a, a), 0)
            self.assertTrue(all(dot(a, b) == 0 for b in pieces[:i]))
        self.assertEqual(sum(dot(a, a) for a in pieces), dot(x, x))
        self.assertEqual([sum((b-y)**2 for b, y in zip(row, project(row, [1, 0])))
                          for row in ([F(0), 0], [F(0), 1])], [0, 1])

    def test_gauge_limits(self):
        a = F(1, 3)
        x = [1, 0, 0, a]
        previous = F(2)
        for k in (1, 2, 4, 16, 128):
            rows = ([F(1, k), 1], [F(-1, k), 1])
            self.assertNotEqual(rows[0][0]*rows[1][1], rows[1][0]*rows[0][1])
            outputs = [project(x[:2], q)+project(x[2:], q) for q in rows]
            mass = max(dot(y, y) for y in outputs)
            self.assertGreater(mass, a*a)
            self.assertLess(mass, previous)
            previous = mass
            self.assertEqual(mass-a*a, (1-a*a)/(1+k*k))
            for y in outputs:
                self.assertEqual(dot(x, y), dot(y, y))

    def test_attained_ball_bound(self):
        # Perturb a projection of (3,4) onto the first axis.
        for r in (0, 0.2, 0.6, 0.9):
            sine = min(r, 0.6)
            cosine = sqrt(1-sine*sine)
            z = [3*cosine*cosine, -3*cosine*sine]
            self.assertLessEqual((z[0]-3)**2+z[1]**2, (3*r)**2+1e-14)
            fidelity = dot([3, 4], z)**2/(25*dot(z, z))
            self.assertAlmostEqual(fidelity, max(0, 0.6*sqrt(1-r*r)-0.8*r)**2)
        self.assertGreater((4+1)**2, 4**2+1**2)

    def test_heights_and_original_mass(self):
        c = F(1)
        v = [c]
        for k in range(1, 9):
            rows = [v+[sign*c*x/16 for x in v] for sign in (1, -1)]
            self.assertEqual(dot(rows[0], rows[0]), dot(rows[1], rows[1]))
            v = rows[0]
            p, q = c.numerator, c.denominator
            c = dot(rows[1], v)/dot(v, v)
            self.assertEqual(c.denominator, 256*q*q + p*p)
            self.assertEqual(gcd(c.numerator, 16), 1)
            self.assertLessEqual(256**(2**k-1), c.denominator)
            self.assertLessEqual(c.denominator, 257**(2**k-1))
        for n in (2, 4, 8):
            values = [F((-1)**dot(w[:-1], w[1:]), 16**sum(w))
                      for w in product((0, 1), repeat=n)]
            self.assertEqual(dot(values, values), F(257, 256)**n)
