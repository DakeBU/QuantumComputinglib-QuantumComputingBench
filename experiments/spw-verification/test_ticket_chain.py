"""Compare integer suffix sampling against direct enumeration of bit strings."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F
from itertools import product
from math import lcm, prod
import unittest

from ticket_chain import Chain


class TicketChainTests(unittest.TestCase):
    def test_singleton_uses_two_zero_boundaries(self):
        # Only columns 0 and 2 are reachable. Column 7 still contributes to d.
        c = Chain([[F(1, 4), 3, F(3, 4), 11, 5, 8, 3, F(1, 3)]])
        self.assertEqual((c.n, c.total, c.denominator, c.tickets), (1, 1, 12, 12))
        self.assertIsInstance(c.total, F)
        self.assertIsInstance(c.weight(0), F)
        self.assertEqual([c.select(t) for t in range(12)], [0] * 3 + [1] * 9)
        self.assertEqual(c.expect([[-1, 10, 1, 10, 10, 10, 10, 10]]), F(1, 2))

    def test_wire_order_and_every_ticket(self):
        c = Chain([(F(1, 2), F(1, 3), F(2, 3), F(5, 4), 2, 4, 2, 1),
                   (1, 3, 2, 6, 4, 2, 8, 4)])
        self.assertEqual((c.total, c.tickets, c.denominator), (F(83, 6), 166, 12))
        expected = [0] * 6 + [2] * 8 + [1] * 32 + [3] * 120
        self.assertEqual([c.select(t) for t in range(166)], expected)
        self.assertEqual([c.interval(s) for s in (0, 2, 1, 3)],
                         [(0, 6), (6, 14), (14, 46), (46, 166)])

    def test_all_paths_and_signed_moments(self):
        for n in range(1, 10):
            tables = [[F(1 + (7 * i + 3 * j) % 13, 1 + (2 * i + 5 * j) % 9)
                       for j in range(8)] for i in range(n)]
            costs = [[(i + 1) * (2 * j - 7) for j in range(8)] for i in range(n)]
            c = Chain(tables)
            d = prod(lcm(*(x.denominator for x in row)) for row in tables)
            self.assertEqual(c.denominator, d)
            total = moment = 0
            for bits in product("01", repeat=n):
                padded = "0" + "".join(bits) + "0"
                columns = [int(padded[i:i + 3], 2) for i in range(n)]
                weight = prod(row[j] for row, j in zip(tables, columns))
                moment += weight * sum(row[j] for row, j in zip(costs, columns))
                mask = int("".join(reversed(bits)), 2)
                self.assertEqual(c.weight(mask), weight)
                start = total * d
                total += weight
                lo, hi = c.interval(mask)
                self.assertEqual((lo, hi), (start, total * d))
                for ticket in (lo, (lo + hi) // 2, hi - 1):
                    self.assertEqual(c.select(ticket), mask)
            self.assertEqual(c.total, total)
            self.assertEqual(c.tickets, d * total)
            self.assertEqual(c.expect(costs), moment / total)

    def test_anisotropic_basis_counts(self):
        axes = "IZXYZIYX"
        factors = [dict(I=1, X=F(i + 2, 3), Y=F(5, i + 3), Z=F(11, 7))
                   for i in range(6)]
        c = Chain([[row[a] for a in axes] for row in factors])
        sums = dict.fromkeys("XYZ", 0)
        total = 0
        for word in product((0, 1), repeat=c.n):
            padded = (0,) + word + (0,)
            labels = ["IXZY"[bit + 2 * (padded[i] ^ padded[i + 2])]
                      for i, bit in enumerate(word)]
            weight = prod(row[a] for row, a in zip(factors, labels))
            total += weight
            for a in sums:
                sums[a] += weight * labels.count(a)
        self.assertEqual(c.total, total)
        for a in sums:
            costs = [[int(label == a) for label in axes]] * c.n
            self.assertEqual(c.expect(costs), sums[a] / total)

    def test_large_width_independent_marginals(self):
        n = 2048
        c = Chain([[F(1, 3), F(1, 3), F(1, 2), F(1, 2)] * 2] * n)
        self.assertEqual((c.denominator, c.tickets), (6**n, 5**n))
        self.assertEqual(c.interval(0), (0, 2**n))
        self.assertEqual(c.interval(2**n - 1), (5**n - 3**n, 5**n))
        self.assertEqual(c.expect([[0, 0, 1, 1] * 2] * n), F(3 * n, 5))
        t = c.tickets // 2
        lo, hi = c.interval(c.select(t))
        self.assertLessEqual(lo, t)
        self.assertLess(t, hi)

    def test_snapshot_and_domains(self):
        row = [1] * 8
        tables = [row, row]
        c = Chain(tables)
        row[0] = 9
        tables.clear()
        self.assertEqual((c.total, c.interval(0)), (4, (0, 1)))
        with self.assertRaises(FrozenInstanceError):
            c.tickets = 7
        for invalid in (None, [], [1], [[1] * 7], [[1] * 9]):
            with self.assertRaises(ValueError):
                Chain(invalid)
            with self.assertRaises(ValueError):
                c.expect(invalid)
        for x in (True, 0, -1, F(-1, 7), 1.0, "1"):
            with self.assertRaises(ValueError):
                Chain([[1] * 7 + [x]])
        for x in (False, F(1), 1.0, "1"):
            with self.assertRaises(ValueError):
                c.expect([row, [1] * 7 + [x]])
        with self.assertRaises(ValueError):
            c.expect([row])
        for method in (c.weight, c.interval, c.select):
            for x in (-1, 4, False, 1.0, F(1), None):
                with self.assertRaises(ValueError):
                    method(x)


if __name__ == "__main__":
    unittest.main()
