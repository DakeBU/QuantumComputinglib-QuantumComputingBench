"""Certified measured block actions with exact inputs and rigorous root enclosures."""
from dataclasses import dataclass
from fractions import Fraction as F
from math import isqrt

from exact import (Q, ZERO, action, check_norm, difference, gram, identity,
                   inner, norm_sq, rational, scale, square, vector)


def _sqrt(q, bits):
    if type(bits) is not int or bits < 1:
        raise ValueError("positive integer precision required")
    num, den = isqrt(q.numerator), isqrt(q.denominator)
    if num**2 == q.numerator and den**2 == q.denominator:
        return F(num, den), F(num, den)
    factor = 1 << bits
    a = isqrt(q.numerator * factor**2 // q.denominator)
    lo = F(a, factor)
    return lo, F(a+1, factor)


def _distance_sq(dot_real, product, bits):
    """Enclose 2−2 dot_real/√product using a signed root, even near zero."""
    lo, hi = _sqrt(dot_real**2/product, bits)
    if dot_real < 0:
        lo, hi = -hi, -lo
    return 2-2*hi, 2-2*lo


@dataclass(frozen=True)
class Guarantee:
    probability_interval: tuple
    strict_margin: bool
    fidelity_floor: F | None
    distance_sq_cap: F | None
    attempts_cap: F | None


def guarantee(target_sq, alpha, epsilon, *, bits=48):
    """Bounds from ||Ab||², α and ε alone, without observing success."""
    x, a, e = map(rational, (target_sq, alpha, epsilon))
    if x < 0 or a <= 0 or e < 0 or x > (a+e)**2:
        raise ValueError("inconsistent scalar promise")
    # Round a dimensionless cross term so the enclosure is invariant
    # under a common change of units and is exact for zero error.
    _, cross_hi = _sqrt(4*x*e**2/a**4, bits)
    plus_hi = (x+e**2)/a**2 + cross_hi
    upper = min(F(1), plus_hi)
    if x <= e**2:
        return Guarantee((F(0), upper), False, None, None, None)
    # Use the unclipped upper expression here. The product of the
    # two squared endpoints before clipping is ((x-e²)/a²)².
    lower = ((x-e**2)/a**2)**2/plus_hi
    y = min(a**2, x-e**2)
    dot = (x+y-e**2)/2
    return Guarantee((lower, upper), True, dot**2/(x*y),
                     _distance_sq(dot, x*y, bits)[1], 1/lower)


@dataclass(frozen=True)
class Result:
    accepted: tuple
    rejected: tuple
    probability: F
    rejection_probability: F
    expected_trials: F | None
    target_sq: F
    scaled_overlap: Q
    fidelity: F | None
    distance_sq: tuple | None
    observed_fidelity_floor: F | None
    observed_distance_sq_cap: F | None
    prior: Guarantee


def certify(unitary, target, state, alpha, epsilon, *, bits=48):
    """Check the entire unitary, global error and the actual two-outcome action."""
    u, a, b = square(unitary), square(target), vector(state)
    alpha, epsilon = rational(alpha), rational(epsilon)
    d, total = len(a), len(u)
    if (d & (d-1) or total & (total-1) or d > total or len(b) != d
            or norm_sq(b) != 1 or alpha <= 0 or epsilon < 0):
        raise ValueError("invalid dimensions, input norm, scale or tolerance")
    if gram(u) != identity(total):
        raise ValueError("unitarity failure")
    block = tuple(row[:d] for row in u[:d])
    check_norm(difference(a, scale(block, alpha)), epsilon)
    output = action(u, b+(ZERO,)*(total-d))
    accepted, rejected = output[:d], output[d:]
    p, q = norm_sq(accepted), norm_sq(rejected)
    x = action(a, b)
    y = tuple(Q(alpha)*v for v in accepted)
    z = inner(x, y)
    r2, s2 = norm_sq(x), norm_sq(y)
    if p+q != 1 or accepted != action(block, b) or r2+s2-2*z.re > epsilon**2:
        raise ArithmeticError("branch identity failed")
    prior = guarantee(r2, alpha, epsilon, bits=bits)
    fidelity = distance = floor = cap = None
    if r2 and s2:
        product = r2*s2
        fidelity = z.weight()/product
        distance = _distance_sq(z.re, product, bits)
        threshold = (r2+s2-epsilon**2)/2
        floor = max(F(0), threshold)**2/product
        cap = (F(4) if threshold < 0 and threshold**2 >= product else
               _distance_sq(threshold, product, bits)[1])
    return Result(accepted, rejected, p, q, 1/p if p else None,
                  r2, z, fidelity, distance, floor, cap, prior)


def inward(target, state, desired, alpha, epsilon):
    """Construct C with Cb=desired, ||C||≤α and ||A−C||≤ε when ||desired||≤||Ab||.

    Assumes ||A||≤α. Returns the scaled block C, without constructing a dilation.
    """
    a, b, y = square(target), vector(state), vector(desired)
    alpha, epsilon = rational(alpha), rational(epsilon)
    n = len(a)
    if len(y) != n or len(b) != n or norm_sq(b) != 1 or alpha <= 0 or epsilon < 0:
        raise ValueError("invalid dimensions, norm, scale or tolerance")
    check_norm(a, alpha)
    x = action(a, b)
    d = tuple(u-v for u, v in zip(x, y))
    length = norm_sq(d)
    if norm_sq(y) > norm_sq(x) or length > epsilon**2:
        raise ValueError("desired image outside inward promise")
    if not length:
        return a
    coeff = inner(d, x)
    k = alpha**2-coeff.weight()/length
    g = tuple(xi-di*coeff*Q(1/length) for xi, di in zip(x, d))
    f = tuple(inner(d, col)-coeff*bj.conjugate() for col, bj in zip(zip(*a), b))
    c = tuple(tuple(v-d[i]*b[j].conjugate()+(g[i]*f[j]*Q(1/k) if k else ZERO)
                    for j, v in enumerate(row)) for i, row in enumerate(a))
    if action(c, b) != y:
        raise ArithmeticError("interpolation failure")
    check_norm(c, alpha)
    check_norm(difference(c, a), epsilon)
    return c
