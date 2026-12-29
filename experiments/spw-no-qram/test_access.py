"""Check the compiled maps on basis states and the physical gate ledger."""
import unittest
from random import Random

from access import compile_access
from shared import tally


def walk(state, ops):
    for gate in ops:
        if all(state >> w & 1 for w in gate[1:-1]):
            state ^= 1 << gate[-1]
    return state


class AccessTests(unittest.TestCase):
    def check(self, a, pairs):
        for controlled in (False, True):
            ops = a.logical(controlled=controlled)
            undo = a.logical(controlled=controlled, adjoint=True)
            self.assertEqual(undo, ops[::-1])
            tally(a.width, ops)
            for x, row, column in pairs:
                start = x + (row << a.n)
                shifted = column + (row << a.n)
                for bit in (0, 1):
                    before = start | (bit << a.flag)
                    after = (shifted if bit or not controlled else start) | (bit << a.flag)
                    self.assertEqual(walk(before, ops), after)
                    self.assertEqual(walk(after, undo), before)

    def test_all_small_odd_strides_biases_and_rows(self):
        for n in range(1, 4):
            size = 1 << n
            for m in range(1, size, 2):
                for b in range(size):
                    a = compile_access(n, n, affine=(m, b))
                    self.check(a, [(x, row, (m*x+b+row) % size)
                                   for x in range(size) for row in range(size)])

    def test_three_bit_witness_and_padded_domain(self):
        for method in ("ripple", "increment"):
            xor = [x ^ 3 for x in range(8)]
            for k in (3, 2):
                a = compile_access(3, k, offsets=xor[:1 << k], method=method)
                self.check(a, [(x, y, ((xor[x] if x < 1 << k else x)+y) % 8)
                               for x in range(8) for y in range(8)])
            a = compile_access(3, 2, offsets=[5, 3, 6, 2], method=method)
            self.check(a, [(x, y, (f+y) % 8)
                           for x, f in enumerate([5, 3, 6, 2, 4, 0, 1, 7])
                           for y in range(8)])

    def test_wide_without_enumeration(self):
        rng = Random(222)
        for n in (8, 19, 64):
            N = 1 << n
            m = rng.randrange(N) | 1
            b = rng.randrange(N)
            a = compile_access(n, n, affine=(m, b))
            values = (0, N-1, rng.randrange(N))
            self.assertLess(len(a.load), 7*n*n+18*n)
            self.check(a, [(x, y, (m*x+b+y) % N) for x in values for y in values])

    def test_resources_and_controls(self):
        for n in range(1, 9):
            p = compile_access(n, n, affine=((5 % (1 << n)), 1))
            base = p.cost("logical")["counts"]
            self.assertEqual(len(p.add), 1 if n == 1 else 6*n-4)
            self.assertEqual(tally(p.width, p.add)["counts"].get("ccx", 0), 2*(n-1))
            count = base.get("ccx", 0)
            ctrl = p.cost("logical", controlled=True)["counts"]
            self.assertEqual(ctrl["ccx"], base["cx"]+3*count)
            self.assertEqual(ctrl["cx"], base["x"])
            self.assertEqual(p.cost()["t_count"], 7*count)
            self.assertEqual(p.cost()["gates"], sum(base.values())+14*count)
            line = p.cost("line", adjoint=True)
            self.assertEqual(line["t_count"], p.cost()["t_count"])
            self.assertGreaterEqual(line["gates"], p.cost()["gates"])

    def test_tight_ripple_bound(self):
        for n in range(1, 12):
            u = (1 << n)-1
            a = compile_access(n, n, affine=(u, u))
            maximum = 4 if n == 1 else 6*n*n+15*n-10
            self.assertEqual(a.cost("logical")["gates"], maximum)
            if n <= 4:
                for m in range(1, 1 << n, 2):
                    for b in range(1 << n):
                        p = compile_access(n, n, affine=(m, b))
                        self.assertLessEqual(len(p.logical()), maximum)

    def test_invalid_or_aliased_inputs(self):
        for kwargs in ({}, dict(offsets=(1,), affine=(1, 0)), dict(affine=(0, 1)),
                       dict(offsets=(0, 1)), dict(affine=(3, True)), dict(affine=(5, 0)),
                       dict(affine=(1, 4)), dict(affine=(1, 0), method="opaque")):
            with self.assertRaises(ValueError):
                compile_access(2, 0, **kwargs)
        for n, k in ((0, 0), (2, 3), (2, True)):
            with self.assertRaises(ValueError):
                compile_access(n, k, offsets=(0,))
        source = [1, 2]
        p = compile_access(2, 1, offsets=source)
        source[0] = 3
        self.assertEqual(p.column(0, 1), 2)
        for call in (lambda: p.column(2, 0), lambda: p.column(0, 4),
                     lambda: p.logical(controlled=1), lambda: p.cost("opaque")):
            self.assertRaises(ValueError, call)


if __name__ == "__main__":
    unittest.main()
