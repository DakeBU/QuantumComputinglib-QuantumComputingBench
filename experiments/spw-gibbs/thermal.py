"""Finite-bit Gibbs preparation and mode reset programs for a weighted XX path."""
from dataclasses import dataclass, field
from fractions import Fraction as F
from math import ceil
from pathlib import Path
import sys

from normal_modes import Gate, compile_modes, inverse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "spw-structured"))
try:
    from grid_certificate import _exp_neg
finally:
    sys.path.pop(0)


def _rational(x):
    if type(x) not in (int, F):
        raise ValueError("expected int or Fraction")
    return F(int(x.numerator), int(x.denominator))


def _integer(x, minimum):
    if type(x) is not int or x < minimum:
        raise ValueError(f"expected an integer >= {minimum}")


@dataclass(frozen=True)
class XX:
    n: int
    field: F
    coupling: F
    beta: F

    def __post_init__(self):
        _integer(self.n, 1)
        for key in ("field", "coupling", "beta"):
            object.__setattr__(self, key, _rational(getattr(self, key)))
        if self.coupling < 0 or self.beta < 0:
            raise ValueError("expected nonnegative coupling and inverse temperature")

    @property
    def energies(self):
        return tuple(self.field - self.coupling * (self.n-1-2*j) / self.n
                     for j in range(self.n))


def thermal_coin(x, bits):
    """Return the threshold on bits fair bits and a probability error cap."""
    x = _rational(x)
    _integer(bits, 1)
    scale = 1 << bits
    if not x:
        return scale//2, F(0)
    y, delta = _exp_neg(abs(x), bits+3), F(1, 8*scale)

    def prob(z):
        return z/(1+z)

    minority = max(1, round(scale * prob(y)))
    value = F(minority, scale)
    low = prob(max(F(0), y-delta))
    high = prob(min(F(1), y+delta))
    return (minority if x > 0 else scale-minority), max(value-low, high-value)


def rational_gate(g, bits):
    """Quantize |tan(theta/2)| in the first quadrant, then restore signs."""
    _integer(bits, 1)
    if g.kind == "z":
        return g
    scale = 1 << bits
    lo, hi = 0, scale
    while hi-lo > 1:
        mid = (lo+hi)//2
        if (scale**2-mid**2)**2 >= g.cosine_sq*(scale**2+mid**2)**2:
            lo = mid
        else:
            hi = mid
    i = max(1, lo)
    cosine = F(scale**2-i**2, scale**2+i**2)
    return Gate(g.wire, g.cosine_sign, g.sine_sign, cosine**2)


@dataclass(frozen=True)
class Program:
    """k=None prepares from scratch. Otherwise evolve for k log(2)."""
    chain: XX
    bits: int
    k: int | None = None
    encode: tuple = field(init=False)
    thresholds: tuple = field(init=False)
    coin_errors: tuple = field(init=False)

    def __post_init__(self):
        if not isinstance(self.chain, XX):
            raise ValueError("expected an XX chain")
        _integer(self.bits, 1)
        if self.k is not None:
            _integer(self.k, 0)
        gates, coins = (), ()
        if self.k != 0:
            if self.chain.coupling and (self.k is not None or self.chain.beta):
                gates = tuple(rational_gate(g, self.bits) for g in compile_modes(self.chain.n))
            coins = tuple(thermal_coin(self.chain.beta*d, self.bits) for d in self.chain.energies)
        object.__setattr__(self, "encode", gates)
        object.__setattr__(self, "thresholds", tuple(t for t, _ in coins))
        object.__setattr__(self, "coin_errors", tuple(e for _, e in coins))

    @property
    def decode(self):
        return () if self.k is None else inverse(self.encode)

    @property
    def keep(self):
        return F(0) if self.k is None else F(1, 1 << self.k)

    def draw(self, getrandbits):
        """Between decode and encode, keep wires marked None, reset others."""
        def sample(size):
            v = getrandbits(size)
            if type(v) is not int or not 0 <= v < 1 << size:
                raise ValueError("malformed random word")
            return v

        if self.k == 0:
            return (None,)*self.chain.n
        return tuple(None if self.k and sample(self.k) == 0
                     else int(sample(self.bits) < t) for t in self.thresholds)

    @property
    def cost(self):
        trace = self.decode + self.encode
        givens = sum(g.kind == "givens" for g in trace)
        return dict(givens=givens, z=len(trace)-givens, resets=len(self.thresholds),
                    fair_bits=len(self.thresholds)*(self.bits+(self.k or 0)))

    def errors(self, *, gate_op=0, reset_diamond=0):
        """Add uniform hardware residual caps. Use the full trace norm."""
        g, r = map(_rational, (gate_op, reset_diamond))
        if min(g, r) < 0:
            raise ValueError("negative implementation error")
        c, keep = self.cost, self.keep
        return dict(mixing=2*(1-(1-keep)**self.chain.n),
                    thermal=2*(1-keep)*sum(self.coin_errors, F(0)),
                    rotations=F(4*c["givens"], 1 << self.bits),
                    hardware=2*(c["givens"]+c["z"])*g+c["resets"]*r)


def plan(chain, epsilon, *, direct=False):
    """Allocate full trace error before hardware residuals."""
    epsilon = _rational(epsilon)
    if not isinstance(chain, XX) or type(direct) is not bool or not 0 < epsilon < 2:
        raise ValueError("expected XX chain, boolean direct and 0 < epsilon < 2")

    def precision(coefficient):
        return max(1, (ceil(coefficient/epsilon)-1).bit_length())

    n = chain.n
    k = None if direct else precision(4*n)
    count = n*(n-1)//2 if chain.coupling and (chain.beta or not direct) else 0
    bits = precision((1 if direct else 2)*(2*n+4*(1 if direct else 2)*count))
    return Program(chain, bits, k)
