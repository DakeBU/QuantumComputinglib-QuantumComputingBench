"""Small dense checks are independent of the rational tensor contractions."""
from fractions import Fraction as F
import math
import unittest

import numpy as np

from structured import Axis, Layout, numeric_circuit, round_angles
from test_structured import apply, direct, initial
from trace_certificate import certify, emit, _overlap_floor, _sqrt_ceil, _trig


class CertificateTests(unittest.TestCase):
    def setUp(self):
        self.small = Layout([Axis(2, 0, 1), Axis(1, 1, F(2, 5))], [0])

    def dense_error(self, layout, gates):
        actual = apply(initial(layout), gates)
        target = direct(layout)
        actual[:len(target)] -= target
        return np.linalg.norm(actual)

    def test_quantized_column_including_joins(self):
        layout = Layout([Axis(4, 2, 1), Axis(1, 1, F(1, 3)), Axis(3, 0, F(2, 5))], [0, 1])
        gates, sizes = emit(layout)
        self.assertEqual(gates, tuple(numeric_circuit(layout)))
        exact = certify(layout, gates, bits=64, stage_lengths=sizes)
        self.assertLess(exact.total, F(1, 10**12))
        for bits in (13, 20, 32):
            actual = round_angles(gates, bits)[0]
            bound = certify(layout, actual, bits=64, stage_lengths=sizes)
            self.assertLessEqual(self.dense_error(layout, actual), float(bound.total) + 1e-13)
            self.assertLess(bound.total, F(100, 1 << bits))

    def test_sign_and_dirty_work_are_charged(self):
        layout = Layout([Axis(1, 0, 1)])
        gates, _ = emit(layout)
        for wire, angle, minimum in ((0, 2*math.pi, 1.99), (1, math.pi, 1.41)):
            altered = (*gates, ("ry", angle, wire))
            bound = certify(layout, altered)
            self.assertGreater(bound.total, minimum)
            self.assertLessEqual(self.dense_error(layout, altered), float(bound.total)+1e-14)

    def test_wrong_angle_or_missing_preparation(self):
        gates, sizes = emit(self.small)
        for stream in (gates[-3:], gates[:-1]+(("ry", 1, gates[-1][-1]),)):
            bound = certify(self.small, stream)
            self.assertGreater(bound.total, F(1, 10))
            self.assertLessEqual(self.dense_error(self.small, stream), float(bound.total)+1e-13)
        self.assertGreater(certify(self.small, gates, stage_lengths=sizes).joins, 0)

    def test_work_only_boundaries(self):
        layout = Layout([Axis(1, 0, 1)]*2)
        gates, _ = emit(layout)
        # These cancel in sequence even if a valid partition puts them in separate stages.
        trace = gates[:1] + (("ry", 1, 2), ("ry", -1, 2)) + gates[1:]
        self.assertLess(certify(layout, trace).total, F(1, 10**12))
        self.assertGreater(certify(layout, trace, stage_lengths=(2, 2)).total, F(9, 10))
        with self.assertRaises(ValueError):
            certify(layout, trace, stage_lengths=(0, 4))

    def test_reject_nonsequential_or_malformed_inputs(self):
        layout = Layout([Axis(2, 0, 1)])
        for bad in ((("cx", 0, 1),), (("ry", 1, 0), ("ry", 0, 1)),
                    (("cx", 1, 1),), (("ry", float("nan"), 0),), (("ry", 9, 1),),
                    (("ry", 1, -1),), (("ry", 1, 5),), (("ry", float("inf"), 0),), (("z", 0, 0),)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                certify(layout, bad)
        gates, sizes = emit(self.small)
        with self.assertRaises(ValueError):
            certify(self.small, gates[:-1])
        with self.assertRaises(ValueError):
            certify(self.small, gates, stage_lengths=sizes[:-1])
        with self.assertRaises(ValueError):
            certify(layout, [("ry", 0, 1)]*4, bits=3)

    def test_directed_roots(self):
        for x in (F(0), F(1, 4), F(3, 7), F(2)):
            ceiling = _sqrt_ceil(x, 128)
            self.assertGreaterEqual(ceiling**2, x)
            self.assertTrue(ceiling == 0 or (ceiling-F(1, 128))**2 < x)
        for dot in (F(-2), F(-1, 5), F(0), F(1, 3), F(2)):
            lower = _overlap_floor(dot, F(3), 128)
            self.assertLessEqual(lower, float(dot)/math.sqrt(3))
            self.assertGreater(lower+F(1, 128), float(dot)/math.sqrt(3))

    def test_half_angle_endpoints(self):
        for angle in (-8, -1, 0, 1, 8):
            scale = 1 << 30
            c, s = _trig(F(angle), scale)
            self.assertLessEqual(abs(math.cos(angle/2)*scale-c), 1)
            self.assertLessEqual(abs(math.sin(angle/2)*scale-s), 1)

    def test_equal_angle_cache_keys(self):
        first = _trig(8, 1 << 80)
        _trig.cache_clear()
        self.assertEqual(first, _trig(F(8), 1 << 80))

    def test_large_register_without_statevector(self):
        layout = Layout([Axis(1, 0, 1)]*96, range(95))
        gates, sizes = emit(layout)
        self.assertLess(certify(layout, gates, stage_lengths=sizes).total, F(1, 10**11))
