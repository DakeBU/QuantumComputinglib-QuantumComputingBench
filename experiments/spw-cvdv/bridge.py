"""Hermite grid to one oscillator. All bounds are rational and rounded outwards."""
from dataclasses import dataclass, fields
from fractions import Fraction as F
from math import ceil, comb, factorial
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "spw-structured"))
try:
    from structured import Axis, Layout
    from grid_certificate import _exp_neg, _polynomial, _radius
    from trace_certificate import _sqrt_ceil, certify, emit
finally:
    sys.path.pop(0)


def derivative_squared(k):
    """Integral of |H_k'|², maximized over endpoint values 1/3 and 3/8 for exp(-1)."""
    if type(k) is not int or k < 0:
        raise ValueError("nonnegative integer order required")
    weights = [sum(F(comb(k+r-s, k), factorial(s)) for s in range(r+1))
               for r in range(k+1)]

    def envelope(endpoint):
        c = _polynomial(weights, endpoint)
        d = [i*value for i, value in enumerate(c) if i]
        middle = sum(x*y/(i+j+1) for i, x in enumerate(d) for j, y in enumerate(d))
        return middle + (1+endpoint**2)/2

    return max(envelope(F(1, 3)), envelope(F(3, 8)))


@dataclass(frozen=True)
class Faults:
    """Upper bounds in README units. A zero default assumes that primitive is ideal."""
    chip: F = F(0)
    log_scale: F = F(0)
    per_shift: F = F(0)
    threshold_offset: F = F(0)
    per_ramp: F = F(0)
    per_interval: F = F(0)

    def __post_init__(self):
        for field in fields(self):
            value = getattr(self, field.name)
            if type(value) not in (int, F) or value < 0:
                raise ValueError("fault budgets must be nonnegative exact rationals")
            object.__setattr__(self, field.name, F(value))


@dataclass(frozen=True)
class Resources:
    width: int
    bond_qubits: int
    exact_real_gate_cap: int
    trace_gates: int | None
    step_lower: F
    step_upper: F
    shifts: int
    ramps: int
    mode_phases: int


@dataclass(frozen=True)
class Certificate:
    resources: Resources
    raw_tail: F
    raw_grid: F
    normalized: F
    dv_column: F
    conversion: F
    position_squared: F
    momentum_squared: F
    fock_levels: int
    omitted_norm: F

    @property
    def total(self):
        """Distance to normalized continuum profile, with original work registers."""
        return self.normalized + self.dv_column + self.conversion

    def project(self):
        """Return success lower bound and conditional distance for an exact projection."""
        outside = self.omitted_norm + self.dv_column + self.conversion
        if outside >= 1:
            raise ValueError("cannot certify a nonzero component after projection")
        return 1-outside**2, self.total + F(99, 70)*outside

    @property
    def mean_number(self):
        return (self.position_squared + self.momentum_squared - 1)/2


def _conversion(resources, faults, sqrt_up):
    # Coherent threshold offsets affect only two thin tails per node, even
    # when the different bit ramps at one location do not switch together.
    relative = max(F(0), faults.threshold_offset/resources.step_lower - F(1, 8))
    mislabel = 2*sqrt_up(min(F(1), 64*relative**3))
    return (faults.chip + sqrt_up(F(3, 4))*faults.log_scale
            + sqrt_up(F(48))*resources.shifts*faults.per_shift/resources.step_lower
            + mislabel + resources.ramps*faults.per_ramp + faults.per_interval)


def bound(axis, levels, faults=Faults(), *, gates=None, bits=60):
    """Use prepare_spec ideally, or audit a literal one-pass RY/CX trace instead."""
    if not isinstance(axis, Axis) or not isinstance(faults, Faults):
        raise TypeError("expected Axis and Faults")
    if type(bits) is not int or bits < 8 or type(levels) is not int or levels < 1:
        raise ValueError("integer bits >= 8 and positive integer levels required")
    m, k, length = axis.width, axis.order, axis.length
    n, scale = 1 << m, 1 << bits
    delta = F(1, scale)
    radius = _radius(length, bits)
    lo, hi = radius - delta, radius + delta
    if lo < 1:
        raise ValueError("need a certified radius >= 1, increase length or bits")
    h_min, h = 2*lo/n, 2*hi/n

    def root(value):
        return _sqrt_ceil(value, scale)

    def decay(value):
        return min(F(1), _exp_neg(value, bits) + delta)

    layout = Layout([axis])
    symbolic = layout.symbolic()
    if gates is None:
        trace_size, column = None, F(0)
    else:
        stream = tuple(gates)
        trace_size, column = len(stream), certify(layout, stream, bits).total
    resources = Resources(m, symbolic["clean_work"], symbolic["gates_at_most"],
                          trace_size, h_min, h, m+1, 2*n-2-m, 2*(n+1))
    conversion = _conversion(resources, faults, root)

    derivative = derivative_squared(k)
    tail = root(1+h)*decay(lo)
    grid = h*root(F(2, 9)*derivative)
    raw_relative_squared = 2*(tail+grid)**2
    # Bound 2(1-sqrt(1-r²)), using a downward square root.
    if raw_relative_squared < 1:
        cosine = max(F(0), root(1-raw_relative_squared) - delta)
        normalized = root(2*raw_relative_squared/(1+cosine))
    else:
        normalized = F(2)

    # Form-domain bounds for the *ideal* interpolated normalized grid.
    boundary = decay(lo)**2 + decay(lo*(1-F(2, n)))**2
    momentum = F(10, 3)*F(8, 3)*(derivative + boundary/h_min)
    position = min((hi+h)**2, 2 + 2*h*h + F(16, 3)*(h+2))
    leakage = (position+momentum-1)/(2*levels)
    return Certificate(resources, tail, grid, normalized, column, conversion,
                       position, momentum, levels, root(leakage))


def emitted(axis, levels, faults=Faults(), *, bits=60):
    """Retain the literal trace together with its checked budget."""
    gates, _ = emit(Layout([axis]))
    return gates, bound(axis, levels, faults, gates=gates, bits=bits)
