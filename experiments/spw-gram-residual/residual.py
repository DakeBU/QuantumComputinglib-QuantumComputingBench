"""Dyadic a posteriori bounds for real tensor trains with scalar endpoints."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import isqrt


def _natural(x):
    if type(x) is not int or x < 0:
        raise ValueError("expected nonnegative integer")
    return x


def _seq(xs, length=None):
    if not isinstance(xs, (tuple, list)) or (length is not None and len(xs) != length):
        raise ValueError("expected a list or tuple of the required length")
    return xs


class _Words:
    """Check signed integer data words before use. Shape metadata is separate."""
    def __init__(self, width=None):
        if width is not None and not _natural(width):
            raise ValueError("positive width required")
        self.width = width
        self.peak = self.products = self.sums = self.roots = self.ceilings = 0

    def __call__(self, x):
        if type(x) is not int:
            raise ValueError("encoded data must be integers")
        width = 1 + (x if x >= 0 else ~x).bit_length()
        if self.width is not None and width > self.width:
            raise OverflowError("insufficient signed data width")
        self.peak = max(self.peak, width)
        return x

    def scale(self, bits):
        if self.width is not None and _natural(bits)+2 > self.width:
            raise OverflowError("scale exceeds signed data width")
        return self(1 << _natural(bits))

    def mul(self, x, y):
        self.products += 1
        return self(x*y)

    def add(self, x, y):
        self.sums += 1
        return self(x+y)

    def sub(self, x, y):
        self.sums += 1
        return self(x-y)

    def root_up(self, x):
        self.roots += 1
        r = self(isqrt(x))
        return self(r + (r*r < x))

    def divide_up(self, x, y):
        self.ceilings += 1
        q, r = divmod(x, y)
        return self(q + (r != 0))


def _matrix(rows, l, m, check):
    for row in _seq(rows, l):
        for x in _seq(row, m):
            check(x)


def _validate(dims, cores, check):
    if not _seq(dims) or dims[0] != 1 or dims[-1] != 1:
        raise ValueError("expected scalar endpoints")
    for d in dims:
        _natural(d)
    for j, core in enumerate(_seq(cores, len(dims)-1)):
        for a in _seq(core, 2):
            _matrix(a, dims[j], dims[j+1], check)


def _contract(core, z, l, m, w):
    """Return sum A Z A^T at scale Q^3. Both input shapes are explicit."""
    total = [[0]*l for _ in range(l)]
    for a in core:
        first = [[0]*m for _ in range(l)]
        for i in range(l):
            for k in range(m):
                for h in range(m):
                    first[i][k] = w.add(first[i][k], w.mul(a[i][h], z[h][k]))
        for i in range(l):
            for j in range(l):
                for k in range(m):
                    total[i][j] = w.add(total[i][j], w.mul(first[i][k], a[j][k]))
    return total


def _nearest(num, den):
    lo, rem = divmod(num, den)
    return lo + (2*rem > den or (2*rem == den and lo % 2 == 1))


def approximate(dims, cores, input_bits):
    """Optional test supplier. Round once per completed entry, nearest ties even."""
    w = _Words()
    q = w.scale(input_bits)
    _validate(dims, cores, w)
    env = [None]*len(dims)
    env[-1] = ((q,),)
    for j in reversed(range(len(cores))):
        raw = _contract(cores[j], env[j+1], dims[j], dims[j+1], w)
        env[j] = tuple(tuple(_nearest(x, q*q) for x in row) for row in raw)
    return tuple(env)


@dataclass(frozen=True)
class Certificate:
    eps: tuple[Fraction, ...]
    transfer: tuple[Fraction, ...]
    bounds: tuple[Fraction, ...]
    mass_lower: Fraction
    mass_upper: Fraction
    peak_bits: int
    products: int
    sums: int
    roots: int
    ceilings: int

    @property
    def can_normalize(self):
        return self.mass_lower > 0


def audit(dims, cores, environments, input_bits, bits, *, word_bits=None):
    """Inputs are signed numerators over 2**input_bits. All matrices are row major.

    Set word_bits to reject data or intermediates outside a signed fixed width.
    Without a limit, peak_bits reports the required width of this arithmetic trace.
    """
    w = _Words(word_bits)
    q, b = w.scale(input_bits), w.scale(bits)
    _validate(dims, cores, w)
    for d, z in zip(dims, _seq(environments, len(dims))):
        _matrix(z, d, d, w)
    if environments[-1][0][0] != q:
        raise ValueError("terminal environment must be the exact identity")

    n = len(cores)
    eps, transfer, beta = [0]*n, [0]*n, [0]*(n+1)
    q2 = w.mul(q, q)
    q3 = w.mul(q2, q)
    for j in reversed(range(n)):
        l, m = dims[j], dims[j+1]
        y = _contract(cores[j], environments[j+1], l, m, w)
        residual2 = 0
        for i in range(l):
            for k in range(l):
                diff = w.sub(w.mul(environments[j][i][k], q2), y[i][k])
                residual2 = w.add(residual2, w.mul(diff, diff))
        coeff2 = 0
        for a in cores[j]:
            for row in a:
                for x in row:
                    coeff2 = w.add(coeff2, w.mul(x, x))
        radius = w.root_up(w.mul(w.mul(residual2, b), b))
        eps[j] = w.divide_up(radius, q3)
        transfer[j] = w.divide_up(w.mul(coeff2, b), q2)
        beta[j] = w.add(eps[j], w.divide_up(w.mul(transfer[j], beta[j+1]), b))

    center, error = w.mul(environments[0][0][0], b), w.mul(beta[0], q)
    den = w.mul(q, b)
    lower, upper = w.sub(center, error), w.add(center, error)

    def decode(xs):
        return tuple(Fraction(x, b) for x in xs)

    return Certificate(decode(eps), decode(transfer), decode(beta), Fraction(lower, den),
                       Fraction(upper, den), w.peak, w.products, w.sums, w.roots, w.ceilings)
