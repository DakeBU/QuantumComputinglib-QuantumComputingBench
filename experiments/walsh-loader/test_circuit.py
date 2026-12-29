"""Finite checks of the emitted gates against the two sealed interference branches."""
import cmath
from fractions import Fraction as F
import math
import unittest

from walsh import Series, amplify, inverse, zero_reflection


def simulate(width, gates, basis=0):
    """Apply each little-endian gate to pairs of dense statevector entries."""
    state = [0j] * (1 << width)
    state[basis] = 1
    phases = {"s": 1j, "sdg": -1j, "z": -1}
    for gate in gates:
        op = gate[0]
        wires = gate[2:] if op == "p" else gate[1:]
        arity = {"cx": 2, "ccx": 3}.get(op, 1)
        if (len(wires) != arity or len(set(wires)) != arity
                or any(type(w) is not int or not 0 <= w < width for w in wires)):
            raise AssertionError(f"invalid wires for width {width}: {gate}")
        target = 1 << wires[-1]
        controls = sum(1 << w for w in wires[:-1])
        if op == "p":
            phases[op] = cmath.exp(1j * float(gate[1]))
        for i in range(len(state)):
            if i & target or i & controls != controls:
                continue
            j = i | target
            a, b = state[i], state[j]
            if op == "h":
                state[i], state[j] = (a+b)/math.sqrt(2), (a-b)/math.sqrt(2)
            elif op in ("x", "cx", "ccx"):
                state[i], state[j] = b, a
            else:
                state[j] *= phases[op]
    return state


def walsh_value(n, terms, x):
    # Rademacher k alternates on intervals of width 2^(-k-1) in [0,1).
    def character(j):
        return math.prod((-1)**((x << (k+1)) // (1 << n))
                         for k in range(n) if j & (1 << k))
    return sum(a * character(j) for j, a in terms.items())


def column(values, tau, basis=0):
    """Direct action on a basis input, including the initial Hadamards."""
    size = len(values)
    reject, accept = [], []
    for x, value in enumerate(values):
        scale = (-1)**((x & basis).bit_count()) / (2*math.sqrt(size))
        z = (-1)**(basis // size) * cmath.exp(-1j * float(tau * value))
        reject.append(scale * (1+z))
        accept.append(-1j * scale * (1-z))
    return reject + accept


class CircuitTests(unittest.TestCase):
    def assertVector(self, actual, expected):
        self.assertEqual(len(actual), len(expected))
        error = math.sqrt(sum(abs(a-b)**2 for a, b in zip(actual, expected)))
        self.assertLess(error, 1e-12)

    def test_constant_zero_and_empty_data_register(self):
        for n in (0, 3):
            for c, tau in ((0, 1), (3, 0), (F(-5, 7), F(2, 3))):
                with self.subTest(n=n, constant=c, tau=tau):
                    series = Series.samples(n, [c])
                    self.assertEqual(series, Series(n, {0: c} if c else {}))
                    self.assertVector(simulate(n+1, series.circuit(tau)),
                                      column([c] * (1 << n), tau))

    def test_each_parity(self):
        n = 4
        for j in range(1, 1 << n):
            with self.subTest(j=j):
                terms = {j: F(-2, 3)}
                series = Series(n, terms)
                values = [walsh_value(n, terms, x) for x in range(1 << n)]
                self.assertEqual([series.at(x) for x in range(1 << n)], values)
                self.assertVector(simulate(n+1, series.circuit(-1)), column(values, -1))

    def test_left_samples_differ_from_fine_grid_projection(self):
        fine = [F(x*x-5, 17) for x in range(16)]
        for stride in (1, 2, 4, 8, 16):
            with self.subTest(stride=stride):
                series = Series.samples(4, fine[::stride])
                expected = [fine[x - x % stride] for x in range(16)]
                self.assertEqual([series.at(x) for x in range(16)], expected)
                self.assertVector(simulate(5, series.circuit(1)), column(expected, 1))
                if stride > 1:
                    self.assertNotEqual(series.at(0), sum(fine[:stride]) / stride)

    def test_dense_and_sparse_gray_walks_and_inverse(self):
        n, tau = 4, F(3, 7)
        for support in (range(16), (14, 1, 9, 6, 3, 0)):
            terms = {j: F(2*j-13, 11) for j in support}
            series = Series(n, terms)
            gates = series.circuit(tau)
            undo = inverse(gates)
            values = [walsh_value(n, terms, x) for x in range(1 << n)]
            # A uniform input alone can conceal a leftover data permutation.
            for basis in range(2 << n):
                with self.subTest(support=support, basis=basis):
                    self.assertVector(simulate(n+1, gates, basis), column(values, tau, basis))
                    self.assertVector(simulate(n+1, gates + undo, basis),
                                      [int(x == basis) for x in range(2 << n)])

    def test_zero_reflection_and_clean_work_on_each_word(self):
        for n in range(6):
            width = n + 1 + max(n-1, 0)
            for basis in range(2 << n):
                with self.subTest(n=n, basis=basis):
                    expected = [0j] * (1 << width)
                    expected[basis] = 1 if basis == 0 else -1
                    self.assertVector(simulate(width, zero_reflection(n), basis), expected)

    def test_amplification_both_sectors_and_clean_work(self):
        tau = F(5, 7)
        for n in range(5):
            size = 1 << n
            width = n + 1 + max(n-1, 0)
            terms = {0: F(3, 4)}
            if n:
                terms[size-1] = F(-5, 9)
            for bits in (None, 3):
                gates = Series(n, terms).circuit(tau, bits=bits)
                angles = {j: tau*a for j, a in terms.items()}
                if bits is not None:
                    scale = 1 << bits
                    angles = {j: F(round(scale*a), scale) for j, a in angles.items()}
                psi = column([walsh_value(n, angles, x) for x in range(size)], 1)
                expected = psi
                for r in range(4):
                    with self.subTest(n=n, bits=bits, rounds=r):
                        result = simulate(width, amplify(n, gates, r))
                        self.assertVector(result, expected + [0j] * ((1 << width)-2*size))
                    # Mark the accepted sector, then reflect directly about A|0>.
                    marked = expected[:size] + [-v for v in expected[size:]]
                    overlap = sum(a.conjugate()*b for a, b in zip(psi, marked))
                    expected = [2*overlap*a - b for a, b in zip(psi, marked)]

    def test_amplification_at_zero_and_unit_success(self):
        # X on the flag gives success one without approximating pi by a rational.
        for n in (0, 3):
            width = n + 1 + max(n-1, 0)
            for success in (0, 1):
                gates = (("x", n),) if success else ()
                for r in (1, 2):
                    with self.subTest(n=n, success=success, rounds=r):
                        expected = [0j] * (1 << width)
                        expected[success << n] = (-1)**(success*r)
                        self.assertVector(simulate(width, amplify(n, gates, r)), expected)


if __name__ == "__main__":
    unittest.main()
