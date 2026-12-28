"""Exact finite checks for a clean flag and a label-preserving envelope filter."""
from dataclasses import dataclass
from fractions import Fraction
from numbers import Rational


@dataclass(frozen=True)
class Amplitude:
    """An exact complex number with rational coordinates."""

    real: Fraction
    imag: Fraction = Fraction(0)

    def __post_init__(self):
        for name in ("real", "imag"):
            value = getattr(self, name)
            if not isinstance(value, Rational):
                raise TypeError("use integer or rational coordinates")
            object.__setattr__(self, name, Fraction(value))

    def weight(self):
        return self.real**2 + self.imag**2

    def __mul__(self, other):
        return Amplitude(self.real * other.real - self.imag * other.imag,
                         self.real * other.imag + self.imag * other.real)


@dataclass(frozen=True)
class FilterResult:
    ratios: tuple[Amplitude, ...]
    accepted_times_g_norm: tuple[Amplitude, ...]
    success: Fraction
    failure: Fraction
    max_success: Fraction


def evaluate(f, g, scale):
    """Apply an ideal filter to two tables of Amplitude values at rational C."""
    if not isinstance(scale, Rational):
        raise TypeError("use an integer or rational scale")
    if scale <= 0 or not f or len(f) != len(g):
        raise ValueError("require C > 0 and equal positive dimensions")
    f2 = sum(z.weight() for z in f)
    g2 = sum(z.weight() for z in g)
    if not f2 or not g2:
        raise ValueError("both vectors must be nonzero")

    ratios = []
    for j, (target, ref) in enumerate(zip(f, g)):
        if not ref.weight():
            if target.weight():
                raise ValueError(f"missing reference support at label {j}")
            ratios.append(Amplitude(0))
            continue
        # Divide by the complex reference, retaining its conjugate phase.
        numerator = target * Amplitude(ref.real, -ref.imag)
        denom = scale * ref.weight()
        ratio = Amplitude(numerator.real / denom, numerator.imag / denom)
        if ratio.weight() > 1:
            raise ValueError(f"pointwise bound fails at label {j}")
        ratios.append(ratio)

    accepted = tuple(ref * r for ref, r in zip(g, ratios))
    success = sum(z.weight() for z in accepted) / g2
    failure = sum(ref.weight() * (1 - r.weight()) for ref, r in zip(g, ratios)) / g2
    bound = min(ref.weight() * f2 / (target.weight() * g2)
                for ref, target in zip(g, f) if target.weight())
    return FilterResult(tuple(ratios), accepted, success, failure, bound)
