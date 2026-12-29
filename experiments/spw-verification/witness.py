"""One-copy local parity protocol with exact settings and a finite failure budget."""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cached_property
from math import ceil

from path_state import PathState, tally
from ticket_chain import Chain


def _exact(x):
    if type(x) not in (int, F):
        raise ValueError("expected int or Fraction")
    # A Fraction may retain machine-width numerator or denominator objects.
    return F(int(x.numerator), int(x.denominator))


def _rate(x):
    x = _exact(x)
    if not 0 <= x < F(1, 2):
        raise ValueError("expected an exact nonnegative rate below one half")
    return x


def _ceil_log2(x):
    return (ceil(x)-1).bit_length()


def _rates(n, rates):
    if type(rates) in (int, F):
        return ((_rate(rates),)*3,)*n
    if (not isinstance(rates, (list, tuple)) or len(rates) != n
            or any(not isinstance(r, (tuple, list)) or len(r) != 3 for r in rates)):
        raise ValueError("pass one rate or an (X,Y,Z) rate row at every wire")
    return tuple(tuple(map(_rate, row)) for row in rates)


@dataclass(frozen=True)
class Estimate:
    raw: F
    point: F
    lower: F
    upper: F


@dataclass(frozen=True, init=False)
class Protocol:
    target: PathState
    rates: tuple
    radius: F
    tv: F
    chain: Chain
    scale: F
    calibration_bias: F

    def __init__(self, target, rates=0, *, radius=0, tv=0):
        """Rates are symmetric readout flip probabilities. Radius is absolute."""
        if not isinstance(target, PathState):
            raise ValueError("expected a path state")
        rates = _rates(target.n, rates)
        radius, tv = _rate(radius), _exact(tv)
        if not 0 <= tv <= 1:
            raise ValueError("total variation distance must lie in [0,1]")
        if any(p+radius >= F(1, 2) for row in rates for p in row):
            raise ValueError("rate interval reaches one half")
        factors, errors = [], []
        for i, row in enumerate(rates):
            reciprocal = {k: 1/(1-2*p) for k, p in zip("XYZ", row)}
            cost = tuple(reciprocal.get(target.axis(i, j), F(1)) for j in range(8))
            factors.append(cost)
            errors.append(tuple(1+2*radius*cost[j] if target.axis(i, j) != "I" else 1
                                for j in range(8)))
        chain = Chain(factors)
        d = 1 << target.n
        for key, value in dict(target=target, rates=rates, radius=radius, tv=tv, chain=chain,
                               scale=(chain.total-1)/d,
                               calibration_bias=Chain(errors).total/d-1).items():
            object.__setattr__(self, key, value)

    @property
    def bias(self):
        return self.calibration_bias + 2*self.scale*self.tv

    @property
    def tickets(self):
        # The identity comes first and has unnormalized weight one.
        return self.chain.tickets-self.chain.denominator

    @property
    def constant(self):
        return F(1, 1 << self.target.n)

    def setting(self, ticket):
        if type(ticket) is not int or not 0 <= ticket < self.tickets:
            raise ValueError("nonidentity ticket outside range")
        return self.target.setting(self.chain.select(ticket+self.chain.denominator))

    def probability(self, word):
        weight = self.chain.weight(word)
        return weight/(self.chain.total-1) if word else F(0)

    def plan(self, epsilon, delta):
        return Plan(self, epsilon, delta)

    def mean_actions(self):
        """Mean counts conditional on successful ticket generation."""
        totals = {}
        for axis in "XYZ":
            costs = [[int(self.target.axis(i, j) == axis) for j in range(8)]
                     for i in range(self.target.n)]
            totals[axis] = self.chain.expect(costs)*self.chain.total/(self.chain.total-1)
        return dict(h=totals["X"]+totals["Y"], sdg=totals["Y"],
                    reads=sum(totals.values()))


@dataclass(frozen=True)
class Plan:
    protocol: Protocol
    epsilon: F
    delta: F

    def __post_init__(self):
        if not isinstance(self.protocol, Protocol):
            raise ValueError("expected a protocol")
        for name in ("epsilon", "delta"):
            x = _exact(getattr(self, name))
            if not 0 < x < 1:
                raise ValueError("expected an exact tolerance or failure rate in (0,1)")
            object.__setattr__(self, name, x)
        if self.protocol.bias >= self.epsilon:
            raise ValueError("no statistical margin left after systematic errors")

    @cached_property
    def shots(self):
        margin = self.epsilon-self.protocol.bias
        return ceil(2*(self.protocol.scale/margin)**2 * _ceil_log2(4/self.delta))

    @cached_property
    def random_width(self):
        return (self.protocol.tickets-1).bit_length()

    @cached_property
    def attempts(self):
        return _ceil_log2(2*self.shots/self.delta)

    def draw(self, getrandbits):
        """One unbiased bounded draw. Exhaustion invalidates the entire run."""
        width = self.random_width
        if not width:
            return 0
        for _ in range(self.attempts):
            x = getrandbits(width)
            if type(x) is not int or x < 0 or x.bit_length() > width:
                raise ValueError("random source returned a malformed integer")
            if x < self.protocol.tickets:
                return x
        raise RuntimeError("random-bit budget exhausted; abort run")

    def estimate(self, observations):
        """Require the complete precommitted stream of (ticket, packed readout)."""
        answers = iter(observations)
        signed = 0
        for _ in range(self.shots):
            try:
                row = next(answers)
            except StopIteration:
                raise ValueError("missing measurement") from None
            if not isinstance(row, (tuple, list)) or len(row) != 2:
                raise ValueError("expected an ordered ticket and readout pair")
            ticket, bits = row
            signed += self.protocol.setting(ticket).outcome(bits)
        end = object()
        if next(answers, end) is not end:
            raise ValueError("unexpected extra measurement")
        raw = self.protocol.constant + self.protocol.scale*signed/self.shots
        point = max(F(0), min(F(1), raw))
        return Estimate(raw, point, max(F(0), point-self.epsilon), min(F(1), point+self.epsilon))

    def resources(self):
        p, count = self.protocol, self.shots
        return dict(copies=count, width=p.target.n, reference_preparation=tally(p.target.n, p.target.preparation()),
                    measurements_upper=count*p.target.n, basis_gates_upper=2*count*p.target.n,
                    basis_depth_per_copy_upper=2, coin_bits_upper=count*self.attempts*self.random_width,
                    mean={name: count*value for name, value in p.mean_actions().items()})
