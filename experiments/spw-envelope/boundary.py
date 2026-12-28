"""Logical gate lists for a product boundary layer with a parity-controlled perturbation."""
from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Gate:
    name: str
    wires: tuple[int, ...]  # controls first, target last
    angle: float = 0.0

    def inverse(self):
        return Gate(self.name, self.wires, -self.angle) if self.name in ("Ry", "P") else self


def inverse(gates):
    return tuple(g.inverse() for g in reversed(gates))


@dataclass(frozen=True)
class Preparation:
    n: int
    attempt: tuple[Gate, ...]
    probability: float
    matched_angle: float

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
    weights = []
    for width, q in axes:
        if type(width) is not int or width <= 0 or not 0 < q <= 1:
            raise ValueError("require a positive width and a geometric ratio in (0,1]")
        t = float(q)
        for _ in range(width):
            weights.append(t)
            t *= t
    n = len(weights)
    subset = tuple(subset)
    if (not subset or any(type(j) is not int or j < 0 or j >= n for j in subset)
            or len(set(subset)) != len(subset)):
        raise ValueError("choose distinct label bits and a nonempty subset")
    if not 0 <= attenuation <= 1 or not math.isfinite(phase):
        raise ValueError("require attenuation in [0,1] and a finite phase")

    angles = tuple(Gate("Ry", (j,), 2 * math.atan(t)) for j, t in enumerate(weights))
    pivot = subset[0]
    parity = tuple(Gate("CX", (j, pivot)) for j in subset[1:])
    flag_cx = Gate("CX", (pivot, n))
    a = math.acos(attenuation)
    controlled = (Gate("Ry", (n,), a), flag_cx, Gate("Ry", (n,), -a),
                  flag_cx, Gate("P", (pivot,), phase))
    bias = math.prod((1 - weights[j]**2) / (1 + weights[j]**2) for j in subset)
    p = 1 - (1 - attenuation**2) * (1 - bias) / 2
    theta = math.acos(1 - 1 / (2*p))
    return Preparation(n, angles + parity + controlled + inverse(parity), p, theta)
