"""Rational Walsh data and a chronological H, phase, CX interference circuit."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F


def natural(n):
    if type(n) is not int or n < 0:
        raise ValueError("expected a nonnegative integer")
    return n


def rational(x):
    if type(x) not in (int, F):
        raise ValueError("use an integer or a Fraction")
    return F(x)


def _index(x, n):
    if natural(x).bit_length() > n:
        raise ValueError("index does not fit")
    return x


def _ones(x):
    while x:
        bit = x & -x
        yield bit.bit_length()-1
        x -= bit


def reverse(x, n):
    """Convert a Walsh address to a physical data mask or vice versa."""
    _index(x, natural(n))
    return sum(1 << (n-1-i) for i in _ones(x))


def _gray_position(j):
    # Binary reflected Gray order inside a group with a fixed leading one.
    v = j ^ (1 << (j.bit_length()-1))
    pos = 0
    while v:
        pos ^= v
        v >>= 1
    return j.bit_length(), pos


def _angle(theta, bits):
    if bits is None:
        return theta
    scale = 1 << natural(bits)
    return F(round(theta*scale), scale)


@dataclass(frozen=True, init=False)
class Series:
    n: int
    terms: tuple[tuple[int, F], ...]

    def __init__(self, n, terms):
        n = natural(n)
        coefficients = [(_index(j, n), rational(a)) for j, a in terms.items()]
        object.__setattr__(self, "n", n)
        object.__setattr__(self, "terms", tuple(sorted((j, a) for j, a in coefficients if a)))

    @classmethod
    def samples(cls, n, values):
        """M left endpoints at q/M. This does not average fine-grid cells."""
        v = [rational(x) for x in values]
        size = len(v)
        m = size.bit_length()-1
        if not size or size != 1 << m or m > natural(n):
            raise ValueError("expected 2^m samples with 0 <= m <= n")
        step = 1
        while step < size:
            for start in range(0, size, 2*step):
                for i in range(start, start+step):
                    x, y = v[i], v[i+step]
                    v[i], v[i+step] = x+y, x-y
            step *= 2
        return cls(n, {reverse(i, m): a/size for i, a in enumerate(v)})

    def at(self, x):
        _index(x, self.n)
        return sum((-a if (reverse(j, self.n) & x).bit_count() % 2 else a
                    for j, a in self.terms), F(0))

    @property
    def energy(self):
        """Mean squared sample, by orthogonality."""
        return sum((v*v for _, v in self.terms), F(0))

    @property
    def peak_bound(self):
        return sum((abs(v) for _, v in self.terms), F(0))

    def top(self, count):
        """Retain the largest magnitudes, using smaller indices for ties."""
        keep = sorted(self.terms, key=lambda t: (-abs(t[1]), t[0]))[:natural(count)]
        return Series(self.n, dict(keep))

    def discrepancy2(self, other):
        if self.n != other.n:
            raise ValueError("different output grids")
        diff = dict(self.terms)
        for j, a in other.terms:
            diff[j] = diff.get(j, 0)-a
        return sum((x*x for x in diff.values()), F(0))

    def rounding_error(self, tau, bits):
        """Operator bound for rounding each coefficient angle once and reusing its sign."""
        tau = rational(tau)
        return sum((abs(tau*a-_angle(tau*a, bits)) for _, a in self.terms), F(0))

    def diagonal(self, tau, bits=None):
        """Control on flag n. Group by highest active Walsh bit and restore every pivot."""
        tau = rational(tau)
        if bits is not None:
            natural(bits)
        angles = {j: _angle(tau*a, bits) for j, a in self.terms}
        constant = angles.pop(0, F(0))
        pivot = None
        mask = 0
        for j in sorted(angles, key=_gray_position):
            p = self.n-j.bit_length()
            if pivot != p:
                for wire in _ones(mask):
                    yield "cx", wire, pivot
                pivot, mask = p, 0
            new = reverse(j, self.n) ^ (1 << p)
            for wire in _ones(mask ^ new):
                yield "cx", wire, p
            mask = new
            # Pivot parity y. The phase exponent is angle*(y - (y xor flag)).
            yield "p", angles[j], p
            yield "cx", self.n, p
            yield "p", -angles[j], p
            yield "cx", self.n, p
        for wire in _ones(mask):
            yield "cx", wire, pivot
        if constant:
            yield "p", -constant, self.n

    def circuit(self, tau, bits=None):
        return (tuple(("h", w) for w in range(self.n+1)) + tuple(self.diagonal(tau, bits))
                + (("h", self.n), ("sdg", self.n)))


def inverse(gates):
    def adjoint(g):
        if g[0] == "p":
            return "p", -g[1], g[2]
        if g[0] in ("s", "sdg"):
            return ("sdg" if g[0] == "s" else "s", g[1])
        if g[0] in ("cx", "ccx", "h", "x", "z"):
            return g
        raise ValueError("unknown primitive")
    return tuple(adjoint(g) for g in reversed(gates))


def zero_reflection(n):
    """2|0><0| - I on data and flag, using max(n-1,0) clean wires."""
    natural(n)
    if not n:
        return (("z", 0),)
    flips = tuple(("x", w) for w in range(n+1))
    ladder = tuple(("ccx", 0 if i == 1 else n+i-1, i, n+i) for i in range(1, n))
    control = 0 if n == 1 else 2*n-1
    cz = (("h", n), ("cx", control, n), ("h", n))
    minus = (("x", n), ("z", n))*2
    return flips + ladder + cz + ladder[::-1] + flips + minus


def amplify(n, gates, rounds):
    """For small runs only. Resource estimates do not expand the repetitions."""
    gates = tuple(gates)
    step = (("z", natural(n)),) + inverse(gates) + zero_reflection(n) + gates
    return gates + step*natural(rounds)


def tally(gates):
    """Schedule disjoint gates in parallel with all-to-all connectivity."""
    counts = Counter()
    ready = {}
    for g in gates:
        op = g[0]
        wires = g[2:] if op == "p" else g[1:]
        if op not in ("p", "x", "z", "s", "sdg", "h", "cx", "ccx"):
            raise ValueError("unknown primitive")
        if len(wires) != {"ccx": 3, "cx": 2}.get(op, 1) or len(set(wires)) != len(wires):
            raise ValueError("bad gate operands")
        end = 1+max(ready.get(natural(w), 0) for w in wires)
        for w in wires:
            ready[w] = end
        counts[op] += 1
    return dict(counts=dict(counts), gates=sum(counts.values()), depth=max(ready.values(), default=0))
