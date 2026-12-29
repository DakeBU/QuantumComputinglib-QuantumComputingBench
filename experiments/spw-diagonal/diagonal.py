"""Signed diagonal filter with one shared Clifford+T phase gradient."""
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
import sys

from angles import sin_bounds, word

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase-gradient"))
from gates import inverse, mcx, tally
from gradient import Gradient, bits_for, build


def rational(x):
    if type(x) not in (int, F):
        raise ValueError("use exact integers or Fractions")
    return F(x)


def _broadcast(groups):
    """Copy group zero to zeroed groups in doubling rounds."""
    stride = 1
    while stride < len(groups):
        for i in range(min(stride, len(groups)-stride)):
            for control, target in zip(groups[i], groups[i+stride], strict=True):
                yield "cx", control, target
        stride *= 2


def _lookup(key, q, scratch, rows):
    # Signal is the high bit of the key. Only one (address, signal) row can fire.
    flag, *ladder = scratch
    match = mcx(key, flag, ladder)
    for j, k in rows:
        zeros = tuple(("x", w) for i, w in enumerate(key[:-1]) if not (j >> i) & 1)
        yield from zeros
        for bit, value in ((0, -k), (1, k)):
            if not bit:
                yield "x", key[-1]
            yield from match
            for t, w in enumerate(q):
                if (value >> t) & 1:
                    yield "cx", flag, w
            yield from inverse(match)
            if not bit:
                yield "x", key[-1]
        yield from zeros


def _supplier(n, m, words, lanes):
    """Return workspace size and the full reversible table transcript."""
    cursor = n+1+m

    def take(size):
        nonlocal cursor
        cursor += size
        return tuple(range(cursor-size, cursor))

    keys = [tuple(range(n+1))] + [take(n+1) for _ in range(lanes-1)]
    qs = [tuple(range(n+1, n+1+m))] + [take(m) for _ in range(lanes-1)]
    ops = list(_broadcast(keys))
    active = [(j, k) for j, k in enumerate(words) if k]
    for i, (key, q) in enumerate(zip(keys, qs, strict=True)):
        ops.extend(_lookup(key, q, take(max(1, n)), active[i::lanes]))
    # Transpose the copy network over GF(2) to sum into Q₀. The other
    # words and key copies remain live until the gradient's supplier inverse.
    ops.extend(("cx", b, a) for _, a, b in reversed(tuple(_broadcast(qs))))
    return cursor-(n+1+m), tuple(ops)


@dataclass(frozen=True)
class Filter:
    entries: tuple[F, ...]
    scale: F
    words: tuple[int, ...]
    lanes: int
    phase: Gradient

    @property
    def n(self):
        return self.phase.n-1

    @property
    def width(self):
        return self.phase.width

    def circuit(self, topology="all", *, uniform=False):
        """Bit n is the signal. Accept iff every wire from n up is zero."""
        if type(uniform) is not bool:
            raise ValueError("uniform must be boolean")
        if uniform:
            for j in range(self.n):
                yield "h", j
        yield "h", self.n
        yield from self.phase.circuit(topology=topology)
        yield "h", self.n
        yield "sdg", self.n
        yield "x", self.n

    def costs(self, topology="all", *, uniform=False):
        """ASAP schedule after actual lowering/routing, with unit gate durations."""
        return dict(tally(self.width, self.circuit(topology, uniform=uniform)),
                    width=self.width, zero_tests=self.width-self.n,
                    lookup_work=self.phase.work, topology=topology, lanes=self.lanes)

    def block_error_bound(self):
        """The projected gradient error is quadratic in the preparation error."""
        grid = max(max(abs(v-x/self.scale) for v in sin_bounds(k, self.phase.m))
                   for x, k in zip(self.entries, self.words, strict=True))
        r = max(0, self.phase.m-3)
        return min(F(2), min(grid, F(4, 1 << self.phase.m))+F(12*r, 1 << self.phase.bits))

    def clean_column_error2(self):
        """Upper bound before projection on inputs with initialized work registers."""
        # At most one grid step of angle error plus the catalyst/reset allowance.
        step = F(4, 1 << self.phase.m)
        e2 = self.phase.error2()
        return min(F(4), 2*(step*step+e2) if e2 else step*step)


def compile_filter(entries, m, bits, *, alpha=1, lanes=1):
    """Use beta=alpha*max|d|, or beta=1 for an identically zero table."""
    d = tuple(map(rational, entries))
    n = len(d).bit_length()-1
    if not d or len(d) != 1 << n:
        raise ValueError("supply a nonempty power-of-two table")
    if type(lanes) is not int or not 1 <= lanes <= len(d):
        raise ValueError("lanes must lie between one and the table size")
    if type(m) is not int or m < 2 or type(bits) is not int or bits < int(m > 3):
        raise ValueError("need m >= 2 and nonnegative precision, positive for m > 3")
    alpha = rational(alpha)
    if alpha < 1:
        raise ValueError("alpha must be at least one")
    beta = alpha*max(map(abs, d)) or F(1)
    words = tuple(word(x/beta, m) for x in d)
    work, supplier = _supplier(n, m, words, lanes)
    phase = build(n+1, m, work, supplier, bits=bits)
    return Filter(d, beta, words, lanes, phase)


def design(entries, error, *, alpha=1, lanes=1, scope="column"):
    """Choose precision for a full initialized column or its clean projection."""
    error = rational(error)
    if not 0 < error <= 1:
        raise ValueError("error must be in (0,1]")
    m = 2
    while F(4, 1 << m) > error/2:
        m += 1
    if scope == "column":
        bits = bits_for(m, error/2)
    elif scope == "block":
        bits = 0
        while F(12*max(0, m-3), 1 << bits) > error/2:
            bits += 1
    else:
        raise ValueError("choose column or block")
    return compile_filter(entries, m, bits, alpha=alpha, lanes=lanes)
