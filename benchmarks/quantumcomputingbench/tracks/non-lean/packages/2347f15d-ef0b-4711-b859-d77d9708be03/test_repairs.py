"""Adversarial packet checks and independent finite examples for the three proofs."""
from collections import Counter
from copy import deepcopy
from itertools import permutations, product
import json
from math import asin, ceil, pi, sin, sqrt
from pathlib import Path
import tempfile
import unittest

from check_repairs import check, export, read_cases


class IntakeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest, cls.cases = read_cases()

    def test_exact_inputs(self):
        check(self.manifest, self.cases)
        self.assertEqual(self.manifest["new_cores"], 0)
        self.assertEqual({num: len(p["rubric"]) for num, (_, p, _) in self.cases.items()},
                         {"203": 6, "305": 4, "309": 4})

    def test_reject_changes(self):
        for index, field, change in [(0, "split", "dev"), (1, "assumptions", []),
                                     (1, "question", "new question"), (1, "rubric", []),
                                     (2, "question_first", {}), (2, "human_approval", True)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                edited = deepcopy(self.cases)
                edited["203"][index][field] = change
                check(self.manifest, edited)

    def test_old_finding(self):
        stale = deepcopy(self.manifest)
        stale["cases"]["305"]["prior_withdrawal"]["finding_digest"] = "stale"
        with self.assertRaisesRegex(ValueError, "prior evidence"):
            check(stale, self.cases)

    def test_export(self):
        with tempfile.TemporaryDirectory() as root:
            dest = Path(root) / "output"
            export(dest, self.cases)
            tasks, solutions = [[json.loads(line) for line in (dest / p).read_text(encoding="utf8").splitlines()]
                                for p in ("questions.jsonl", "operator.jsonl")]
            self.assertEqual(len(tasks), len(solutions))
            self.assertEqual(len({t["id"] for t in tasks}), 3)
            for task, solution in zip(tasks, solutions):
                self.assertEqual(set(task), {"id", "question", "assumptions", "conventions"})
                self.assertEqual(task["id"], solution["id"])
                self.assertEqual(task["question"], solution["proposal"]["question"])
            with self.assertRaises(FileExistsError):
                export(dest, self.cases)


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


class Measurement(unittest.TestCase):
    def test_oblivious_plane(self):
        # Two labels and computational basis projectors. Each W block rotates
        # the ancilla with clean amplitude [label = system] / beta.
        basis = list(product(range(2), repeat=4))  # label, ancilla, system, flag
        selected = [a == 0 and f == 1 for _, a, _, f in basis]
        for beta in (1, 1.2, 2, 7, 50):
            p = 1/(2*beta**2)
            r = ceil(pi/(4*asin(sqrt(p)))-.5)
            flag = sin(pi/(4*r+2))/sqrt(p)

            def entry(i, a, j, f):
                clean = (i == j)/beta
                return ((sqrt(1-clean**2) if a else clean)
                        * (flag if f else sqrt(1-flag**2))/sqrt(2))

            # These two columns define the reflected subspace for every input.
            cols = [[entry(*b) if b[2] == k else 0 for b in basis] for k in range(2)]
            for i, j in product(range(2), repeat=2):
                self.assertAlmostEqual(dot(cols[i], cols[j]), float(i == j))
                self.assertAlmostEqual(dot(cols[i], [x*m for x, m in zip(cols[j], selected)]),
                                       p*flag**2*(i == j))
            for psi in ((1, 0), (0, 1), (.6, -.8)):
                y = [dot(psi, row) for row in zip(*cols)]
                for _ in range(r):
                    z = [-x if good else x for x, good in zip(y, selected)]
                    coeffs = [dot(v, z) for v in cols]
                    y = [2*dot(coeffs, row)-x for row, x in zip(zip(*cols), z)]
                for value, (label, a, j, f) in zip(y, basis):
                    self.assertAlmostEqual(value, psi[j] if label == j and not a and f else 0)

    def test_one_shot_and_rounding_boundaries(self):
        for p in (1., .999, .5, .25, .01, .00001):
            theta = asin(sqrt(p))
            r = ceil(pi/(4*theta)-.5)
            self.assertEqual(r == 0, p == 1)
            phi = pi/(4*r+2)
            self.assertLessEqual(sin(phi), sqrt(p)+1e-15)
            self.assertAlmostEqual(sin((2*r+1)*phi), 1.)
            self.assertLess(2*r+1, pi/(2*sqrt(p))+2)


class Symmetry(unittest.TestCase):
    def test_matrix_units(self):
        words = list(product(range(2), repeat=3))
        for perm in permutations(range(3)):
            def move(word):
                return tuple(word[perm.index(i)] for i in range(3))
            for a, b in product(words, repeat=2):
                for x in words:
                    restored = tuple(x[i] for i in perm)
                    conjugated = move(a) if restored == b else None
                    factors = tuple((a[i], b[i]) for i in map(perm.index, range(3)))
                    direct = (tuple(r for r, _ in factors)
                              if all(x[j] == c for j, (_, c) in enumerate(factors)) else None)
                    self.assertEqual(conjugated, direct)

    def test_diagonal_slices(self):
        # Restrict the infinite example to successive finite subspaces.
        for n in (2, 4, 9):
            slices = [[int(i == j) for i in range(n)] for j in range(n)]
            for i, j in product(range(n), repeat=2):
                self.assertEqual(dot(slices[i], slices[j]), int(i == j))

    def test_column_before_row(self):
        def apply(word, reverse=False):
            result = Counter()
            for row in permutations((0, 1, 2)):
                for col, sign in (((0, 1, 2, 3), 1), ((3, 1, 2, 0), -1)):
                    first, second = col, row+(3,)
                    if reverse:
                        first, second = second, first
                    result["".join(word[first[i]] for i in second)] += sign
            return {k: v for k, v in result.items() if v}

        self.assertEqual(apply("1211"), {})
        self.assertEqual(apply("1112"), {"1112": 6, "2111": -2, "1211": -2, "1121": -2})
        self.assertEqual(apply("1112", True), {"1112": 6, "2111": -6})
        for word in product("12", repeat=4):
            if max(Counter(word).values()) > 3:
                self.assertEqual(apply(word), {})
