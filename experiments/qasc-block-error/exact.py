"""Small dense complex matrices over Q(i), for checking finite instances."""
from dataclasses import dataclass
from fractions import Fraction as F


def rational(x):
    if type(x) not in (F, int):
        raise ValueError("use an int or Fraction")
    return F(int(x.numerator), int(x.denominator))


@dataclass(frozen=True)
class Q:
    re: F
    im: F = F(0)

    def __post_init__(self):
        for name in ("re", "im"):
            object.__setattr__(self, name, rational(getattr(self, name)))

    def __add__(self, other):
        return Q(self.re+other.re, self.im+other.im)

    def __sub__(self, other):
        return Q(self.re-other.re, self.im-other.im)

    def __mul__(self, other):
        return Q(self.re*other.re-self.im*other.im, self.re*other.im+self.im*other.re)

    def conjugate(self):
        return Q(self.re, -self.im)

    def weight(self):
        return self.re**2+self.im**2


ZERO = Q(0)
ONE = Q(1)


def vector(v):
    return tuple(x if type(x) is Q else Q(x) for x in v)


def square(a):
    a = tuple(vector(row) for row in a)
    if not a or any(len(row) != len(a) for row in a):
        raise ValueError("nonempty square matrix required")
    return a


def norm_sq(v):
    return sum((x.weight() for x in v), F(0))


def inner(v, w):
    return sum((x.conjugate()*y for x, y in zip(v, w, strict=True)), ZERO)


def action(a, v):
    return tuple(sum((x*y for x, y in zip(row, v, strict=True)), ZERO) for row in a)


def gram(a):
    cols = tuple(zip(*a, strict=True))
    return tuple(tuple(inner(v, w) for w in cols) for v in cols)


def identity(n):
    return tuple(tuple(ONE if i == j else ZERO for j in range(n)) for i in range(n))


def difference(a, b):
    return tuple(tuple(x-y for x, y in zip(u, v, strict=True))
                 for u, v in zip(a, b, strict=True))


def scale(a, factor):
    return tuple(tuple(Q(factor)*x for x in row) for row in a)


def _negative_direction(h):
    """For a Hermitian input, return u with u*hu < 0, or None for PSD."""
    back = []
    while h:
        p, row = h[0][0].re, h[0][1:]
        tail = tuple(r[1:] for r in h[1:])
        if p < 0:
            u = [ONE]+[ZERO]*len(row)
            break
        if not p:
            j = next((i for i, x in enumerate(row) if x != ZERO), None)
            if j is not None:
                # Set the lower vector to e_j, and make the cross term
                # strictly more negative than the magnitude of its diagonal.
                u = [ZERO]*len(h)
                u[j+1] = ONE
                u[0] = Q(-(abs(tail[j][j].re)+1)/(2*row[j].weight()))*row[j]
                break
            back.append(None)
            h = tail
        else:
            coeff = tuple(Q(-1/p)*z for z in row)
            back.append(coeff)
            h = tuple(tuple(v+row[i].conjugate()*coeff[j] for j, v in enumerate(r))
                      for i, r in enumerate(tail))
    else:
        return None
    for coeff in reversed(back):
        u.insert(0, ZERO if coeff is None else action((coeff,), u)[0])
    return tuple(u)


class NormViolation(ValueError):
    """A checkable exact negative certificate in the original coordinates."""
    def __init__(self, witness, excess):
        self.witness = witness
        self.excess = excess
        super().__init__("operator bound violated on the attached nonzero witness")


def check_norm(matrix, bound):
    """Verify the induced Euclidean norm of a square matrix, including equality."""
    a, cap = square(matrix), rational(bound)
    if cap < 0:
        raise ValueError("negative norm bound")
    h = difference(scale(identity(len(a)), cap**2), gram(a))
    u = _negative_direction(h)
    if u is not None:
        excess = norm_sq(action(a, u))-cap**2*norm_sq(u)
        if excess <= 0:
            raise ArithmeticError("invalid separating direction")
        raise NormViolation(u, excess)
