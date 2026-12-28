"""Rational MSB-first tensor trains for the sampled Hermite splice.

See grid_certificate.md for the uniform error analysis and bit costs.
Only unnormalized real samples are covered here.
"""
from fractions import Fraction
from math import ceil, comb, factorial


_ZERO, _ONE = Fraction(0), Fraction(1)
_RIGHT, _LEFT, _PENDING = -3, -2, -1  # Nonnegative labels denote powers.


def _radius(length: Fraction, bits: int) -> Fraction:
    """Positive dyadic within 2^-bits of pi * length."""
    # Machin's identity with n terms per arctangent has error <= 4 / 16^n.
    precision = bits + 1 + ceil(length).bit_length()
    n = (precision + 5) // 4

    def atan_recip(q):
        return sum(Fraction((-1)**i, (2*i + 1) * q**(2*i + 1)) for i in range(n))

    pi = 16*atan_recip(5) - 4*atan_recip(239)
    scale = 1 << (bits + 1)
    return Fraction(ceil(pi * length * scale), scale)


def _exp_neg(x: Fraction, bits: int) -> Fraction:
    """Approximate exp(-x) in [0,1] within 2^-bits, for x >= 0, bits >= 1."""
    if x >= bits:
        return _ZERO  # e > 2
    if x <= Fraction(1, 1 << bits):
        return _ONE  # 1 - exp(-x) <= x
    s = (bits - 1).bit_length()
    y = x / (1 << s)
    precision = bits + s + 2
    # Odd Taylor degree gives a lower bound on [0,1].
    term = value = _ONE
    for i in range(1, (precision | 1) + 1):
        term *= -y / i
        value += term
    scale = 1 << precision
    numerator = value * scale // 1
    for _ in range(s):
        numerator = numerator * numerator // scale
    return Fraction(numerator, scale)


def _polynomial(weights, exp_one):
    """Coefficients in u = -p of exp(-1) B_k(1-u) + B_k(u)."""
    k = len(weights) - 1
    coeff = [_ZERO] * (2*k + 2)
    for r, weight in enumerate(weights):
        for i in range(r + 1):
            coeff[k + 1 + i] += exp_one * weight * (-1)**i * comb(r, i)
        for i in range(k + 2):
            coeff[r + i] += weight * (-1)**i * comb(k + 1, i)
    return coeff


def certified_axis(m: int, k: int, length: Fraction, bits: int):
    """Return (cores, uniform absolute sample allowance <= 2^-bits).

    The matrices cores[site][bit][left][right] have Fraction entries.
    Read j from its MSB and multiply from left to right. Both boundaries
    are scalar. Inner dimensions are at most 2*k+5.
    """
    if type(m) is not int or m < 1:
        raise ValueError("positive integer width required")
    if type(k) is not int or k < 0 or type(bits) is not int or bits < 0:
        raise ValueError("nonnegative integer order and precision required")
    if type(length) not in (int, Fraction) or length <= 0:
        raise ValueError("positive rational length required")

    weights = [sum(Fraction(comb(k+r-i, k), factorial(i)) for i in range(r+1))
               for r in range(k+1)]
    mass = sum(weights)
    # Grid displacement times a global Lipschitz bound, plus arithmetic.
    charge = 2*(2*k + 1)*mass + max(m, mass)
    b = bits + (ceil(charge) - 1).bit_length()
    coeff = _polynomial(weights, _exp_neg(_ONE, b))
    half = 1 << (m - 1)
    step = _radius(Fraction(length), b) / half
    cutoff = min(half, 1 // step)

    def negative(low, span):
        # Complement the suffix, so z in [low, low+span) has u=(1+z)*step.
        u = (low + 1) * step
        if low >= cutoff:
            return {_LEFT: _exp_neg(u, b)}
        if low + span <= cutoff:
            return {r: u**r for r in range(len(coeff))}
        return {_PENDING: _ONE}

    def finish(row):
        if _PENDING in row:
            raise ArithmeticError("unresolved cutoff after last bit")
        return sum(v * (coeff[r] if r >= 0 else _ONE) for r, v in row.items())

    cores = []
    rows = [[negative(0, half)], [{_RIGHT: _ONE}]]
    span = half
    while span > 1:
        # Keep only labels used by at least one incoming row.
        states = sorted({r for block in rows for row in block for r in row})
        cores.append([[[row.get(r, _ZERO) for r in states] for row in block]
                      for block in rows])
        # The only pending interval is the aligned one containing cutoff.
        base = (cutoff // span) * span
        span //= 2
        shift = span * step
        factor = _exp_neg(shift, b)

        def advance(r, bit):
            if r == _RIGHT:
                return {r: factor if bit else _ONE}
            if r == _LEFT:
                return {r: _ONE if bit else factor}
            if r == _PENDING:
                return negative(base + (1 - bit)*span, span)
            if bit:
                return {r: _ONE}
            # Row powers (1,u,...,u^d) advance to powers of u+shift.
            return {t: comb(t, r) * shift**(t-r) for t in range(r, len(coeff))}

        rows = [[advance(r, bit) for r in states] for bit in (0, 1)]

    cores.append([[[finish(row)] for row in block] for block in rows])
    return cores, charge / (1 << b)
