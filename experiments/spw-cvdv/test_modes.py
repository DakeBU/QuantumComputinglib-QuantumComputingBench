"""Independent checks of the shared pulse, including the exterior cells."""
import math
import unittest

import numpy as np
from numpy.testing import assert_allclose

from modes import chips, evaluate, pulse


def integrals(cells):
    """Recover each cubic from point values and integrate in a power basis."""
    t = np.linspace(0, 1, 4)
    vandermonde = np.vander(t, 4, increasing=True)

    def norm2(coeff):
        n = np.arange(coeff.shape[1])
        gram = 1 / (1 + n + n[:, None])
        return np.vdot(coeff, coeff @ gram).real

    mass = kinetic = 0
    for start, width in ((0, .25), (.25, .5), (.75, .25)):
        y = evaluate(cells, start+width*t)
        coeff = np.linalg.solve(vandermonde, y.T).T
        mass += width*norm2(coeff)
        kinetic += norm2(coeff[:, 1:]*[1, 2, 3])/width
    return mass, kinetic


class ModeTests(unittest.TestCase):
    def test_signed_interpolant(self):
        grid = np.linspace(0, 1, 21)
        s = 2*grid-1
        a = (3*math.sqrt(21)-7)/2
        right = (1+s)/2 + a*s*(1-s*s)/4
        rng = np.random.default_rng(20261229)
        for n in (2, 4, 16, 128):
            v = rng.normal(size=n) + 1j*rng.normal(size=n)
            v /= np.linalg.norm(v)
            endpoints = np.pad(v, (1, 1))[:, None]
            expected = endpoints[:-1]*(1-right) + endpoints[1:]*right
            result = pulse(chips(v))
            assert_allclose(evaluate(result, grid), expected, atol=1e-14, rtol=0)
            assert_allclose(pulse(result), chips(v), atol=1e-14, rtol=0)

    def test_energy_and_continuity_during_pulse(self):
        v = np.array([1j, 1, -2, 3+4j])/math.sqrt(31)
        a = (3*math.sqrt(21)-7)/2
        final = (1+a*a/5) * np.linalg.norm(np.diff(np.pad(v, (1, 1))))**2
        for angle in np.linspace(0, math.pi, 13):
            result = pulse(chips(v), angle)
            left, right = evaluate(result, 0), evaluate(result, 1)
            assert_allclose(left[1:], right[:-1], atol=1e-14, rtol=0)
            assert_allclose([left[0], right[-1]], 0, atol=1e-14)
            mass, kinetic = integrals(result)
            self.assertAlmostEqual(mass, 1, places=12)
            self.assertAlmostEqual(kinetic, 48*math.cos(angle/2)**2
                                   + final*math.sin(angle/2)**2, places=11)

    def test_sequential_reflection_has_a_jump(self):
        rows = chips([1, 0])
        rows[0] = pulse(rows[:1])[0]
        jump = evaluate(rows, 0)[1] - evaluate(rows, 1)[0]
        self.assertAlmostEqual(jump, math.sqrt(6)-1)

    def test_even_reflection_alone_has_a_jump(self):
        # All cells fire together, but only their even components are reflected.
        rows = chips([1, 0, 0, 0])
        even = (rows + rows[:, [1, 0, 3, 2]])/2
        partial = pulse(even) + (rows-even)
        jump = evaluate(partial, 0)[2] - evaluate(partial, 1)[1]
        self.assertAlmostEqual(jump, (math.sqrt(6)-1)/2)

    def test_inverse_on_local_span(self):
        rng = np.random.default_rng(126)
        rows = rng.normal(size=(6, 4)) + 1j*rng.normal(size=(6, 4))
        shifted = pulse(rows, -.37)
        self.assertAlmostEqual(integrals(shifted)[0], integrals(rows)[0], places=11)
        assert_allclose(pulse(shifted, .37), rows, atol=1e-14, rtol=0)

    def test_domains(self):
        for v in ([], [0], [1, 2, 3], [[1, 2]], [np.inf, 0]):
            self.assertRaises(ValueError, chips, v)
        rows = chips([0, 1])
        for x in (-.1, 1.1, [[.5]], 1j, np.nan):
            self.assertRaises(ValueError, evaluate, rows, x)
        for x in (np.inf, 1j, [0]):
            self.assertRaises(ValueError, pulse, rows, x)
        self.assertRaises(ValueError, pulse, rows[:, :3])


if __name__ == "__main__":
    unittest.main()
