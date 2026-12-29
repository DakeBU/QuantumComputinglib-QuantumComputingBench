"""Finite-bit principal arcsine quantization using integer midpoint bounds."""

from collections.abc import Callable
from fractions import Fraction
from math import isqrt


def _grid(m: int) -> tuple[int, int]:
    if type(m) is not int:
        raise TypeError("m must be an integer")
    if m < 2:
        raise ValueError("m must be at least 2")
    return 1 << (m - 2), 1 << (3 * m + 6)


def _bisect(
    quarter: int, scale: int, compare: Callable[[int, int, int], int]
) -> tuple[int, int, int]:
    """Return index and scaled sine bounds at a match or the right bracket."""
    left, right = 0, quarter
    a, b = 0, scale  # lower bounds for the two endpoint sines, scaled
    c = error = 0
    while right - left > 1:
        mid = (left + right) // 2
        # The cosine of half the current arc, scaled, lies in [c, c + 2].
        c = isqrt((scale + c) * (scale // 2))
        low = (a + b) * scale // (2 * (c + 2))
        error = 2 * error + 9
        high = min(scale, low + error)
        side = compare(mid, low, high)
        if side < 0:
            right, b = mid, low
        elif side > 0:
            left, a = mid, low
        else:
            return mid, low, high
    return right, b, min(scale, b + error)


def word(x: int | Fraction, m: int) -> int:
    """Approximate asin(x) within one step of 2*pi/2**m, as a signed step count."""
    quarter, scale = _grid(m)
    if type(x) not in (int, Fraction):
        raise TypeError("x must be an int or Fraction")
    if abs(x) > 1:
        raise ValueError("x must lie in [-1, 1]")
    if x == 0 or abs(x) == 1:
        return int(x) * quarter
    target = abs(x.numerator) * scale // x.denominator

    def compare(_index: int, low: int, high: int) -> int:
        return (target > high) - (target < low)

    # Search in half-steps. An uncertain odd index rounds toward zero.
    index, _, _ = _bisect(2 * quarter, scale, compare)
    return (-1 if x < 0 else 1) * (index // 2)


def sin_bounds(k: int, m: int) -> tuple[Fraction, Fraction]:
    """Enclose sin(2*pi*k/2**m) on the signed principal quarter-turn grid."""
    quarter, scale = _grid(m)
    if type(k) is not int:
        raise TypeError("k must be an integer")
    if abs(k) > quarter:
        raise ValueError("k lies outside the principal range")
    if k == 0 or abs(k) == quarter:
        exact = Fraction(k, quarter)
        return exact, exact
    _, low, high = _bisect(quarter, scale, lambda i, _lo, _hi: abs(k) - i)
    if k < 0:
        low, high = -high, -low
    return Fraction(low, scale), Fraction(high, scale)
