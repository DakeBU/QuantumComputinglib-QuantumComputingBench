"""Independent small spectra and bounded-error schedules. No hardware sampler."""
from fractions import Fraction as F
from math import sqrt
import unittest

import numpy as np

from examples import sample
from filter_plan import Chain, _retries, _root, plan, projector_inputs, promises


def spin_model(chain, tilted):
    """Build H directly from bit flips and signs, independently of the selector."""
    size = 1 << chain.n
    h = np.zeros((size, size))
    trial = np.empty(size)
    for x in range(size):
        phase = (-1)**((x & (x >> 1)).bit_count())
        trial[x] = phase
        for j, (weight, field) in enumerate(zip(chain.weights, chain.fields)):
            bit = (x >> j) & 1
            left = j > 0 and (x >> (j-1)) & 1
            right = (x >> (j+1)) & 1
            active = j+1 < chain.n and not right
            mixing = float(weight+(chain.pairs[j] if active else 0))/2
            h[x, x] += mixing+float(field)*bit
            h[x ^ (1 << j), x] -= mixing*(-1)**(left+right)
            z = float(field)/np.hypot(float(weight), float(field)) if tilted else 0
            trial[x] *= sqrt((1+(-1)**bit*z)/2)
    return h, trial


class FilterTests(unittest.TestCase):
    def test_spectra_and_steps(self):
        for n in range(1, 7):
            for tilted in (True, False):
                for fields in ([F(1, 2)]*n, [F(1, 2)*(j % 2) for j in range(n)]):
                    chain = Chain([F(15, 16)]*n, [F(j+1, 8) for j in range(n-1)], fields)
                    result = plan(chain, F(1, 50), F(1, 10), tilted=tilted)
                    p = result.promise
                    h, v = spin_model(chain, tilted)
                    h -= np.eye(len(v))*float(p.shift)
                    e, vectors = np.linalg.eigh(h)
                    self.assertAlmostEqual(v @ h @ v, float(p.mean), places=12)
                    self.assertAlmostEqual(np.linalg.norm(h @ v - float(p.mean)*v)**2,
                                           float(p.variance), places=12)
                    self.assertGreaterEqual(e[0]+1e-12, float(p.lower))
                    self.assertLessEqual(e[0], float(p.threshold-p.gap/2)+1e-12)
                    self.assertGreaterEqual(e[1]+1e-12, float(p.threshold+p.gap/2))
                    prob = abs(vectors.T @ v)**2
                    self.assertGreaterEqual(prob[0]+1e-12, float(p.population))
                    self.assertTrue(0 < p.gamma and p.gamma**2 <= p.population)
                    accepted = prob*(1-e/float(p.alpha))**(2*result.steps)
                    self.assertGreaterEqual(accepted.sum()+1e-12, float(result.success))
                    self.assertLessEqual(1-accepted[0]/accepted.sum(), float(result.infidelity)+1e-12)

    def test_external_projector_inputs(self):
        eps = F(1, 100)
        for tilted in (True, False):
            c = sample(6)
            p = promises(c, tilted)
            inputs = projector_inputs(c, eps, tilted=tilted)
            self.assertEqual(inputs.threshold-2*inputs.alpha*inputs.half_window_scaled, p.mean)
            self.assertEqual(inputs.threshold+2*inputs.alpha*inputs.half_window_scaled, p.first)
            self.assertEqual(inputs.projector_ancillas, c.resources(True, tilted)["ancillas"]+3)
            self.assertEqual(inputs.amplitude_overlap, p.gamma)
            self.assertGreaterEqual(inputs.fidelity_amplitude**2, 1-eps)
            self.assertEqual(inputs.branch_probability, (p.gamma-inputs.sign_error/2)**2)
        self.assertRaises(ValueError, projector_inputs, c, 0)

    def test_shared_pair_covariance(self):
        p = promises(Chain([3]*3, [1]*2, [4]*3), tilted=True)
        self.assertEqual((p.mean, p.variance, p.population),
                         (F(9, 25), F(423, 1250), F(26912, 27335)))

    def test_extensive_and_degenerate_budget(self):
        # Nonzero pairs at every bond, but only the end spin has a field.
        chain = Chain([3]*5, [17]*4, [0, 0, 0, 0, 4])
        p = plan(chain, F(1, 10**6), F(1, 10**6), tilted=True)
        self.assertEqual((p.steps, p.success, p.infidelity, p.qubits), (0, 1, 0, 5))
        self.assertEqual((p.gate_cap, p.measured_bits), (9, 0))
        self.assertRaises(ValueError, promises, sample(16))
        self.assertGreater(promises(sample(16), True).gap, 0)
        self.assertRaises(ValueError, promises, sample(64), True)

    def test_growing_interacting_family(self):
        for k in (1, 3, 8, 16, 32):
            n = k*k
            chain = Chain([1]*n, [1]*(n-1), [F(4*k, 4*n-1)]*n)
            result = plan(chain, F(1, 100), F(1, 20), tilted=True, max_steps=8*n)
            self.assertGreater(result.promise.population, F(3, 4))
            self.assertGreater(result.promise.gap, F(3, 4))
            self.assertLess(result.promise.alpha, 2*n)
            self.assertLess(result.promise.mean, F(1, 4))
            self.assertGreater(result.success, F(1, 20))

    def test_actual_schedule(self):
        c = sample(8)
        for tilted in (True, False):
            r = plan(c, F(1, 100), F(1, 100), tilted=tilted)
            self.assertEqual(r.steps, 14 if tilted else 64)
            self.assertEqual(r.gate_cap, r.attempts*(len(c.trial(tilted))
                                                     + r.steps*len(c.block(tilted=tilted))))
            self.assertEqual(r.measured_bits, r.attempts*r.steps*(r.qubits-c.n))
            self.assertGreater(r.expected_gate_cap, 0)
            self.assertRaises(ValueError, plan, c, F(1, 100), F(1, 100),
                              tilted=tilted, max_steps=r.steps-1)

    def test_coherent_errors(self):
        c = sample(4)
        error = F(1, 1000)
        result = plan(c, F(1, 100), F(1, 20), tilted=True,
                      trial_error=error, block_error=error)
        self.assertEqual(result.perturbation, (result.steps+1)*error)
        h, v = spin_model(c, True)
        p = result.promise
        mat = np.eye(len(v))*(1+float(p.shift/p.alpha)) - h/float(p.alpha)
        ground = np.linalg.eigh(h)[1][:, 0]
        for sign in (-1, 1):
            angle = sign*float(error)
            rot = np.eye(len(v))
            rot[:2, :2] = [[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]]
            out = rot @ v
            for _ in range(result.steps):
                out = rot @ mat @ out
            self.assertGreaterEqual(out @ out, float(result.success))
            self.assertLessEqual(1-(ground @ out)**2/(out @ out), float(result.infidelity))
        self.assertRaises(ValueError, plan, c, F(1, 100), F(1, 20), block_error=1)

    def test_retries_and_rounding(self):
        for a in range(1, 26):
            x = F(a, 25)
            for b in (1, 8, 80):
                self.assertLessEqual(_root(x, 1 << b)**2, x)
                self.assertGreaterEqual(_root(x, 1 << b, up=True)**2, x)
            for delta in (F(9, 10), F(1, 2), F(1, 3), F(1, 64), F(1, 100000)):
                self.assertLessEqual((1-x)**_retries(x, delta), delta)
        self.assertEqual(_retries(F(1), F(1, 10**100)), 1)

    def test_invalid_inputs(self):
        for bad in (0, 1, True, .01, -1):
            self.assertRaises(ValueError, plan, sample(2), bad, F(1, 10))
            self.assertRaises(ValueError, plan, sample(2), F(1, 10), bad)
        for kwargs in (dict(max_steps=False), dict(bits=0), dict(trial_error=-1),
                       dict(block_error=.1)):
            self.assertRaises(ValueError, plan, sample(2), F(1, 10), F(1, 10), **kwargs)
        self.assertRaises(ValueError, promises, Chain((1,), (), (1,)), True)
        self.assertRaises(TypeError, promises, sample(2), 1)


if __name__ == "__main__":
    unittest.main()
