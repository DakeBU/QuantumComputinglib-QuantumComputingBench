"""A finite Clifford+T circuit for a reusable, padded phase-gradient state."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import chain
from math import ceil

from gates import inverse, line, lower, mcx, tally
from synthesis import digits, natural, synthesize


def adder(q, y, scratch=()):
    """Add the little-endian q register into y, restoring the scratch."""
    q, y, scratch = tuple(q), tuple(y), tuple(scratch)
    wires = q+y+scratch
    if len(q) != len(y) or len(scratch) < len(q)-2:
        raise ValueError("mismatched registers or insufficient addition scratch")
    if len(wires) != len(set(wires)) or any(type(i) is not int or i < 0 for i in wires):
        raise ValueError("invalid adder wires")
    gates = []
    for j, control in enumerate(q):
        for t in reversed(range(j, len(y))):
            gates.extend(mcx((control,)+y[j:t], y[t], scratch))
    return tuple(gates)


def bits_for(m, error):
    """Sufficient precision for the full Euclidean error after final reset."""
    m = natural(m)
    if type(error) not in (int, F) or not 0 < error <= 1:
        raise ValueError("exact rational tolerance in (0,1] required")
    if m <= 3:
        return 0
    return (ceil(F(24*(m-3))/error**2)-1).bit_length()


def _trace(gates, width, reversible=False):
    ops = tuple(tuple(g) for g in gates)
    tally(width, ops)
    if reversible and any(g[0] not in ("x", "cx", "ccx") for g in ops):
        raise ValueError("supplier must be an explicit X, CX, CCX list")
    return ops


def _compile(ops, topology):
    if topology == "logical":
        return iter(ops)
    if topology == "all":
        return lower(ops)
    if topology == "line":
        return line(lower(ops))
    raise ValueError("choose logical, all or line")


@dataclass(frozen=True)
class Gradient:
    n: int
    m: int
    work: int
    bits: int
    width: int
    y: tuple[int, ...]
    padding: tuple[tuple[int, ...], ...]
    scratch: tuple[int, ...]
    supplier: tuple
    preparation: tuple
    use: tuple

    def error2(self, reset=True):
        """Squared norm bound on the complete output with all work retained."""
        if type(reset) is not bool:
            raise ValueError("reset must be boolean")
        return min(F(4), F((24 if reset else 6)*max(0, self.m-3), 1 << self.bits))

    def _parts(self, repetitions, between, reset):
        if natural(repetitions) < 1 or type(reset) is not bool:
            raise ValueError("positive use count and boolean reset required")
        between = _trace(between, self.n)
        return (("prepare", self.preparation, 1), ("use", self.use, repetitions),
                ("between", between, repetitions-1),
                ("reset", inverse(self.preparation) if reset else (), int(reset)))

    def circuit(self, repetitions=1, *, between=(), reset=True, topology="all"):
        """Stream one block of data-only gates between each pair of uses."""
        start, use, interleave, finish = self._parts(repetitions, between, reset)
        yield from _compile(start[1], topology)
        for i in range(use[2]):
            if i:
                yield from _compile(interleave[1], topology)
            yield from _compile(use[1], topology)
        yield from _compile(finish[1], topology)

    def costs(self, repetitions=1, *, between=(), reset=True, topology="all"):
        """Charge each component once per occurrence without expanding repetitions."""
        counts = Counter()
        depth, parts = 0, {}
        for name, trace, times in self._parts(repetitions, between, reset):
            if not times:
                continue
            cost = tally(self.width, _compile(trace, topology))
            parts[name] = dict(cost, repeats=times)
            counts.update({k: times*v for k, v in cost["counts"].items()})
            depth += times*cost["depth"]
        return dict(topology=topology, width=self.width, data=self.n, phase_word=self.m,
                    supplier_work=self.work, catalyst=self.m, padding=sum(map(len, self.padding)),
                    scratch=len(self.scratch), parts=parts, counts=dict(counts),
                    t_count=counts["t"]+counts["tdg"], gates=sum(counts.values()),
                    depth_upper=depth, squared_error_upper=self.error2(reset))


def build(n, m, work, supplier, *, bits):
    """The caller supplies B with the promised clean-input action on X,Q,W.

    Wire order is X, Q, W, Y, distinct padding per Y bit, reusable scratch.
    Structural checks do not establish B's semantic promise.
    """
    n, m, work, bits = map(natural, (n, m, work, bits))
    if m > 3 and not bits:
        raise ValueError("need positive precision for non-exact factors")
    start = n+m+work
    supplier = _trace(supplier, start, reversible=True)
    q = tuple(range(n, n+m))
    y = tuple(range(start, start+m))
    cursor = start+m
    padding, vectors = [], []
    for j in range(m):
        k = m-j
        vector = digits(k, bits) if k > 3 else None
        extra = len(vector).bit_length()-2 if vector else 0
        padding.append(tuple(range(cursor, cursor+extra)))
        cursor += extra
        vectors.append(vector)
    # Separate padding is part of the prepared state. Only clean workspace is shared.
    clean = max([0, m-2] + [max(1, len(pad)) for pad, v in zip(padding, vectors) if v])
    scratch = tuple(range(cursor, cursor+clean))
    prep = []
    for j, (wire, pad, vector) in enumerate(zip(y, padding, vectors, strict=True)):
        if vector is not None:
            prep.extend(synthesize(vector, bits, (wire,)+pad, scratch))
        else:
            prep.extend((("h", wire), (("z", "s", "t")[m-j-1], wire)))
    use = tuple(chain(supplier, adder(q, y, scratch), inverse(supplier)))
    return Gradient(n, m, work, bits, cursor+clean, y, tuple(padding), scratch,
                    supplier, tuple(prep), use)
