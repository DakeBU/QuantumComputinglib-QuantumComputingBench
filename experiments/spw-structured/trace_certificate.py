"""A posteriori bounds for the emitted real RY/CX column. See trace_certificate.md."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from math import isfinite, isqrt

from grid_certificate import _radius, certified_axis
from structured import Layout, cz_gates, numeric_stages


@dataclass(frozen=True)
class ColumnBound:
    """All components are upper bounds on absolute vector 2-norm error."""
    normalized_grid: F
    axis_residuals: tuple[F, ...]
    replay: F
    joins: F

    @property
    def total(self):
        return self.normalized_grid + sum(self.axis_residuals) + self.replay + self.joins


def _sqrt_ceil(x, scale):
    if x < 0:
        raise ArithmeticError("negative squared error")
    z = x * scale**2
    s = isqrt(z.numerator // z.denominator)
    return F(s + (s*s != z), scale)


def _overlap_floor(dot, norm2, scale):
    if norm2 <= 0:
        raise ArithmeticError("vanishing reference")
    z = dot**2 * scale**2 / norm2
    s = isqrt(z.numerator // z.denominator)
    return F(s if dot >= 0 else -s - (s*s != z), scale)


@lru_cache(maxsize=512)
def _trig(angle, scale):
    """Integer cosine and sine of the half angle, each within 1/scale on rescaling."""
    x = F(angle)/2
    term, cosine, sine = F(1), F(1), F(0)
    degree = 0
    while True:
        degree += 1
        term *= x/degree
        if abs(term)*2*scale <= 1:
            return round(cosine*scale), round(sine*scale)
        if degree % 2:
            sine += -term if degree % 4 == 3 else term
        else:
            cosine += -term if degree % 4 == 2 else term


def emit(layout):
    """Return the numerical trace and the lengths of its consecutive axis stages."""
    gates, sizes = [], []
    for _, _, stage in numeric_stages(layout):
        start = len(gates)
        gates.extend(stage)
        sizes.append(len(gates)-start)
    for control, target in layout.cz_pairs():
        gates.extend(cz_gates(control, target))
    return tuple(gates), tuple(sizes)


def _parse(layout, gates, stage_lengths):
    """Canonicalize exact angles and check global wires before any contraction."""
    n = layout.width + layout.symbolic()["clean_work"]
    stream = []
    for kind, value, target in gates:
        if type(target) is not int or not 0 <= target < n:
            raise ValueError("wire outside layout")
        if kind == "cx":
            if type(value) is not int or value == target or not 0 <= value < n:
                raise ValueError("invalid control")
        elif kind == "ry":
            if type(value) not in (int, float, F) or (type(value) is float and not isfinite(value)):
                raise ValueError("use a rational or finite binary64 angle")
            value = F(value)
            if abs(value) > 8:
                raise ValueError("RY outside supported range [-8,8]")
        else:
            raise ValueError("expected ry or cx")
        stream.append((kind, value, target))

    count = 3*len(layout.edges)
    if len(stream) < count:
        raise ValueError("missing join gates")
    cut = len(stream)-count
    joins = []
    for i, (control, target) in enumerate(layout.cz_pairs()):
        left, middle, right = stream[cut+3*i:cut+3*i+3]
        if (left[0] != "ry" or right[0] != "ry" or left[2] != target or right[2] != target
                or middle != ("cx", control, target)):
            raise ValueError("invalid join skeleton")
        joins.append((left[1], right[1]))

    # Reading an axis from the top bit down. Work-only gates stay with the
    # preceding site (or the very first site), preserving chronological order.
    wires = [start+i for a, start in layout.placements() for i in reversed(range(a.width))]
    position = {wire: i for i, wire in enumerate(wires)}
    blocks = [[] for _ in wires]
    if stage_lengths is None:
        stage_lengths = (cut,)
        offsets = [(0, layout.width)]
    else:
        stage_lengths = tuple(stage_lengths)
        offsets = [(start, start+axis.width) for axis, start in layout.placements()]
        if (len(stage_lengths) != len(offsets) or any(type(t) is not int or t < 0 for t in stage_lengths)
                or sum(stage_lengths) != cut):
            raise ValueError("invalid stage lengths")
    cursor = 0
    for size, (site, end) in zip(stage_lengths, offsets):
        for gate in stream[cursor:cursor+size]:
            kind, value, target = gate
            touched = (target,) if kind == "ry" else (value, target)
            data = {position[t] for t in touched if t < layout.width}
            if len(data) > 1 or (data and not site <= min(data) < end):
                raise ValueError("not a single pass over fresh data wires in the given stages")
            if data:
                site = min(data)
            blocks[site].append(gate)
        cursor += size
    return blocks, joins


def _transfer(gates, data_width, d, scale):
    """Rounded local columns from a fresh |0> and arbitrary incoming work."""
    a = [[scale * (i == j) for j in range(d)] for i in range(2*d)]
    rotations = 0

    def mask(wire):
        return d if wire < data_width else 1 << (wire-data_width)

    for kind, value, target in gates:
        bit = mask(target)
        if kind == "cx":
            control = mask(value)
            for i in range(2*d):
                if not i & bit and i & control:
                    a[i], a[i+bit] = a[i+bit], a[i]
        else:
            rotations += 1
            c, s = _trig(value, scale)
            for i in range(2*d):
                if not i & bit:
                    x, y = a[i], a[i+bit]
                    a[i] = [(c*u-s*v+scale//2)//scale for u, v in zip(x, y)]
                    a[i+bit] = [(s*u+c*v+scale//2)//scale for u, v in zip(x, y)]
    core = [[[F(x, scale) for x in row] for row in zip(*a[t*d:(t+1)*d])] for t in (0, 1)]
    return core, rotations


def _mul(a, b):
    out = [[F(0)]*len(b[0]) for _ in a]
    for row, dest in zip(a, out):
        for x, other in zip(row, b):
            if x:
                for j, y in enumerate(other):
                    if y:
                        dest[j] += x*y
    return out


def _advance(env, left, right):
    terms = [_mul(list(zip(*l)), _mul(env, r)) for l, r in zip(left, right)]
    return [[x+y for x, y in zip(a, b)] for a, b in zip(*terms)]


def _axis(axis, blocks, width, bits):
    scale = 1 << bits
    raw, error = certified_axis(axis.width, axis.order, axis.length, bits)
    touched = (wire for block in blocks for kind, value, target in block
               for wire in ((target,) if kind == "ry" else (value, target)))
    q = max((wire-width+1 for wire in touched if wire >= width), default=0)
    d = 1 << q
    source = [[F(1)]]
    mixed = [[F(i == 0) for i in range(d)]]
    gram = [[F(i == j == 0) for j in range(d)] for i in range(d)]
    rotations = 0
    for grid, gates in zip(raw, blocks):
        transfer, count = _transfer(gates, width, d, scale)
        rotations += count
        source = _advance(source, grid, grid)
        mixed = _advance(mixed, grid, transfer)
        gram = _advance(gram, transfer, transfer)
    # Only work zero overlaps the desired output, but every work sector
    # contributes to the squared norm. This also detects a negative global sign.
    overlap = _overlap_floor(mixed[0][0], source[0][0], scale**2)
    residual2 = 1 + sum(gram[i][i] for i in range(d)) - 2*overlap
    return error, _sqrt_ceil(residual2, scale), F(rotations*(d+2), scale)


def certify(layout: Layout, gates, bits=60, *, stage_lengths=None):
    """Bound the column of this literal trace. No access to numerical compiler internals."""
    if type(bits) is not int or bits < 1:
        raise ValueError("positive integer precision required")
    blocks, joins = _parse(layout, gates, stage_lengths)
    errors, residuals = [], []
    budget = F(0)
    for axis, start in layout.placements():
        e, residual, cost = _axis(axis, blocks[start:start+axis.width], layout.width, bits)
        errors.append(e)
        residuals.append(residual)
        budget += cost
    if budget >= 1:
        raise ValueError("increase replay precision")
    scale = 1 << bits
    source = _sqrt_ceil(layout.source_error_sq(errors), scale)
    half_pi = _radius(F(1, 2), bits)
    boundary = sum(((abs(x-half_pi)+abs(y+half_pi))/2 + F(1, scale)
                    for x, y in joins), F(0))
    return ColumnBound(source, tuple(residuals), budget/(1-budget), boundary)
