"""Exact finite checks for the right partial transpose and the Werner family."""

import json
from fractions import Fraction
from itertools import product
from typing import NamedTuple


def joint(d, entry):
    pairs = list(product(range(d), repeat=2))
    return [[entry(i, j, k, l) for k, l in pairs] for i, j in pairs]


def right(d, x):
    return joint(d, lambda i, j, k, l: x[i*d + l][k*d + j])


def trace_pair(x, y):
    return sum(a * b for row, col in zip(x, zip(*y)) for a, b in zip(row, col))


def apply(x, v):
    return [sum(a * b for a, b in zip(row, v)) for row in x]


class Gaussian(NamedTuple):
    """Gaussian integers keep both parts exact."""
    re: int
    im: int = 0

    def __add__(self, z):
        if isinstance(z, int):
            return Gaussian(self.re + z, self.im)
        return Gaussian(self.re + z.re, self.im + z.im)

    __radd__ = __add__

    def __mul__(self, z):
        if isinstance(z, int):
            return Gaussian(self.re * z, self.im * z)
        return Gaussian(self.re*z.re - self.im*z.im, self.re*z.im + self.im*z.re)

    __rmul__ = __mul__

    def conj(self):
        return Gaussian(self.re, -self.im)


def check_complex(d, swap, omega):
    a = [[Gaussian(i + 1, j + 1) for j in range(d)] for i in range(d)]
    b = [[Gaussian(j - i, 2*i + j + 1) for j in range(d)] for i in range(d)]
    x = joint(d, lambda i, j, k, l: a[i][k] * b[j][l])
    y = joint(d, lambda i, j, k, l: Gaussian(i*l - j - 2*k - 1, k*l + j + 1))
    rx = right(d, x)
    assert x[0][1] != x[1][0]
    assert rx == joint(d, lambda i, j, k, l: a[i][k] * b[l][j])
    assert rx != joint(d, lambda i, j, k, l: a[i][k] * b[l][j].conj())
    assert right(d, rx) == x
    assert trace_pair(rx, y) == trace_pair(x, right(d, y))
    for m in (x, y):
        assert sum(m[i][i] for i in range(d*d)) != Gaussian(1)
        value = trace_pair(swap, m)
        assert value.re < 0 and value.im != 0
        assert sum(a * b for a, b in zip(omega, apply(right(d, m), omega))) == value

    # Build a Gram matrix from two product vectors. Dividing by its
    # trace gives a mixture with weights proportional to the squared norms.
    def gram(vectors):
        return [[sum(v[i] * v[j].conj() for v in vectors) for j in range(d*d)]
                for i in range(d*d)]

    pairs = [(a[0], b[1]), (a[1], b[0])]
    mixture = gram([[u*v for u in p for v in q] for p, q in pairs])
    expected = gram([[u*v.conj() for u in p for v in q] for p, q in pairs])
    assert right(d, mixture) == expected

    def norm2(v):
        return sum(z.re**2 + z.im**2 for z in v)

    total = sum(norm2(p)*norm2(q) for p, q in pairs)
    assert total > 0
    for m in (mixture, expected):
        assert sum(m[i][i] for i in range(d*d)) == Gaussian(total)


def check_dimension(d, counts):
    n = d*d
    identity = joint(d, lambda i, j, k, l: int((i, j) == (k, l)))
    swap = joint(d, lambda i, j, k, l: int((i, j) == (l, k)))
    omega = [int(i == j) for i, j in product(range(d), repeat=2)]
    outer = [[u*v for v in omega] for u in omega]
    assert right(d, swap) == outer
    assert right(d, identity) == identity
    assert trace_pair(identity, outer) == d
    check_complex(d, swap, omega)
    counts["complex_examples"] += 2

    # Off-diagonal units and diagonal differences span omega's complement.
    complement = [identity[i*d+j] for i, j in product(range(d), repeat=2) if i != j]
    complement += [[a-b for a, b in zip(identity[i*d+i], identity[0])]
                   for i in range(1, d)]
    assert len(complement) == n-1
    # Symmetric and antisymmetric vectors form a basis for checking W.
    swap_basis = [(identity[i*d+i], 1) for i in range(d)]
    for i in range(d):
        for j in range(i):
            for sign in (-1, 1):
                pair = zip(identity[i*d+j], identity[j*d+i])
                swap_basis.append(([u + sign*v for u, v in pair], sign))
    assert len(swap_basis) == n
    for t in range(-4, 5):
        s = Fraction(t, 4)
        # W = w / den. Clear the positive denominator for integer arithmetic.
        den = 4*d*(n-1)
        alpha, beta = 4*d - t, d*t - 4
        w = [[alpha*a + beta*b for a, b in zip(row, f)] for row, f in zip(identity, swap)]
        rw = right(d, w)
        assert rw == [[alpha*a + beta*b for a, b in zip(row, p)]
                      for row, p in zip(identity, outer)]
        assert trace_pair(identity, w) == trace_pair(identity, rw) == den
        assert trace_pair(swap, w) == s*den
        for v, sign in swap_basis:
            eigenvalue = alpha + sign*beta
            assert eigenvalue >= 0
            assert apply(w, v) == [eigenvalue*u for u in v]
        image = apply(rw, omega)
        assert image == [den*s*u/d for u in omega]
        forms = [sum(a*b for a, b in zip(omega, image))]
        assert forms[0] == s*den
        for v in complement:
            image = apply(rw, v)
            assert image == [alpha*u for u in v]
            forms.append(sum(a*b for a, b in zip(v, image)))
        ppt = min(forms) >= 0
        assert ppt == (s >= 0)
        counts["werner_states"] += 1
        counts["ppt" if ppt else "npt"] += 1


if __name__ == "__main__":
    counts = dict(complex_examples=0, werner_states=0, ppt=0, npt=0)
    for d in (2, 3, 4, 5):
        check_dimension(d, counts)
    print(json.dumps(counts, sort_keys=True))
