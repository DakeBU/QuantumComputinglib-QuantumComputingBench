"""Dyadic radian angles for the boundary circuit. See PRECISION.md for the error bound."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import isqrt

from boundary import Preparation, _assemble, _check_inputs, _probability


def _rational(x):
    if type(x) not in (int, Fraction):
        raise TypeError("supply an exact int or Fraction")
    return Fraction(x)


def _floor(x, bits):
    scale = 1 << bits
    return Fraction((x.numerator * scale) // x.denominator, scale)


def _series(x, bits):
    # The caller ensures 0 <= x <= 1/2. Work exactly until final angle rounding.
    value, power = Fraction(0), x
    ratio = -x*x
    for j in range(bits//2 + 1):
        value += power / (2*j + 1)
        power *= ratio
    return value


def _double_atan(x, bits):
    if 2*x <= 1:
        value = _series(x, bits)
    else:
        value = _series(Fraction(1, 2), bits) + _series((2*x - 1)/(2 + x), bits)
    return _floor(2*value, bits)


def _acos(c, bits):
    # The half-angle identity avoids a Lipschitz assumption for acos at one.
    r = (1 - c)/(1 + c)
    root = isqrt((r.numerator << (2*bits)) // r.denominator)
    return _double_atan(Fraction(root, 1 << bits), bits)


@dataclass(frozen=True)
class DyadicPlan:
    circuit: Preparation
    fractional_bits: int
    joint_error_bound: Fraction


def compile_dyadic(axes, subset, attenuation, phase, bits):
    """Target joint state error below 2**(-bits) for the amplified logical circuit.

    Input scalars are integers or Fractions. The design probability uses the
    rounded weights before gate approximation. Gate angles are exact dyadic
    radians. The bound excludes additional physical synthesis errors.
    """
    if type(bits) is not int or bits < 1:
        raise ValueError("precision must be a positive integer")
    axes = tuple((width, _rational(q)) for width, q in axes)
    attenuation, phase = _rational(attenuation), _rational(phase)
    if abs(phase) > 4:
        raise ValueError("phase must be in [-4,4] radians")
    subset = _check_inputs(axes, subset, attenuation)
    n = sum(width for width, _ in axes)
    m = max(width for width, _ in axes)
    b = bits + m + (n-1).bit_length() + 6
    weights = []
    for width, q in axes:
        t = _floor(q, b)
        weights.append(t)
        for _ in range(1, width):
            t = _floor(t*t, b)
            weights.append(t)
    p = _probability(weights, subset, attenuation)
    circuit = _assemble(tuple(_double_atan(t, b) for t in weights), subset,
                        _acos(attenuation, b), _floor(phase, b), p, _acos(1 - 1/(2*p), b))
    error = Fraction(7*n*(1 << m) + 6*n + 32, 1 << b)
    return DyadicPlan(circuit, b, error)
