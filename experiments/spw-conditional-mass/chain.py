"""Logical RY/CX preparation of signed square roots of binary path weights."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
import sys

# Share the project's dyadic radian approximation and chronological gate format.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "spw-envelope"))
try:
    from boundary import Gate
    from precision import _acos
finally:
    sys.path.pop(0)


@dataclass(frozen=True, init=False)
class Chain:
    """First row (w0, w1), then rows indexed by 2*previous + current.

    A factor's absolute value contributes mass and its sign contributes phase.
    The empty chain has one path of mass one.
    """
    rows: tuple[tuple[int, ...], ...]
    suffix: tuple[tuple[int, ...], ...]
    forward: tuple[tuple[int, int], ...]

    def __init__(self, rows):
        rows = tuple(tuple(row) for row in rows)
        for i, row in enumerate(rows):
            if len(row) != (4 if i else 2) or any(type(x) is not int for x in row):
                raise ValueError("expected a pair of integers followed by integer 2x2 tables")
        suffix = [(1, 1)]
        for row in reversed(rows):
            a, b = suffix[-1]
            suffix.append(tuple(abs(row[i])*a + abs(row[i+1])*b for i in range(0, len(row), 2)))
        if not suffix[-1][0]:
            raise ValueError("the root must have positive mass")
        forward = []
        for row in rows:
            prev = forward[-1] if forward else (1,)
            forward.append(tuple(sum(p*abs(row[2*s+t]) for s, p in enumerate(prev))
                                 for t in (0, 1)))
        object.__setattr__(self, "rows", rows)
        object.__setattr__(self, "suffix", tuple(reversed(suffix)))
        object.__setattr__(self, "forward", tuple(forward))

    @property
    def total(self):
        return self.suffix[0][0]

    def _path(self, depth, word):
        value, prev = 1, 0
        for i in range(depth):
            bit = (word >> i) & 1
            value *= self.rows[i][2*prev + bit]
            prev = bit
        return value, prev

    def low_mass(self, depth, word):
        """Mass of paths with their low depth bits fixed to word."""
        if (type(depth) is not int or not 0 <= depth <= len(self.rows)
                or type(word) is not int or not 0 <= word < 1 << depth):
            raise ValueError("invalid low prefix")
        value, prev = self._path(depth, word)
        return abs(value) * self.suffix[depth][prev]

    def cdf(self, end):
        """Sum of masses at public indices below end, high wire first."""
        n = len(self.rows)
        if type(end) is not int or not 0 <= end <= 1 << n:
            raise ValueError("invalid cumulative endpoint")
        if end == 1 << n:
            return self.total
        value, tail = 0, 1
        for j in reversed(range(n)):
            bit = (end >> j) & 1
            # The high bits above j are constrained to agree with end.
            if j+1 < n:
                row = self.rows[j+1]
                high = (end >> (j+1)) & 1
                zero, one = abs(row[high]), abs(row[2+high])
            else:
                zero = one = 1
            if bit:
                value += self.forward[j][0] * zero * tail
            tail *= one if bit else zero
        return value


@dataclass(frozen=True)
class Plan:
    gates: tuple[Gate, ...]
    angle_bits: int
    error_squared_bound: Fraction


def _angle(left, right, pi, bits):
    """Signed children. Magnitudes are masses, not amplitudes."""
    total = abs(left) + abs(right)
    if not total:
        return Fraction(0)
    c = Fraction(abs(left) - abs(right), total)
    theta = _acos(abs(c), bits)
    if c < 0:
        theta = pi - theta
    if left < 0:
        theta = 2*pi - theta
    return -theta if right < 0 else theta


def _multiplex(target, controls, angles):
    # The head control selects the lower/upper half of this table.
    if not controls:
        yield Gate("Ry", (target,), angles[0])
        return
    half = len(angles)//2
    x = Gate("CX", (controls[0], target))
    for sign in (1, -1):
        reduced = tuple((a + sign*b)/2 for a, b in zip(angles[:half], angles[half:]))
        yield from _multiplex(target, controls[1:], reduced)
        yield x


def _emit(n, bits, layers):
    if type(bits) is not int or bits <= 0:
        raise ValueError("accuracy bits must be a positive integer")
    b = bits + ((max(1, n)-1).bit_length()+1)//2 + 5
    pi = 2*_acos(Fraction(0), b) if n else Fraction(0)
    gates = []
    for target, controls, splits in layers:
        angles = tuple(_angle(a, b_child, pi, b) for a, b_child in splits)
        gates.extend(_multiplex(target, controls, angles))
    return Plan(tuple(gates), b, Fraction(196*n, 1 << (2*b)))


def compile_chain(chain, bits):
    """Compile n data wires, with no workspace and no enumeration of paths."""
    def layers():
        for i, row in enumerate(chain.rows):
            u, v = chain.suffix[i+1]
            splits = [(row[s]*u, row[s+1]*v) for s in range(0, len(row), 2)]
            yield i, (i-1,) if i else (), splits

    return _emit(len(chain.rows), bits, layers())


def compile_cdf_reference(chain, bits):
    """Enumerate the numerical CDF tree for a small comparison case.

    The usual nonnegative tree is extended by signing the last split only.
    """
    n = len(chain.rows)

    def layers():
        for i in reversed(range(n)):
            splits = []
            for r in range(1 << (n-1-i)):
                start = r << (i+1)
                if i:
                    mid = chain.cdf(start + (1 << i))
                    splits.append((mid - chain.cdf(start), chain.cdf(start + (2 << i)) - mid))
                else:
                    # Adjacent signed increments of F, computed from the paths.
                    splits.append((chain._path(n, start)[0], chain._path(n, start+1)[0]))
            yield i, tuple(reversed(range(i+1, n))), splits

    return _emit(n, bits, layers())
