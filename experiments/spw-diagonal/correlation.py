"""Exact clean signed amplitude for the padded phase-gradient preparation."""
from fractions import Fraction as F
from pathlib import Path
import sys

_GRADIENT = str(Path(__file__).resolve().parents[1] / "phase-gradient")
if _GRADIENT not in sys.path:
    sys.path.insert(0, _GRADIENT)

from synthesis import digits, natural


def _flip(factor, bits):
    """Numerator of sum_p v[0,p] conjugate(v[1,p]) over matching padding."""
    v = digits(factor, bits)
    real = imag = 0
    for (x, y), (u, w) in zip(v[::2], v[1::2], strict=True):
        real += x*u + y*w
        imag += y*u - x*w
    return real, imag


def accepted(m, bits, k):
    """Return a,b for -Im <G|ADD(k)|G> = a+b sqrt(2), using the actual G."""
    m, bits = map(natural, (m, bits))
    if m < 2 or (m > 3 and bits == 0) or type(k) is not int:
        raise ValueError("need m >= 2, nonnegative bits (positive for m > 3), integer k")
    k %= 1 << m
    high = min(3, m)
    low = m-high
    weights = [(1, 0), (0, 0)]  # Gaussian numerators indexed by incoming carry
    for j in range(low):
        d = (k >> j) & 1
        # Carry d leaves this bit unchanged. Carry 1-d flips it and emits
        # its old value as the next carry, using the two conjugate overlaps.
        a, b = weights[d]
        x, y = weights[1-d]
        r, s = _flip(m-j, bits)
        weights = [(x*r-y*s, y*r+x*s), (x*r+y*s, y*r-x*s)]
        u, v = weights[d]
        weights[d] = (u + (a << (2*bits)), v + (b << (2*bits)))

    # The high word is an exact Fourier state. For each carry multiply by
    # exp(-i pi t/4). Odd eighth turns use the adjacent quarter turns / sqrt(2).
    rational = radical = 0
    for carry, (x, y) in enumerate(weights):
        t = ((k >> low) + carry) << (3-high)
        q = (t % 8) // 2
        quarters = (-y, x, y, -x)
        if t % 2:
            radical += quarters[q] + quarters[(q+1) % 4]
        else:
            rational += quarters[q]
    denominator = 1 << (2*bits*low)
    return F(rational, denominator), F(radical, 2*denominator)
