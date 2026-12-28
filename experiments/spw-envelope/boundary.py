"""Logical gate lists for a product boundary layer with a parity-controlled perturbation."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import math


@dataclass(frozen=True)
class Gate:
    name: str
    wires: tuple[int, ...]  # controls first, target last
    angle: float | Fraction = 0.0

    def inverse(self):
        return Gate(self.name, self.wires, -self.angle) if self.name in ("Ry", "P") else self


def inverse(gates):
    return tuple(g.inverse() for g in reversed(gates))


@dataclass(frozen=True)
class Preparation:
    n: int
    attempt: tuple[Gate, ...]
    probability: float | Fraction  # design value, before any gate rounding
    matched_angle: float | Fraction

    def amplified(self):
        """One matched round, n clean work bits, output up to a known global phase."""
        # Label bits 0..n-1, flag n, then work bits n+1..2n.
        n, theta = self.n, self.matched_angle
        x = Gate("X", (n,))
        good = (x, Gate("P", (n,), theta), x)
        flips = tuple(Gate("X", (i,)) for i in range(n + 1))
        # Accumulate AND(input_0,...,input_i) in bit n+i.
        chain = tuple(Gate("CCX", (0 if i == 1 else n + i - 1, i, n + i))
                      for i in range(1, n + 1))
        compute = flips + chain
        zero = compute + (Gate("P", (2*n,), theta),) + inverse(compute)
        return self.attempt + good + inverse(self.attempt) + zero + self.attempt


def compile_boundary(axes, subset, attenuation, phase):
    """Emit a binary64 instance of the exact-angle construction in BOUNDARY.md.

    axes contains (bit width, geometric ratio), least-significant axis first.
    subset gives distinct physical label indices. No grid enumeration.
    """
    axes = tuple(axes)
    subset = _check_inputs(axes, subset, attenuation)
    if not math.isfinite(phase):
        raise ValueError("require a finite phase")
    weights = []
    for width, q in axes:
        t = float(q)
        weights.append(t)
        for _ in range(1, width):
            t *= t
            weights.append(t)
    angles = tuple(2 * math.atan(t) for t in weights)
    p = _probability(weights, subset, attenuation)
    theta = math.acos(1 - 1 / (2*p))
    return _assemble(angles, subset, math.acos(attenuation), phase, p, theta)


def _check_inputs(axes, subset, attenuation):
    n = 0
    for width, q in axes:
        if type(width) is not int or width <= 0 or not 0 < q <= 1:
            raise ValueError("require a positive width and a geometric ratio in (0,1]")
        n += width
    subset = tuple(subset)
    if (not subset or any(type(j) is not int or j < 0 or j >= n for j in subset)
            or len(set(subset)) != len(subset)):
        raise ValueError("choose distinct label bits and a nonempty subset")
    if not 0 <= attenuation <= 1:
        raise ValueError("require attenuation in [0,1]")
    return subset


def _probability(weights, subset, attenuation):
    bias = math.prod((1 - weights[j]**2) / (1 + weights[j]**2) for j in subset)
    return 1 - (1 - attenuation**2) * (1 - bias) / 2


def _assemble(angles, subset, a, phase, p, theta):
    n = len(angles)
    rotations = tuple(Gate("Ry", (j,), angle) for j, angle in enumerate(angles))
    pivot = subset[0]
    parity = tuple(Gate("CX", (j, pivot)) for j in subset[1:])
    flag_cx = Gate("CX", (pivot, n))
    controlled = (Gate("Ry", (n,), a), flag_cx, Gate("Ry", (n,), -a),
                  flag_cx, Gate("P", (pivot,), phase))
    return Preparation(n, rotations + parity + controlled + inverse(parity), p, theta)
