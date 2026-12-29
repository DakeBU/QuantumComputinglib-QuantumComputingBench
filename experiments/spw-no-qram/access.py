"""Compile in-place first-row offsets followed by a row-preserving modular SUM."""
from dataclasses import dataclass

from shared import adder, emit, inverse, mcx, tally
from sparse import loader


def integer(x, low=0, high=None):
    if type(x) is not int or x < low or (high is not None and x > high):
        raise ValueError("integer outside contract")
    return x


def _ripple(source, target, carry):
    """Nonempty equal-width disjoint LE registers. Carry is a distinct clean bit."""
    path = tuple(zip(source[:-1], target[:-1], (carry,) + source[:-1]))
    for a, b, c in path:
        yield "cx", a, b
        yield "cx", a, c
        yield "ccx", b, c, a
    yield "cx", source[-1], target[-1]
    if len(source) > 1:
        yield "cx", source[-2], target[-1]
    for a, b, c in reversed(path):
        yield "ccx", b, c, a
        yield "cx", a, c
        yield "cx", c, b


def _accumulate(multiplier, source, dest, carry):
    for j in range(len(source)):
        if (multiplier >> j) & 1:
            yield from _ripple(source[:len(source)-j], dest[j:], carry)


def _affine(word, temp, carry, m, b):
    if m != 1:
        yield from _accumulate(m, word, temp, carry)
        for x, y in zip(word, temp, strict=True):
            yield "cx", x, y
            yield "cx", y, x
            yield "cx", x, y
        undo = pow(m, -1, 1 << len(word))
        yield from inverse(_accumulate(undo, word, temp, carry))
    if b:
        flips = tuple(("x", t) for i, t in enumerate(temp) if (b >> i) & 1)
        yield from flips
        yield from _ripple(temp, word, carry)
        yield from flips


@dataclass(frozen=True)
class Access:
    n: int
    k: int
    data: tuple
    kind: str
    method: str
    load: tuple
    add: tuple

    @property
    def width(self):
        return 3*self.n + 3

    @property
    def flag(self):
        return self.width-1

    @property
    def scratch(self):
        return tuple(range(2*self.n, 3*self.n))

    def logical(self, *, controlled=False, adjoint=False):
        """Wire flag is the optional positive control. Its neighbor is clean."""
        if type(controlled) is not bool or type(adjoint) is not bool:
            raise ValueError("query switches must be booleans")
        ops = self.load + self.add
        if controlled:
            ops = tuple(g for op in ops
                        for g in mcx((self.flag, *op[1:-1]), op[-1], (self.flag-1,)))
        return inverse(ops) if adjoint else ops

    def circuit(self, topology="all", **options):
        return emit(self.logical(**options), topology)

    def cost(self, topology="all", **options):
        return tally(self.width, self.circuit(topology, **options))

    def column(self, slot, row):
        """Classical evaluator for a promised selector, without listing a domain."""
        integer(slot, 0, (1 << self.k)-1)
        integer(row, 0, (1 << self.n)-1)
        if self.kind == "array":
            delta = self.data[slot]
        else:
            m, b = self.data
            delta = m*slot+b
        return (delta + row) % (1 << self.n)


def compile_access(n, k, *, offsets=None, affine=None, method="ripple"):
    """Choose one source. Slots occupy low k bits of the n-bit address."""
    integer(n, 1)
    integer(k, 0, n)
    if (offsets is None) == (affine is None):
        raise ValueError("supply exactly one source")
    word = tuple(range(n))
    row = tuple(range(n, 2*n))
    temp = tuple(range(2*n, 3*n))
    carry = 3*n
    if offsets is not None:
        if not isinstance(offsets, (list, tuple)) or len(offsets) != 1 << k:
            raise ValueError("expected an explicit offset for every slot")
        kind, data = "array", tuple(offsets)
        load = loader(n, data, word, temp)
    else:
        if not isinstance(affine, (tuple, list)) or len(affine) != 2:
            raise ValueError("expected multiplier and bias")
        m, b = (integer(t, 0, (1 << n)-1) for t in affine)
        if m % 2 == 0:
            raise ValueError("in-place affine permutation needs an odd multiplier")
        kind, data = "affine", (m, b)
        load = tuple(_affine(word, temp, carry, m, b))
    if method == "ripple":
        add = tuple(_ripple(row, word, carry))
    elif method == "increment":
        add = adder(row, word, temp)
    else:
        raise ValueError("choose ripple or increment for SUM")
    return Access(n, k, data, kind, method, load, add)
