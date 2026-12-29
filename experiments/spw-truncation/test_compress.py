"""Finite exact checks in physical word coordinates, without Gram recurrences."""
from dataclasses import replace
from fractions import Fraction as F
import random
import unittest

from compress import truncate


def dot(x, y):
    return sum((a*b for a, b in zip(x, y, strict=True)), F(0))


def extend(core, suffix, width):
    """Prepend one bit to every explicitly expanded suffix, including empty bonds."""
    return [tuple(dot(a[i], (s[w] for s in suffix)) for a in core for w in range(width))
            for i in range(len(core[0]))]


def expand(cores, suffix=((1,),), width=1):
    for core in reversed(cores):
        suffix = extend(core, suffix, width)
        width *= 2
    return suffix[0] if suffix else (0,) * width


def split_rows(rows, rank):
    return tuple(tuple(v[b*rank:(b+1)*rank] for v in rows) for b in (0, 1))


class TruncationTests(unittest.TestCase):
    def check_plan(self, dims, cores, *, cap=None, tolerance2=0):
        plan = truncate(dims, cores, cap=cap, tolerance2=tolerance2)
        n = len(cores)
        original = expand(cores)
        self.assertEqual(plan.mass, dot(original, original))
        self.assertEqual(tuple(map(len, plan.weights)), plan.dims)
        self.assertEqual(plan.weights[-1], (1,))
        for seq in (plan.rows, plan.pivots, plan.losses):
            self.assertEqual(len(seq), n)

        # Use full 2^(n-j) vectors for pivot selection. "projected" is indexed by
        # original bonds, "basis" by retained bonds.
        projected = basis = [(1,)]
        discarded = []
        for j in reversed(range(n)):
            width = 1 << (n-j-1)
            before = extend(cores[j], projected, width)
            residual = before[:]
            rank = plan.dims[j+1]
            for row in plan.rows[j]:
                self.assertEqual(len(row), 2*rank)
            basis = extend(split_rows(plan.rows[j], rank), basis, width)
            self.assertEqual(len(basis), plan.dims[j])
            pivots = []
            while residual and (j == 0 or cap is None or len(pivots) < cap):
                sizes = [dot(v, v) for v in residual]
                p = sizes.index(max(sizes))
                if sizes[p] <= (tolerance2 if j else 0):
                    break
                v = residual[p]
                self.assertLess(len(pivots), len(basis))
                self.assertEqual(basis[len(pivots)], v)
                pivots.append(p)
                for i, u in enumerate(residual):
                    scale = dot(u, v) / sizes[p]
                    residual[i] = tuple(a - scale*b for a, b in zip(u, v))
            self.assertEqual(tuple(pivots), plan.pivots[j])
            self.assertEqual(len(pivots), len(basis))
            self.assertEqual(plan.weights[j], tuple(dot(v, v) for v in basis))
            projected = [tuple(a-b for a, b in zip(u, v)) for u, v in zip(before, residual)]
            loss = expand(cores[:j], residual, 2*width)
            self.assertEqual(plan.losses[j], dot(loss, loss))
            for other in discarded:
                self.assertEqual(dot(other, loss), 0)
            discarded.append(loss)

        kept = basis[0] if basis else (0,) * (1 << n)
        self.assertEqual(plan.kept, dot(kept, kept))
        self.assertEqual(plan.mass, plan.kept + sum(plan.losses))
        for delta in discarded:
            self.assertEqual(dot(kept, delta), 0)
        self.assertEqual(original, tuple(map(sum, zip(kept, *discarded))))
        if not plan.kept:
            with self.assertRaises(ValueError):
                plan.rounded(3)
            with self.assertRaises(ValueError):
                _ = plan.infidelity
        else:
            self.assertEqual(plan.infidelity, 1 - dot(kept, original)**2 / (plan.mass * plan.kept))
        return plan

    def check_rounding(self, plan, cores, bits):
        rounded = plan.rounded(bits)
        vector = expand(rounded.cores)
        self.assertEqual(rounded.mass, dot(vector, vector))
        self.assertEqual(rounded.inner, dot(vector, expand(cores)))
        if rounded.mass:
            self.assertEqual(rounded.infidelity, 1 - rounded.inner**2 / (rounded.mass * plan.mass))
            self.assertTrue(rounded.within_distance2(4))
            self.assertEqual(rounded.within_distance2(2), rounded.inner >= 0)
        else:
            with self.assertRaises(ValueError):
                _ = rounded.infidelity
            with self.assertRaises(ValueError):
                rounded.within_distance2(4)
        self.assertEqual(len(rounded.cores), len(cores))
        defects = []
        for j, (a, b) in enumerate(rounded.cores):
            rows = [tuple(x) + tuple(y) for x, y in zip(a, b, strict=True)]
            defects.append(sum((dot(u, v) - int(i == k))**2
                               for i, u in enumerate(rows) for k, v in enumerate(rows)))
            for i, (row, raw) in enumerate(zip(rows, plan.rows[j], strict=True)):
                for k, (x, y) in enumerate(zip(row, raw, strict=True)):
                    # Test nearest rounding by squaring both half-grid boundaries.
                    # No numerical square root enters this test.
                    self.assertIsInstance(x, F)
                    scaled = x * (1 << bits)
                    self.assertEqual(scaled.denominator, 1)
                    self.assertGreaterEqual(x*y, 0)
                    w = plan.weights[j+1][k % plan.dims[j+1]]
                    square = F(4 * (y * (1 << bits))**2 * w, plan.weights[j][i])
                    m = abs(int(scaled))
                    low, high = max(0, 2*m-1)**2, (2*m+1)**2
                    self.assertLessEqual(low, square)
                    self.assertLessEqual(square, high)
                    if square in (low, high):
                        self.assertEqual(m % 2, 0)
        self.assertEqual(rounded.defects2, tuple(defects))
        return rounded

    def test_threshold_equality_and_correlated_prefixes(self):
        cores = (([[1, 2, 3]], [[0, 1, -1]]), ([[2], [0], [0]], [[0], [1], [1]]))
        for opts in (dict(cap=1), dict(tolerance2=1)):
            plan = self.check_plan((1, 3, 1), cores, **opts)
            # The two omitted rows give 2+3 on bit zero and 1-1 on bit one.
            self.assertEqual(plan.losses, (0, 25))
            self.assertEqual(plan.kept, 4)
        full = self.check_plan((1, 3, 1), cores, tolerance2=F(99, 100))
        self.assertEqual(full.pivots[1], (0, 1))
        self.assertEqual(full.mass, full.kept)

    def test_pivot_ties_after_later_row_selected_first(self):
        cores = (([[1, 2, 3]], [[1, 0, 0]]), ([[1], [-1], [0]], [[0], [0], [2]]))
        self.assertEqual(self.check_plan((1, 3, 1), cores).pivots[1], (2, 0))

    def test_pivot_just_above_threshold(self):
        larger = 1 + F(1, 1 << 90)
        cores = (([[1, 2]], [[3, 4]]), ([[1], [0]], [[0], [larger]]))
        plan = self.check_plan((1, 2, 1), cores, tolerance2=1)
        self.assertEqual(plan.pivots[1], (1,))
        self.assertEqual(plan.kept, 20 * larger**2)
        self.assertEqual(plan.losses, (0, 10))
        self.check_rounding(plan, cores, 100)

    def test_physical_suffix_weights_choose_the_pivot(self):
        cores = (([[1, 1]], [[0, -1]]), ([[1, 0], [0, 2]], [[0, 0], [0, 0]]),
                 ([[10], [0]], [[0], [1]]))
        plan = self.check_plan((1, 2, 2, 1), cores)
        self.assertEqual(plan.weights[1], (100, 4))
        self.assertEqual(plan.pivots[1], (0, 1))

    def test_empty_null_and_root_exception(self):
        empty = self.check_plan((1,), (), cap=0)
        self.check_rounding(empty, (), 0)
        single = (([[0]], [[-1]]),)
        root = self.check_plan((1, 1), single, cap=0, tolerance2=100)
        self.assertEqual(root.kept, 1)
        self.check_plan((1, 1), (([[0]], [[0]]),))
        cores = (([[0, 1]], [[0, 0]]), ([[10], [0]], [[0], [1]]))
        for cap in (0, 1):
            plan = self.check_plan((1, 2, 1), cores, cap=cap)
            self.assertEqual((plan.mass, plan.kept), (1, 0))

    def test_signed_half_grid_ties(self):
        # The four orthogonal suffixes have unit weight. The root's norm is 4.
        cores = (([[-3, 1, -1, 1]], [[1, 1, 1, -1]]),
                 ([[1, 0], [0, 1], [0, 0], [0, 0]], [[0, 0], [0, 0], [1, 0], [0, 1]]),
                 ([[1], [0]], [[0], [1]]))
        plan = self.check_plan((1, 4, 2, 1), cores)
        rounded = self.check_rounding(plan, cores, 1)
        self.assertEqual(tuple(rounded.cores[0][0][0]), (-1, 0, 0, 0))
        self.assertEqual(rounded.inner, 3)

    def test_coarse_rounding_can_erase_the_retained_vector(self):
        cores = (([[1, 1]], [[1, -1]]), ([[1], [0]], [[0], [1]]))
        plan = self.check_plan((1, 2, 1), cores)
        self.assertEqual(plan.kept, 4)
        rounded = self.check_rounding(plan, cores, 0)
        self.assertEqual((rounded.mass, rounded.inner), (0, 0))
        self.assertEqual(rounded.defects2, (1, 0))

    def test_signed_distance_at_exact_thresholds(self):
        # Source (4,3) + t(3,-4), rounded (1,1), both on first bit zero.
        # The overlap is (7-t)/(5 sqrt(2(1+t^2))) after normalization.
        for t, cosine in ((-1, F(4, 5)), (7, F(0)), (41, F(-17, 145))):
            with self.subTest(t=t):
                cores = (([[1, t]], [[0, 0]]), ([[4], [3]], [[3], [-4]]))
                plan = self.check_plan((1, 2, 1), cores, cap=1)
                rounded = self.check_rounding(plan, cores, 0)
                self.assertEqual(rounded.inner, 7-t)
                self.assertEqual(rounded.infidelity, 1 - cosine**2)
                distance2 = 2 - 2*cosine
                self.assertTrue(rounded.within_distance2(distance2))
                self.assertFalse(rounded.within_distance2(distance2 - F(1, 1 << 100)))
        exact = truncate((1, 1), (([[1]], [[0]]),)).rounded(0)
        self.assertTrue(exact.within_distance2(0))
        with self.assertRaises(ValueError):
            exact.within_distance2(-1)
        # Check the metric alone against the opposite target (-1, 0).
        opposite = replace(exact, inner=dot((-1, 0), expand(exact.cores)))
        self.assertEqual(opposite.infidelity, 0)
        self.assertTrue(opposite.within_distance2(4))
        self.assertFalse(opposite.within_distance2(4 - F(1, 1 << 100)))

    def test_seeded_rectangular_trains(self):
        rng = random.Random(2027)
        for dims in ((1, 0, 1), (1, 2, 0, 3, 1), (1, 3, 2, 1), (1, 2, 4, 3, 1)):
            def matrix(d, e):
                return [[F(rng.randint(-5, 5), rng.randint(1, 5)) for _ in range(e)]
                        for _ in range(d)]
            cores = [(matrix(d, e), matrix(d, e)) for d, e in zip(dims, dims[1:])]
            for cap, threshold in ((None, 0), (1, 0), (2, F(3, 7)), (None, 3)):
                with self.subTest(dims=dims, cap=cap, threshold=threshold):
                    plan = self.check_plan(dims, cores, cap=cap, tolerance2=threshold)
                    if plan.kept:
                        for bits in (0, 3, 75):
                            self.check_rounding(plan, cores, bits)

    def test_invalid_inputs(self):
        dims, cores = (1, 1), (([[1]], [[0]]),)
        for d, c in (((), ()), ((2, 1), cores), ((1, 0), cores), ((1, True), cores),
                     (dims, ()), (dims, (([[1]],),)), (dims, (([[1, 2]], [[0]]),)),
                     (dims, (([[1.0]], [[0]]),)), (dims, (([[True]], [[0]]),))):
            with self.subTest(dims=d, cores=c), self.assertRaises(ValueError):
                truncate(d, c)
        for bad in (-1, True, 0.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    truncate(dims, cores, cap=bad)
                with self.assertRaises(ValueError):
                    truncate(dims, cores, tolerance2=bad)
                with self.assertRaises(ValueError):
                    truncate(dims, cores).rounded(bad)


if __name__ == "__main__":
    unittest.main()
