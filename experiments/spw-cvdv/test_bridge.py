import math
import unittest
from fractions import Fraction as F

import numpy as np

from address import erase, ramps, translations
from bridge import Axis, Faults, bound, derivative_squared, emitted
from modes import chips, evaluate, pulse


class ConverterTests(unittest.TestCase):
    def test_ideal_address_and_guard(self):
        for width in range(1, 7):
            n = 1 << width
            counts = bound(Axis(width, 0, 1), 64).resources
            self.assertEqual(len(list(ramps(width))), counts.ramps)
            self.assertEqual(len(list(translations(width))), counts.shifts)
            self.assertEqual(counts.mode_phases, 2*(n+1))
            for j in range(n):
                center = sum(step for bit, step in translations(width)
                             if bit is None or j >> bit & 1)
                self.assertEqual(center, j-n//2)
                for sign in (-1, 0, 1):
                    bits = erase(width, j, j+F(sign, 4), offset=-F(sign, 8))
                    self.assertEqual(bits, ((1, 0),)*width)

    def test_ramp_phase(self):
        bit, = erase(1, 1, F(1, 2))
        np.testing.assert_allclose(bit, [.5-.5j, .5+.5j])
        self.assertEqual(erase(1, 1, F(3, 4), offset=F(3, 8)), ((0, 1),))
        for args in ((1, -1, 0), (1, 2, 0), (True, 0, 0), (1, 0, .5)):
            self.assertRaises(ValueError, erase, *args)

    def test_norm_energy_and_tail(self):
        # Piecewise-linear splice at k=0. Integrate the wavefunction on
        # subintervals split also at -1, avoiding the kink in the target.
        eta = math.exp(-1)
        fnorm = math.sqrt((1+eta**2)/2 + (1+eta+eta**2)/3)

        def f(x):
            return np.where((x < -1) | (x > 0), np.exp(-np.abs(x)), 1+(1-eta)*x)

        z, w = np.polynomial.legendre.leggauss(15)
        for m, length in ((1, F(1, 3)), (4, 1), (9, 2), (11, 3)):
            c = bound(Axis(m, 0, length), 4096)
            r, n = math.pi*float(length), 1 << m
            h = 2*r/n
            x = -r + h*np.arange(n)
            v = f(x)
            v /= np.linalg.norm(v)
            cells = pulse(chips(v))
            nodes = np.arange(-1, n+1)*h-r
            cuts = np.unique(np.r_[nodes, -1.])
            width = np.diff(cuts)
            row = np.searchsorted(nodes, cuts[:-1], side="right")-1
            # Cubic recovery at four nodes, then evaluate the actual output.
            t = np.linspace(0, 1, 4)
            poly = np.linalg.solve(np.vander(t, 4), evaluate(cells, t).T).T[row]
            q = cuts[:-1, None] + width[:, None]*(z+1)/2
            u = (q-nodes[row, None])/h
            a, b, d, e = (x[:, None] for x in poly.T)
            out = (((a*u+b)*u+d)*u+e)/math.sqrt(h)
            deriv = ((3*a*u+2*b)*u+d)/h**1.5
            weight = width[:, None]*w/2
            distance2 = np.sum(weight*abs(out-f(q)/fnorm)**2)
            distance2 += (math.exp(-2*r)+math.exp(-2*(r+h)))/(2*fnorm**2)
            self.assertLess(math.sqrt(distance2), float(c.normalized))
            self.assertLess(np.sum(weight*abs(q*out)**2), float(c.position_squared))
            self.assertLess(np.sum(weight*abs(deriv)**2), float(c.momentum_squared))
            self.assertAlmostEqual(np.sum(weight*abs(out)**2), 1, places=11)
            self.assertGreaterEqual(float(c.raw_tail), math.exp(-r)*math.sqrt(h/math.tanh(h)))

    def test_edge_energy_obstruction(self):
        # The omitted right endpoint alone costs K f(R-h)^2/(h² sum f_j²).
        sequence = []
        for m in (5, 8, 11):
            h = 2*math.pi/(1 << m)
            x = np.arange(-(1 << (m-1)), 1 << (m-1))*h
            v = np.where((x < -1) | (x > 0), np.exp(-np.abs(x)),
                         1+(1-math.exp(-1))*x)
            sequence.append(v[-1]**2/(h*h*(v @ v)))
            self.assertGreater(float(bound(Axis(m, 0, 1), 64).raw_tail), math.exp(-math.pi))
        self.assertGreater(sequence[-1], 20*sequence[0])

    def test_exact_envelope_and_refinement(self):
        self.assertEqual(derivative_squared(0), 1)
        self.assertEqual(derivative_squared(1), F(182, 135))
        for m in (6, 12, 24, 48, 96):
            c = bound(Axis(m, 2, F(m, 4)), 1 << 20, bits=2*m)
            self.assertLess(c.total, F(2*m, 1 << m))
            self.assertLess(c.mean_number, 14)
            self.assertEqual(c.resources.exact_real_gate_cap, 48000*m)
            self.assertIsNone(c.resources.trace_gates)
            self.assertIsInstance(c.total, F)

    def test_nonzero_faults_and_cutoff(self):
        a = Axis(8, 2, 1)
        r = bound(a, 4096).resources
        errors = Faults(threshold_offset=r.step_lower/8, log_scale=F(1, 100),
                        per_shift=F(1, 10**7), chip=F(1, 1000),
                        per_ramp=F(1, 10**6), per_interval=F(1, 10000))
        c = bound(a, 4096, errors)
        expected = (.001 + math.sqrt(.75)*.01 + math.sqrt(48)*9e-7/float(r.step_lower)
                    + r.ramps*1e-6 + .0001)
        self.assertAlmostEqual(float(c.conversion), expected, places=14)
        slip = bound(a, 4096, Faults(threshold_offset=3*r.step_lower/16))
        self.assertEqual(slip.conversion, F(1, 4))
        success, distance = c.project()
        self.assertTrue(0 < success < 1 and distance > c.total)
        self.assertRaises(ValueError, bound(a, 1).project)
        self.assertRaises(ValueError, bound(a, 4096, Faults(chip=1)).project)

    def test_emitted_and_wrong_column(self):
        a = Axis(4, 0, 1)
        gates, c = emitted(a, 65536)
        self.assertEqual(c.resources.trace_gates, len(gates))
        self.assertLess(c.dv_column, F(1, 10**9))
        bad = bound(a, 65536, gates=())
        self.assertEqual(bad.resources.trace_gates, 0)
        self.assertGreater(bad.dv_column, 1)
        self.assertRaises(ValueError, bound, a, 65536, gates=[("cx", 0, 1)])

    def test_domains(self):
        for value in (-1, .01, True, np.int64(1), float("nan")):
            self.assertRaises(ValueError, Faults, per_shift=value)
        for k in (True, -1, F(1)):
            self.assertRaises(ValueError, derivative_squared, k)
        self.assertRaises(ValueError, bound, Axis(1, 0, F(1, 4)), 8192)
        for levels in (0, True, 1.1):
            self.assertRaises(ValueError, bound, Axis(2, 1, 1), levels)
        self.assertRaises(ValueError, bound, Axis(1, 0, 1), 8192, bits=7)


if __name__ == "__main__":
    unittest.main()
