"""A posteriori 2 by 2 block certificates from exact Gaussian integer arithmetic."""
from fractions import Fraction
from math import isqrt


def _matrix(terms, numerators):
    # Store entries in row-major order. Each entry is an integer pair.
    entries = [[0, 0] for _ in range(4)]
    for (x, z, turns), weight in zip(terms, numerators, strict=True):
        for column in (0, 1):
            row = column ^ x
            entries[2*row+column][turns % 2] += weight * (-1)**(turns//2+z*column)
    return tuple(map(tuple, entries))


def _mul(a, b):
    return a[0]*b[0]-a[1]*b[1], a[0]*b[1]+a[1]*b[0]


def _invariants(matrix):
    """Trace and discriminant of M†M, before division by the denominator."""
    a, b, c, d = matrix
    trace = sum(x*x+y*y for x, y in matrix)
    det2 = sum((s-t)**2 for s, t in zip(_mul(a, d), _mul(b, c), strict=True))
    return trace, trace*trace-4*det2


def _success(matrix, denominator, bits):
    """Enclose the extreme squared singular values separately."""
    trace, disc = _invariants(matrix)
    scale = 1 << bits
    lo = isqrt(disc * scale**2)
    hi = lo + int(lo*lo != disc*scale**2)
    t = scale*trace
    d = 2*scale*denominator**2
    return ((Fraction(t-hi, d), Fraction(t-lo, d)),
            (Fraction(t+lo, d), Fraction(t+hi, d)))


def _norm(matrix, denominator, bits):
    """Tight dyadic bracket for the largest singular value."""
    trace, disc = _invariants(matrix)
    scale2 = 1 << (2*bits)
    root = isqrt(disc * scale2**2)
    d = 2*denominator**2
    lo = isqrt((trace*scale2 + root)//d)
    exact = root*root == disc*scale2**2 and d*lo**2 == trace*scale2 + root
    return Fraction(lo, 1 << bits), Fraction(lo + int(not exact), 1 << bits)


def certify(plan, bits=32):
    """Use the full clean operator on every system input, including cancellation.

    The scaled error is measured against the original unnormalized sum.
    No address space enumeration, tolerances or floating-point tests are used.
    """
    if type(bits) is not int or bits < 0:
        raise ValueError("expected nonnegative integer precision")
    n = plan.table.size
    alpha = sum(plan.table.weights)
    counts = [int(c*n) for c in plan.coefficients()]
    residual = [alpha*c - n*w for c, w in zip(counts, plan.table.weights, strict=True)]
    block = _matrix(plan.terms, counts)
    error = _matrix(plan.terms, residual)
    p_min, p_max = _success(block, n, bits)
    return dict(numerator=block, denominator=n, min_success=p_min, max_success=p_max,
                normalized_error=_norm(error, alpha*n, bits),
                scaled_error=_norm(error, n, bits))
