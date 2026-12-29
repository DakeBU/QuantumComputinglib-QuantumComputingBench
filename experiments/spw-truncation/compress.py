"""Rank-adaptive compression of binary real tensor trains using rational arithmetic."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from math import isqrt


def _nat(x):
    if type(x) is not int or x < 0:
        raise ValueError("nonnegative integer required")
    return x


def _number(x):
    if type(x) not in (int, F):
        raise ValueError("use integers or Fractions")
    return F(x)


def _seq(x, size):
    if not isinstance(x, (tuple, list)) or len(x) != size:
        raise ValueError("wrong shape")
    return x


def _input(dims, cores):
    if not isinstance(dims, (tuple, list)) or not dims or dims[0] != 1 or dims[-1] != 1:
        raise ValueError("expected scalar boundaries")
    d = tuple(map(_nat, dims))
    return tuple(tuple(tuple(tuple(_number(x) for x in _seq(row, d[j+1]))
                             for row in _seq(matrix, d[j]))
                       for matrix in _seq(pair, 2))
                 for j, pair in enumerate(_seq(cores, len(d)-1)))


def _dot(x, y):
    return sum((a*b for a, b in zip(x, y, strict=True)), F(0))


def _mul(a, b, width):
    """Explicit output width is needed for a zero inner dimension."""
    cols = [tuple(row[k] for row in b) for k in range(width)]
    return tuple(tuple(_dot(row, col) for col in cols) for row in a)


def _transfer(g, left, right, lnext, rnext):
    """One prefix update, summing left[t]^T g right[t] over both bits."""
    out = [[F(0)]*rnext for _ in range(lnext)]
    for a, b in zip(left, right, strict=True):
        temp = _mul(g, b, rnext)
        for i in range(lnext):
            for j, row in enumerate(a):
                for k, value in enumerate(temp[j]):
                    out[i][k] += row[i]*value
    return tuple(map(tuple, out))


def _cross(x, dx, y, dy):
    gram = ((F(1),),)
    for j, (a, b) in enumerate(zip(x, y, strict=True)):
        gram = _transfer(gram, a, b, dx[j+1], dy[j+1])
    return gram[0][0]


def _weighted(row, weights):
    return tuple(x*h for x, h in zip(row, weights, strict=True))


def _guard(values, factor_bits):
    """Check stored rational components, excluding temporary arithmetic."""
    if factor_bits is None:
        return
    for row in values:
        for x in row:
            if max(x.numerator.bit_length(), x.denominator.bit_length()) > factor_bits:
                raise OverflowError("rational factor exceeds factor_bits")


def _pivot(block, weights, cutoff, cap, factor_bits):
    """Return Q, squared norms, pivot indices, carry coefficients and residual."""
    residual = list(block)
    basis, lengths, indices = [], [], []
    coeff = [[] for _ in block]
    while residual and (cap is None or len(basis) < cap):
        norms = [_dot(row, _weighted(row, weights)) for row in residual]
        largest = max(norms)
        if largest <= cutoff:
            break
        i = norms.index(largest)
        q = residual[i]
        _guard(((largest,),), factor_bits)
        basis.append(q)
        indices.append(i)
        lengths.append(largest)
        dual = _weighted(q, weights)
        for k, row in enumerate(residual):
            scale = _dot(row, dual)/largest
            coeff[k].append(scale)
            residual[k] = tuple(x-scale*y for x, y in zip(row, q, strict=True))
        _guard(coeff, factor_bits)
        _guard(residual, factor_bits)
    return tuple(basis), tuple(lengths), tuple(indices), tuple(map(tuple, coeff)), residual


def _round_entry(x, ratio, bits):
    """Nearest multiple of 2^-bits to x sqrt(ratio), with exact half-even ties."""
    scale = 1 << bits
    square = (scale*x)**2*ratio
    floor = isqrt(square.numerator // square.denominator)
    test = 4*square - (2*floor+1)**2
    value = floor + (test > 0 or (test == 0 and floor % 2 == 1))
    return F(-value if x < 0 else value, scale)


def _defect2(rows):
    return sum(((_dot(a, b) - int(i == j))**2
                for i, a in enumerate(rows) for j, b in enumerate(rows)), F(0))


@dataclass(frozen=True)
class Rounded:
    bits: int
    cores: tuple
    mass: F
    inner: F
    defects2: tuple[F, ...]
    source_mass: F

    @property
    def infidelity(self):
        if not self.mass:
            raise ValueError("rounded train vanishes")
        return 1-self.inner**2/(self.source_mass*self.mass)

    def within_distance2(self, limit):
        """Literal squared distance after normalization, including the relative sign."""
        limit = _number(limit)
        if not self.mass or limit < 0:
            raise ValueError("need a nonzero output and nonnegative budget")
        # inner / sqrt(mass * source_mass) >= 1 - limit/2
        threshold = 1-limit/2
        rhs2 = threshold**2*self.mass*self.source_mass
        if threshold >= 0:
            return self.inner >= 0 and self.inner**2 >= rhs2
        return self.inner >= 0 or self.inner**2 <= rhs2


@dataclass(frozen=True)
class Plan:
    source_dims: tuple[int, ...]
    source: tuple
    dims: tuple[int, ...]
    rows: tuple
    weights: tuple
    pivots: tuple
    losses: tuple[F, ...]
    mass: F
    kept: F

    @property
    def infidelity(self):
        if not self.kept:
            raise ValueError("truncation left no nonzero vector")
        return sum(self.losses, F(0))/self.mass

    def roundoff_bound(self, bits):
        """Raw distance to the unit retained train after rounding all cores."""
        if not self.kept:
            raise ValueError("empty retained train")
        den = 2 << _nat(bits)
        product = F(1)
        for left, right in zip(self.dims, self.dims[1:]):
            entries = 2*left*right
            ceiling = 1 + isqrt(entries-1)
            product *= 1 + F(ceiling, den)
        return product-1

    def bits_for(self, radius):
        """Least uniform bit count meeting this sufficient norm bound."""
        radius = _number(radius)
        if not 0 < radius < 1:
            raise ValueError("need a radius strictly between zero and one")
        if self.roundoff_bound(0) <= radius:
            return 0
        lo, hi = 0, 1
        while self.roundoff_bound(hi) > radius:
            lo, hi = hi, 2*hi
        while lo+1 < hi:
            mid = (lo+hi)//2
            if self.roundoff_bound(mid) <= radius:
                hi = mid
            else:
                lo = mid
        return hi

    def rounded(self, bits):
        """Round each normalized canonical core before recomputing both overlaps."""
        bits = _nat(bits)
        if not self.kept:
            raise ValueError("cannot normalize an empty projection")
        cores, defects = [], []
        for j, rows in enumerate(self.rows):
            width = self.dims[j+1]
            weights = self.weights[j+1]*2
            normalized = tuple(
                tuple(_round_entry(x, w/h, bits) for x, w in zip(row, weights, strict=True))
                for row, h in zip(rows, self.weights[j], strict=True))
            cores.append(tuple(tuple(row[k:k+width] for row in normalized) for k in (0, width)))
            defects.append(_defect2(normalized))
        mass = _cross(cores, self.dims, cores, self.dims)
        inner = _cross(self.source, self.source_dims, cores, self.dims)
        return Rounded(bits, tuple(cores), mass, inner, tuple(defects), self.mass)


def truncate(dims, cores, *, tolerance2=0, cap=None, factor_bits=4096):
    """Compress internal bonds. The scalar root keeps every nonzero surviving row."""
    source = _input(dims, cores)
    if factor_bits is not None and not _nat(factor_bits):
        raise ValueError("expected positive factor_bits or None")
    if cap is not None:
        cap = _nat(cap)
    cutoff = _number(tolerance2)
    if cutoff < 0:
        raise ValueError("negative squared tolerance")
    n = len(source)
    prefix = [((F(1),),)]
    for j, pair in enumerate(source):
        for matrix in pair:
            _guard(matrix, factor_bits)
        prefix.append(_transfer(prefix[-1], pair, pair, dims[j+1], dims[j+1]))
        _guard(prefix[-1], factor_bits)
    mass = prefix[-1][0][0]
    rows, losses, pivots = [None]*n, [None]*n, [None]*n
    weights = [None]*n + [(F(1),)]
    carry = ((F(1),),)
    for j in reversed(range(n)):
        h = weights[j+1]
        left, right = (_mul(a, carry, len(h)) for a in source[j])
        block = tuple(a+b for a, b in zip(left, right, strict=True))
        _guard(block, factor_bits)
        rows[j], weights[j], pivots[j], carry, residual = _pivot(
            block, h*2, cutoff if j else 0, cap if j else None, factor_bits)
        weighted = _mul(prefix[j], residual, 2*len(h))
        losses[j] = sum((_dot(a, _weighted(b, h*2))
                         for a, b in zip(weighted, residual, strict=True)), F(0))
        _guard(((losses[j],),), factor_bits)
    # The sole nonzero pivot at the scalar root has coefficient +1.
    kept = sum(weights[0], F(0))
    if kept + sum(losses, F(0)) != mass or any(x < 0 for x in losses):
        raise ArithmeticError("inconsistent projection ledger")
    return Plan(tuple(dims), source, tuple(map(len, weights)), tuple(rows), tuple(weights),
                tuple(pivots), tuple(losses), mass, kept)
