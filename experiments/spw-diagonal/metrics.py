"""Enclose the actual postselected block and fresh-retry costs using exact arithmetic."""
from fractions import Fraction as F
from math import ceil, isqrt

from diagonal import rational
from correlation import accepted


# Each real scalar is a + b sqrt(2), represented by rational (a, b).
def _mul(x, y):
    a, b = x
    c, d = y
    return a*c + 2*b*d, a*d + b*c


def _inv(x):
    a, b = x
    det = a*a-2*b*b
    return a/det, -b/det


def _mean(weights, values):
    a = b = F(0)
    for w, (u, v) in zip(weights, values, strict=True):
        a += w*u
        b += w*v
    return a, b


def interval(value, places):
    """Rational enclosure of width at most 2^-places with no float conversion."""
    a, b = value
    if not b:
        return a, a
    scale = 1 << places
    y = abs(b)*scale
    k = isqrt(2*y.numerator**2 // y.denominator**2)
    lo, hi = F(k, scale), F(k+1, scale)
    return (a+lo, a+hi) if b > 0 else (a-hi, a-lo)


def _absolute(bounds):
    lo, hi = bounds
    return max(0, lo, -hi), max(abs(lo), abs(hi))


def _probability(value, places):
    lo, hi = interval(value, places)
    return max(F(0), lo), min(F(1), hi)


def certify(plan, populations=None, *, places=48):
    """Assume exact gates. Default to uniform input. Charge its preparation separately."""
    if type(places) is not int or places < 1:
        raise ValueError("use a positive integer number of fractional bits")
    size = len(plan.entries)
    weights = ((F(1, size),)*size if populations is None else tuple(map(rational, populations)))
    if len(weights) != size or min(weights) < 0 or sum(weights) != 1:
        raise ValueError("expected a normalized population for every data label")
    target = tuple(x/plan.scale for x in plan.entries)
    amplitudes = {k: accepted(plan.phase.m, plan.phase.bits, k) for k in set(plan.words)}
    block = tuple(amplitudes[k] for k in plan.words)
    errors = [_absolute(interval((a-x, b), places)) for (a, b), x in zip(block, target, strict=True)]
    op = tuple(max(col) for col in zip(*errors))
    ideal = sum(w*x*x for w, x in zip(weights, target, strict=True))
    p = _mean(weights, (_mul(z, z) for z in block))
    result = dict(block=block, normalized_error=op, scaled_error=tuple(plan.scale*x for x in op),
                  ideal_success=ideal, success=_probability(p, places),
                  infidelity=None, expected_attempts=None)
    if p == (0, 0):
        return result
    # Rationalize before rounding to avoid dividing by a loose probability bound.
    result["expected_attempts"] = interval(_inv(p), places)
    if ideal:
        dot = _mean(weights, ((x*a, x*b) for x, (a, b) in zip(target, block, strict=True)))
        a, b = _mul(_mul(dot, dot), _inv(p))
        result["infidelity"] = _probability((1-a/ideal, -b/ideal), places)
    return result


def uniform_retries(plan, failure, *, topology="all", places=48):
    """Fresh starts, all-zero test on the full work register including signal."""
    failure = rational(failure)
    if not 0 < failure < 1:
        raise ValueError("failure budget must lie in (0,1)")
    report = certify(plan, places=places)
    cost = plan.costs(topology, uniform=True)
    attempts = report["expected_attempts"]
    if attempts is None:
        raise ValueError("uniform input cannot succeed in this circuit")
    upper = attempts[1]
    # ceil(log2(1/failure)) without approximating a logarithm.
    exponent = (ceil(1/failure)-1).bit_length()
    limit = 1 if upper == 1 else ceil(upper*exponent)
    return dict(per_attempt=cost, expected_attempts=attempts, attempt_limit=limit,
                expected_gates_upper=ceil(upper*cost["gates"]),
                expected_depth_upper=ceil(upper*cost["depth"]),
                expected_wire_tests_upper=ceil(upper*cost["zero_tests"]),
                capped_gates=limit*cost["gates"])
