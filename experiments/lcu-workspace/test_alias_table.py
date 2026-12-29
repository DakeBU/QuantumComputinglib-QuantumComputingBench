"""Check exact address histograms, rounding and the binary coin partitions."""
from collections import Counter
from dataclasses import FrozenInstanceError
from fractions import Fraction
from itertools import product
import unittest

from alias_table import make_table, suffix_cubes


class TableTests(unittest.TestCase):
    def test_small_histograms(self):
        for r in (1, 2, 4):
            for weights in product(range(4), repeat=r):
                total = sum(weights)
                if not total:
                    continue
                for p in range(4):
                    with self.subTest(weights=weights, p=p):
                        table = make_table(weights, p)
                        self.assertEqual(1 << table.label_bits, r)
                        self.assertEqual(table.size, r * 2**p)
                        histogram = Counter(map(table.sample, range(table.size)))
                        self.assertEqual(tuple(histogram[j] for j in range(r)), table.counts)
                        # Independently award each spare address to the largest deficit.
                        target = [Fraction(w * table.size, total) for w in weights]
                        counts = [int(x) for x in target]
                        for _ in range(table.size - sum(counts)):
                            winner = max(range(r), key=lambda j: target[j] - counts[j])
                            counts[winner] += 1
                        self.assertEqual(table.counts, tuple(counts))
                        self.assertTrue(all(0 <= k <= 2**p for k in table.keep))
                        self.assertTrue(all(0 <= a < r for a in table.alias))
                        errors = [abs(Fraction(c, table.size) - Fraction(w, total))
                                  for c, w in zip(table.counts, weights)]
                        self.assertIsInstance(table.error_l1, Fraction)
                        self.assertEqual(table.error_l1, sum(errors))
                        self.assertLess(max(errors), Fraction(1, table.size))

    def test_exact_remainders_and_ties(self):
        self.assertEqual(make_table([0, 1, 1, 1], 0).counts, (0, 2, 1, 1))
        self.assertEqual(make_table([1, 3], 0).counts, (1, 1))
        # Quotas differ from a half-integer by less than float precision.
        n = 1 << 1024
        self.assertEqual(make_table([n, 3*n + 1], 0).counts, (0, 2))
        table = make_table([2, 3, 4, 5], 1)
        self.assertEqual(table.counts, (1, 2, 2, 3))
        self.assertEqual(table.error_l1, Fraction(3, 28))

    def test_row_low_coin_high_and_strict_threshold(self):
        table = make_table([3, 1], 2)
        self.assertEqual(table.keep, (4, 2))
        self.assertEqual(table.alias, (0, 0))
        self.assertEqual([table.sample(a) for a in range(8)], [0, 1, 0, 1, 0, 0, 0, 0])
        self.assertEqual(table.error_l1, 0)

    def test_immutable_snapshot_and_repeatability(self):
        weights = [0, 1, 6, 4]
        table = make_table(weights, 3)
        self.assertEqual(table, make_table(tuple(weights), 3))
        weights[0] = 5
        self.assertEqual(table.weights, (0, 1, 6, 4))
        for values in (table.weights, table.counts, table.keep, table.alias):
            self.assertIsInstance(values, tuple)
        with self.assertRaises(FrozenInstanceError):
            table.coin_bits = 0

    def test_large_precision_by_bucket_mass(self):
        p = 4096
        capacity = 1 << p
        table = make_table([0, 1, 2, 7], p)
        self.assertEqual(table.size, 4 * capacity)
        histogram = list(table.keep)
        for j, (keep, alias) in enumerate(zip(table.keep, table.alias)):
            histogram[alias] += capacity - keep
            if keep:
                self.assertEqual(table.sample(j + 4*(keep - 1)), j)
            if keep < capacity:
                self.assertEqual(table.sample(j + 4*keep), alias)
        self.assertEqual(tuple(histogram), table.counts)
        self.assertEqual(table.counts[0], 0)
        self.assertLess(table.error_l1, Fraction(1, capacity))
        self.assertEqual(make_table([1], p).sample(capacity - 1), 0)

    def test_invalid_tables_and_addresses(self):
        for weights in ([], [0], [1, 2, 3], [1, -1], [1, True], [1.0], None, {1, 2}):
            with self.assertRaises(ValueError):
                make_table(weights, 0)
        table = make_table([1, 1], 1)
        for value in (-1, False, 1.0, None, "1"):
            with self.assertRaises(ValueError):
                make_table([1], value)
            with self.assertRaises(ValueError):
                table.sample(value)
        for address in (table.size, table.size + 1):
            with self.assertRaises(ValueError):
                table.sample(address)


class SuffixTests(unittest.TestCase):
    def test_exhaustive_aligned_partitions(self):
        self.assertEqual(suffix_cubes(5, 4), ((5, 0), (6, 1), (8, 3)))
        for p in range(11):
            for start in range((1 << p) + 1):
                cubes = suffix_cubes(start, p)
                self.assertEqual(len(cubes), ((1 << p) - start).bit_count())
                cursor = start
                for base, k in cubes:
                    self.assertEqual(base, cursor)
                    self.assertTrue(0 <= k <= p)
                    self.assertEqual(base % (1 << k), 0)
                    cursor += 1 << k
                self.assertEqual(cursor, 1 << p)

    def test_endpoints_and_large_register(self):
        for p in (0, 1, 4096):
            self.assertEqual(suffix_cubes(0, p), ((0, p),))
            self.assertEqual(suffix_cubes(1 << p, p), ())
            self.assertEqual(suffix_cubes((1 << p) - 1, p), (((1 << p) - 1, 0),))
        self.assertEqual(len(suffix_cubes(1, 4096)), 4096)

    def test_invalid_range(self):
        for value in (-1, True, 1.0, "1", None):
            with self.assertRaises(ValueError):
                suffix_cubes(value, 2)
            with self.assertRaises(ValueError):
                suffix_cubes(0, value)
        with self.assertRaises(ValueError):
            suffix_cubes(5, 2)


if __name__ == "__main__":
    unittest.main()
