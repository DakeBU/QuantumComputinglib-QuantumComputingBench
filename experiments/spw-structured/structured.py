"""Tensor products and boundary signs for sampled Hermite profiles.

The symbolic plan cites prepare_spec. Numeric cores and gate iterators use the
separate experimental MPS backend and do not certify the floating-point path.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hermite-polynomial" / "mps"))
try:
    from mps_core_probe import TT
    from mps_ry_compiler import compile_mps
    from mps_stable_cores import stable_hermite_tt
    from recursive_ry_trace import recursive_plan_gates, recursive_resource_counts
finally:
    sys.path.pop(0)


@dataclass(frozen=True)
class Axis:
    width: int
    order: int
    length: Fraction

    def __post_init__(self):
        if type(self.width) is not int or self.width < 1:
            raise ValueError("positive integer width required")
        if type(self.order) is not int or self.order < 0:
            raise ValueError("nonnegative integer order required")
        if type(self.length) not in (int, Fraction) or self.length <= 0:
            raise ValueError("length must be positive and rational")
        object.__setattr__(self, "length", Fraction(self.length))

    @property
    def bond(self):
        return 2*self.order + 6


@dataclass(frozen=True)
class Layout:
    """Axes start with the low register. Edge i joins axes i and i+1."""
    axes: tuple[Axis, ...]
    edges: tuple[int, ...] = ()

    def __post_init__(self):
        axes, edges = tuple(self.axes), tuple(self.edges)
        if not axes or not all(isinstance(a, Axis) for a in axes):
            raise ValueError("at least one Axis is required")
        if (any(type(i) is not int or not 0 <= i < len(axes)-1 for i in edges)
                or len(set(edges)) != len(edges)):
            raise ValueError("choose distinct adjacent-axis boundaries")
        object.__setattr__(self, "axes", axes)
        object.__setattr__(self, "edges", tuple(sorted(edges)))

    @property
    def width(self):
        return sum(a.width for a in self.axes)

    def placements(self):
        """Yield the axis and its lowest public wire."""
        start = 0
        for axis in self.axes:
            yield axis, start
            start += axis.width

    def cz_pairs(self):
        starts = [start for _, start in self.placements()]
        return tuple((starts[i+1]-1, starts[i+1]) for i in self.edges)

    def symbolic(self):
        """Calls to ConstructiveHermitePreparation.prepare(k, width-1, L).

        Each call maps data to the interval starting at data_start and its
        q bond wires to a prefix of the one work register.
        """
        stages, storage, arithmetic, budget = [], 0, 0, 0
        for axis, start in self.placements():
            m, r = axis.width, axis.bond
            q = (r-1).bit_length()
            stages.append(dict(k=axis.order, n=m-1, L=axis.length, data_start=start, q=q))
            storage += 2*m*r*r
            arithmetic += 9*m*r**3
            budget += 48*m*r**3
        count = budget + 3*len(self.edges)
        rank = max((a.bond for a in self.axes if a.width > 1),
                   default=2 if self.edges else 1)
        return dict(prepare=tuple(stages), cz=self.cz_pairs(), work_start=self.width,
                    clean_work=max(stage["q"] for stage in stages),
                    gates_at_most=count, serial_depth_at_most=count, oracle_calls=0,
                    axis_core_storage_at_most=storage, axis_gram_budget_at_most=arithmetic,
                    rank_at_most=rank, coupled_core_storage_at_most=2*self.width*rank**2)

    def source_error_sq(self, uniform_errors):
        """Rational squared-state bound given per-axis absolute sample errors.

        This assumes real perturbed samples, exact subsequent normalization,
        and exact sign gates. No assertion is made about the numeric backend.
        """
        terms = tuple(uniform_errors)
        if len(terms) != len(self.axes):
            raise ValueError("one error per axis required")
        bound = Fraction(0)
        for a, e in zip(self.axes, terms):
            if type(e) not in (int, Fraction) or e < 0:
                raise ValueError("nonnegative rational errors required")
            # Clip the small-width improvement without allocating 2**width.
            factor = 2 + 16*a.length
            if a.width < factor.numerator.bit_length():
                factor = min(Fraction(1 << a.width), factor)
            q = factor*e**2
            if q >= 1:
                raise ValueError("cannot certify nonzero perturbed axis")
            bound += 2*q/(2-q)
        return min(Fraction(2), bound)


def core_error(axis, row_bounds, perturbations):
    """Upper bound uniform absolute sample error from raw, unnormalized cores.

    Use induced infinity norm bounds on both bit slices at each position.
    The caller supplies the enclosures. Evaluate entirely in rationals.
    """
    size, delta = tuple(row_bounds), tuple(perturbations)
    if len(size) != axis.width or len(delta) != axis.width:
        raise ValueError("one pair of core bounds per bit required")
    if any(type(x) not in (int, Fraction) or x < 0 for x in size + delta):
        raise ValueError("nonnegative rational bounds required")
    return math.prod(a+d for a, d in zip(size, delta)) - math.prod(size)


def raw_profiles(layout):
    """Numerical formula-to-core supplier with local width and bond checks."""
    for a in layout.axes:
        raw, info = stable_hermite_tt(a.width, a.order, a.length)
        if raw.n != a.width or raw.max_bond > a.bond or info["dense_constructor_input"]:
            raise ArithmeticError("incompatible axis source")
        if not all(np.isfinite(g).all() for g in raw.cores):
            raise ArithmeticError("nonfinite core")
        yield raw


def coupled_tt(layout):
    """Construct normalized numeric TT cores in global MSB-to-LSB word order."""
    blocks = []
    active = set(layout.edges)
    for i, raw in enumerate(raw_profiles(layout)):
        norm_sq = raw.squared_norm()
        if not math.isfinite(norm_sq) or norm_sq <= 0:
            raise ArithmeticError("invalid Gram norm")
        cores = raw.cores
        cores[0] = cores[0] / math.sqrt(norm_sq)
        if i in active:
            # Read the previous axis's low bit and phase this axis's high bit.
            cores[0] = np.concatenate((cores[0], cores[0]*np.array([1., -1.])[None, :, None]),
                                      axis=0)
        if i-1 in active:
            # Store the current low bit. Works also when first and last coincide.
            cores[-1] = cores[-1] * np.eye(2)[None, :, :]
        blocks.append(cores)
    return TT([g for block in reversed(blocks) for g in block])


def cz_gates(control, target):
    """Chronological sequence. RY(-pi/2) X RY(pi/2) = Z."""
    yield "ry", math.pi/2, target
    yield "cx", control, target
    yield "ry", -math.pi/2, target


def numeric_stages(layout):
    """Stream (work width, expected counts, iterator) for each local circuit.

    Each stage touches only its own data and the low part of the same bond
    register. Use the symbolic work bound for a fixed common allocation.
    """
    for raw, (axis, start) in zip(raw_profiles(layout), layout.placements()):
        plan = compile_mps(raw)
        if plan.ancillas > (axis.bond-1).bit_length():
            raise ArithmeticError("numeric bond outside symbolic allocation")
        mapping = (*range(start, start+axis.width), *range(layout.width, layout.width+plan.ancillas))
        yield plan.ancillas, recursive_resource_counts(plan), _place(plan, mapping)


def _place(plan, mapping):
    for kind, value, target in recursive_plan_gates(plan):
        if kind == "ry":
            yield kind, value, mapping[target]
        elif kind == "cx":
            yield kind, mapping[value], mapping[target]
        else:
            raise ValueError("unexpected primitive")


def numeric_circuit(layout):
    for _, _, gates in numeric_stages(layout):
        yield from gates
    for control, target in layout.cz_pairs():
        yield from cz_gates(control, target)


def round_angles(gates, bits):
    """Quantize the existing binary64 angles, charging that extra error only."""
    if type(bits) is not int or bits < 0:
        raise ValueError("nonnegative integer precision required")
    rounded, bound = [], Fraction(0)
    for kind, value, target in gates:
        if kind == "ry":
            original = Fraction.from_float(float(value))
            value = Fraction(round(original*(1 << bits)), 1 << bits)
            bound += abs(value-original)/2
        elif kind != "cx":
            raise ValueError("unexpected primitive")
        rounded.append((kind, value, target))
    return tuple(rounded), bound
