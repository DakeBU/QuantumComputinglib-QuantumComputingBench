"""Exact adjacent rotations for the weighted open-chain mode transform.

The compile path uses rational arithmetic only. Numerical replay on a dense
ket is a separate, exponential-size diagnostic. Wire zero is least significant.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import comb, sqrt


@dataclass(frozen=True)
class Gate:
    """A Givens gate on (wire, wire+1), or a local Z if sine_sign is zero.

    In the one-particle order (lower wire occupied, upper wire occupied)
    the Givens matrix has rows (c,s) and (-s,c). The rotation fixes the
    vacuum and double occupation. A Z multiplies occupied states by -1.
    """
    wire: int
    cosine_sign: int
    sine_sign: int
    cosine_sq: F

    def __post_init__(self):
        if type(self.wire) is not int or self.wire < 0:
            raise ValueError("expected a nonnegative integer wire")
        if any(type(v) is not int for v in (self.cosine_sign, self.sine_sign)):
            raise ValueError("expected integer signs")
        if type(self.cosine_sq) not in (F, int):
            raise ValueError("expected a rational squared cosine")
        x = F(int(self.cosine_sq.numerator), int(self.cosine_sq.denominator))
        if self.sine_sign == 0:
            if (self.cosine_sign, x) != (1, 1):
                raise ValueError("a Z word has parameters (1, 0, 1)")
        elif self.cosine_sign not in (-1, 1) or self.sine_sign not in (-1, 1) or not 0 < x < 1:
            raise ValueError("invalid nontrivial rotation")
        object.__setattr__(self, "cosine_sq", x)

    @property
    def kind(self):
        return "z" if self.sine_sign == 0 else "givens"

    @property
    def sine_sq(self):
        return 1-self.cosine_sq


def inverse(trace):
    """Chronological adjoint, including signed rotations."""
    return tuple(Gate(g.wire, g.cosine_sign, -g.sine_sign, g.cosine_sq)
                 for g in reversed(tuple(trace)))


def compile_modes(n):
    """Map normal modes to site modes. Emit the fermionic lift in time order.

    The j-th Krawtchouk polynomial has leading coefficient (-2)^j/j!.
    Consequently the desired orthogonal matrix equals the positive-pivot Q
    of the weighted Vandermonde times diag((-1)^j). Its determinant signs
    are included even when the Gibbs input is diagonal.

    There are n(n-1)/2 rotations and floor(n/2) signs. The compiler uses
    O(n^3) rational operations and stores O(n^2) rational entries.
    """
    if type(n) is not int or n < 1:
        raise ValueError("expected a positive integer site count")

    # A live row is sqrt(a)*u. Store only the not-yet-eliminated columns
    # and keep u[0] equal to 1 or -1 so that its weight a is the pivot square.
    rows = [(F(comb(n-1, i)), [F(i**k) for k in range(n)]) for i in range(n)]
    rotations = []
    for j in range(n-1):
        for t in range(n-2, j-1, -1):
            a, u = rows[t]
            b, v = rows[t+1]
            x, y = int(u[0]), int(v[0])
            total = a+b
            rotations.append(Gate(t, x, y, a/total))

            # The positive pivot is sqrt(total). The lower row now has
            # scale sqrt(ab/total) and zero leading entry. Its next pivot
            # never vanishes for this strictly increasing grid.
            top = [(a*x*left+b*y*right)/total for left, right in zip(u, v)]
            diff = [x*right-y*left for left, right in zip(u[1:], v[1:])]
            pivot = abs(diff[0])
            if not pivot:
                raise ArithmeticError("missing Vandermonde pivot")
            rows[t] = total, top
            rows[t+1] = a*b*pivot**2/total, [z/pivot for z in diff]

    # det(Vandermonde)>0 and every elimination has determinant +1.
    if rows[-1][1][0] != 1:
        raise ArithmeticError("unexpected last pivot sign")
    signs = tuple(Gate(j, 1, 0, 1) for j in range(1, n, 2))
    return signs + inverse(rotations)


def apply(trace, ket):
    """Replay a logical sequence on a small complex ket without mutating it."""
    import numpy as np

    state = np.array(ket, dtype=complex, copy=True, order="C")
    size = state.size
    if state.ndim != 1 or size < 2 or size & (size-1) or not np.isfinite(state).all():
        raise ValueError("expected a finite vector with 2**n entries, n >= 1")
    n = size.bit_length()-1
    for g in trace:
        if not isinstance(g, Gate) or g.wire + int(g.kind == "givens") >= n:
            raise ValueError("invalid gate or wire outside the register")
        stride = 1 << g.wire
        if g.kind == "z":
            state.reshape(-1, 2, stride)[:, 1, :] *= -1
        else:
            c = g.cosine_sign*sqrt(g.cosine_sq)
            s = g.sine_sign*sqrt(g.sine_sq)
            pairs = state.reshape(-1, 2, 2, stride)
            lo, hi = pairs[:, 0, 1, :], pairs[:, 1, 0, :]
            lo[:], hi[:] = c*lo+s*hi, c*hi-s*lo
    return state
