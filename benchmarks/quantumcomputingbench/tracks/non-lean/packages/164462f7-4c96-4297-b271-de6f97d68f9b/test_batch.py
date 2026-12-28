"""Independent checks of packet integrity, finite rotation tables and suffix examples."""
from collections import defaultdict
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
import json
from math import cos, pi, sin, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_batch import export, read, verify


class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest, cls.rows, cls.counts = read()

    def test_disposition(self):
        self.assertEqual(set(self.rows), {"R1", "R2", "R3", "Y1", "Y2", "Y3"})
        self.assertEqual(self.counts["new_cores_admitted"], 0)
        self.assertEqual(len({n for r in self.rows.values() for n in r["source_nodes"]}), 16)
        self.assertEqual(sum(len(r["reference"]["steps"]) for r in self.rows.values()), 12)

    def test_reject_changed_fields(self):
        for k, value in (("split", "train"), ("admission", "accepted"), ("step_nodes", [[], []]),
                         ("item_digest", "0"*64), ("dedup_review_required", False)):
            rows = deepcopy(self.rows)
            rows["R2"][k] = value
            with self.subTest(k=k), self.assertRaises(ValueError):
                verify(self.manifest, rows)
        rows = deepcopy(self.rows)
        rows["Y3"]["review"]["comparison"]["reasoning"] = "unreviewed"
        with self.assertRaises(ValueError):
            verify(self.manifest, rows)

    def test_solver_exposure(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)/"evaluation"
            export(out, self.rows)
            prompts, keys = [[json.loads(line) for line in (out / name).read_text(encoding="utf8").splitlines()]
                             for name in ("questions.jsonl", "operator.jsonl")]
            self.assertEqual(len({p["id"] for p in prompts}), 6)
            self.assertEqual(len(prompts), len(keys))
            for task, key in zip(prompts, keys):
                self.assertEqual(set(task), {"id", "assumptions", "conventions", "question"})
                self.assertEqual(task["id"], key["id"])
                self.assertEqual(task["question"], self.rows[key["slot"]]["proposed_contract"]["question"])
            with self.assertRaises(FileExistsError):
                export(out, self.rows)


def bits(k):
    return list(product((0, 1), repeat=k))


def parity_error(wires, x, e):
    return sum(v*(-1)**sum(mask[i]*x[h] for i, h in enumerate(wires))
               for mask, v in e.items())


class ControlTests(unittest.TestCase):
    def test_reachable_contexts(self):
        self.assertEqual({"".join(map(str, (a, b, a))) for a, b in bits(2)},
                         {"000", "010", "101", "111"})
        for k in range(5):
            for s in range(k+1):
                for wires in product(range(s), repeat=k):
                    if len(set(wires)) == s:
                        addresses = {tuple(x[i] for i in wires) for x in bits(s)}
                        self.assertEqual(len(addresses), 2**s)

    def test_circle_minimax(self):
        def distance(a, b):
            return abs(complex(cos(a/2), sin(a/2))-complex(cos(b/2), sin(b/2)))
        for stop in range(-16, 17):
            angle = stop*pi/4
            best = min(max(distance(0, x*pi/8), distance(angle, x*pi/8)) for x in range(32))
            delta = abs((angle+2*pi) % (4*pi)-2*pi)
            self.assertAlmostEqual(best, 2*sin(delta/8))
        self.assertGreater(distance(0, 1.5*pi), distance(0, -pi/2))
        self.assertAlmostEqual(distance(0, 4*pi), 0)

    def test_parity_aliases_and_sharp_ratio(self):
        for wires in ((), (0,), (0, 1, 0), (2, 0, 1, 0, 2)):
            k, s = len(wires), len(set(wires))
            e = {mask: i+1 for i, mask in enumerate(bits(k))}
            groups = defaultdict(list)
            for mask in e:
                key = tuple(sum(mask[i] for i, h in enumerate(wires) if h == j) % 2 for j in range(s))
                groups[key].append(mask)
            ms = lambda errors: F(sum(parity_error(wires, x, errors)**2 for x in bits(s)), 2**s)
            self.assertEqual(ms(e), sum(sum(e[m] for m in group)**2 for group in groups.values()))
            flat = dict.fromkeys(e, 1)
            self.assertEqual(ms(flat), 2**(k-s)*len(flat))
            if k > s:
                a, b = next(iter(groups.values()))[:2]
                self.assertEqual(ms({a: 1, b: -1}), 0)

    def test_peak_budget(self):
        for budget in (0, .2, 1, 3, 10):
            amplitude = min(budget*sqrt(8), 2*pi)
            e = dict.fromkeys(bits(3), amplitude/8)
            self.assertLessEqual(sum(t*t for t in e.values()), budget**2+1e-14)
            peak = max(2*abs(sin(parity_error((0, 1, 0), x, e)/4)) for x in bits(2))
            self.assertAlmostEqual(peak, 2*sin(amplitude/4))


class BondTests(unittest.TestCase):
    def test_invisible_and_duplicate_columns(self):
        # Each pair lists C0 and C1 as columns, with a single terminal index.
        def output(slices, z):
            return tuple(sum(a*b for a, b in zip(col, z)) for col in slices)
        self.assertEqual(output(((1, 0), (0, 0)), (0, 1)), (0, 0))
        columns = ((1, 1), (0, 0))
        for z in ((0, 1), (1, 0)):
            self.assertEqual(output(columns, z), (1, 0))
        self.assertEqual(output(columns, (1, 1)), (2, 0))

    def test_mean_and_uniform_losses(self):
        # A=diag(2,1). The rank-one fits project outputs onto a chosen line.
        for t in range(65):
            c, s = cos(t*pi/128), sin(t*pi/128)
            residual = ((2*(1-c*c), -c*s), (-2*c*s, 1-s*s))
            a, b = (sum(x*x for x in col) for col in zip(*residual))
            self.assertAlmostEqual(.1*a+.9*b, .4+.5*c*c)
            # Residual has rank <= 1 so its squared spectral norm equals a+b.
            self.assertAlmostEqual(a+b, 1+3*s*s)

    def test_defect_endpoints(self):
        for eigenvalues in ((4, 4, 1), (4, 1, 0), (1, 1, 1)):
            top = eigenvalues[0]
            for scale2 in (top, top+1):
                defect = [1-F(x, scale2) for x in eigenvalues]
                self.assertTrue(all(x >= 0 for x in defect))
                self.assertEqual(sum(bool(x) for x in defect), len(defect)-eigenvalues.count(scale2))
                self.assertEqual(1-max(defect), F(eigenvalues[-1], scale2))
