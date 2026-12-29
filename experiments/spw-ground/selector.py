"""Exact logical gate lists for the path trial and a unary projector selector.

Data wires start at zero, followed by one wire per positive term, the flag
and (for any pair) a clean conjunction bit. All tuples run in time order.
"""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from math import isqrt


def _coefficients(values):
    out = []
    for x in values:
        if type(x) not in (int, Fraction):
            raise ValueError("weights must be exact integers or Fractions")
        # Fractions backed by fixed-width integer types must not overflow.
        out.append(Fraction(int(x.numerator), int(x.denominator)))
    return tuple(out)


def _radius(w, g):
    square = w*w + g*g
    r = Fraction(isqrt(square.numerator), isqrt(square.denominator))
    if r*r != square:
        raise ValueError("tilted mode requires rational sqrt(w²+g²) at every site")
    return r


def _prepare(start, terms, remaining):
    """Split the residual excitation between adjacent label wires.

    ('ry', p, s, t) means RY(s * theta/2) on wire t with
    theta = 2 asin(sqrt(p)). The word stores p and s exactly.
    """
    yield "x", start
    for old, (_, _, weight) in enumerate(terms[:-1], start):
        new = old + 1
        p = (remaining - weight) / remaining
        remaining -= weight
        # CRY(theta) from old to new, then move the split excitation off old.
        yield "ry", p, 1, new
        yield "cx", old, new
        yield "ry", p, -1, new
        yield "cx", old, new
        yield "cx", new, old


def adjoint(trace):
    """Invert a trial or block trace, including its action on unused labels."""
    gates = []
    for gate in reversed(tuple(trace)):
        if gate[0] == "ry":
            _, p, sign, wire = gate
            gates.append(("ry", p, -sign, wire))
        elif gate[0] in ("h", "x", "cx", "cz", "ccx"):
            gates.append(gate)
        else:
            raise ValueError("unsupported gate")
    return tuple(gates)


def _predicate(n, kind, j, label, flag, tilt):
    if kind == "field":
        yield "ccx", label, j, flag
        return
    # CZ undresses K_j. The site rotation then sends the selected axis to Z.
    # Pairs retain the original X axis even in tilted mode.
    basis = [("cz", j, k) for k in (j-1, j+1) if 0 <= k < n]
    yield from basis
    yield ("h", j) if tilt is None else ("ry", tilt, -1, j)
    if kind == "pair":
        # Negative control on j+1 selects Q_{j+1} = (I+Z_{j+1})/2.
        carry = flag + 1
        yield "ccx", label, j, carry
        yield "x", j+1
        yield "ccx", carry, j+1, flag
        yield "x", j+1
        yield "ccx", label, j, carry
    else:
        yield "ccx", label, j, flag
    yield ("h", j) if tilt is None else ("ry", tilt, 1, j)
    yield from reversed(basis)


@dataclass(frozen=True)
class Chain:
    """Positive site weights, nonnegative right-pair and field coefficients.

    Properties terms, flag, width and ancillas describe the original model.
    Use resources(tilted=True) for the compact shifted layout.
    """
    weights: tuple[Fraction, ...]
    pairs: tuple[Fraction, ...]
    fields: tuple[Fraction, ...]

    def __post_init__(self):
        for name in ("weights", "pairs", "fields"):
            object.__setattr__(self, name, _coefficients(getattr(self, name)))
        if self.n < 1 or len(self.pairs) != self.n-1 or len(self.fields) != self.n:
            raise ValueError("expected n sites, n-1 pairs and n fields with n >= 1")
        if any(x <= 0 for x in self.weights) or any(x < 0 for x in self.pairs+self.fields):
            raise ValueError("expected positive sites and nonnegative pairs and fields")

    @property
    def n(self):
        return len(self.weights)

    @property
    def total(self):
        return sum(self.weights) + sum(self.pairs) + sum(self.fields)

    @property
    def radii(self):
        return tuple(_radius(w, g) for w, g in zip(self.weights, self.fields))

    @property
    def shifted_total(self):
        return sum(self.radii) + sum(self.pairs)

    @property
    def terms(self):
        return self._terms(False)

    def _terms(self, tilted):
        if type(tilted) is not bool:
            raise ValueError("tilted must be a boolean")
        groups = (("site", self.radii if tilted else self.weights),
                  ("pair", self.pairs), ("field", () if tilted else self.fields))
        return tuple((kind, j, x) for kind, group in groups for j, x in enumerate(group) if x)

    @property
    def flag(self):
        return self.n + len(self.terms)

    @property
    def ancillas(self):
        return len(self.terms) + 1 + int(any(self.pairs))

    @property
    def width(self):
        return self.n + self.ancillas

    def trial(self, tilted=False):
        """Dress |+> states or tilted one-site ground states by path CZ gates."""
        if type(tilted) is not bool:
            raise ValueError("tilted must be a boolean")
        if tilted:
            rotations = tuple(("ry", (self.weights[j]/r)**2, 1, j)
                              for j, r in enumerate(self.radii))
        else:
            rotations = tuple(("h", j) for j in range(self.n))
        return rotations + tuple(("cz", j, j+1) for j in range(self.n-1))

    def block(self, hamiltonian=False, tilted=False):
        """The zero-ancilla compression gives I-H/W, or H/W if requested.

        In tilted mode substitute H - sum_j(w_j+g_j-r_j) I/2 and shifted_total.
        """
        if type(hamiltonian) is not bool:
            raise ValueError("hamiltonian must be a boolean")
        terms = self._terms(tilted)
        flag = self.n + len(terms)
        prep = tuple(_prepare(self.n, terms, sum(x for _, _, x in terms)))
        gates = list(prep)
        for label, (kind, j, weight) in enumerate(terms, self.n):
            p = (self.weights[j]/weight)**2 if tilted and kind == "site" else None
            gates.extend(_predicate(self.n, kind, j, label, flag, p))
        gates.extend(adjoint(prep))
        if hamiltonian:
            gates.append(("x", flag))
        return tuple(gates)

    def resources(self, hamiltonian=False, tilted=False):
        """Logical counts with unrestricted connectivity and exact rotations."""
        def count(gates):
            totals = Counter(g[0] for g in gates)
            return {op: totals[op] for op in ("h", "x", "cx", "cz", "ccx", "ry")}

        flag = self.n + len(self._terms(tilted))
        width = flag + 1 + int(any(self.pairs))
        return dict(trial=count(self.trial(tilted)), block=count(self.block(hamiltonian, tilted)),
                    ancillas=width-self.n, width=width, flag=flag)
