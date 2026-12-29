"""Exact integer preprocessing for a finite-precision LCU alias sampler."""
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction


def _natural(value: int, name: str) -> None:
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")


@dataclass(frozen=True, slots=True)
class Table:
    """One bucket per label. The uniform address has the label in its low bits."""

    weights: tuple[int, ...]
    coin_bits: int
    counts: tuple[int, ...]
    keep: tuple[int, ...]
    alias: tuple[int, ...]
    error_l1: Fraction

    @property
    def label_bits(self) -> int:
        return len(self.weights).bit_length() - 1

    @property
    def size(self) -> int:
        return len(self.weights) << self.coin_bits

    def sample(self, address: int) -> int:
        """Decode address j + r*u, with row j and coin u."""
        _natural(address, "address")
        if address >= self.size:
            raise ValueError("address outside the uniform register")
        u, j = divmod(address, len(self.weights))
        return j if u < self.keep[j] else self.alias[j]


def make_table(weights: Sequence[int], coin_bits: int) -> Table:
    """Apportion uniform addresses by largest remainder, then pack them into rows.

    For r labels this takes O(r log r) comparisons and O(r) integers. Integer
    widths depend on the input weights and coin precision. No step enumerates
    the 2**coin_bits coin values.
    """
    _natural(coin_bits, "coin_bits")
    if not isinstance(weights, Sequence):
        raise ValueError("weights must be an ordered sequence")
    weights = tuple(weights)
    r = len(weights)
    if not r or r & (r - 1):
        raise ValueError("the number of weights must be a positive power of two")
    for weight in weights:
        _natural(weight, "weight")
    total = sum(weights)
    if not total:
        raise ValueError("at least one weight must be positive")

    capacity = 1 << coin_bits
    size = r * capacity
    quotas = [divmod(size * w, total) for w in weights]
    counts = [q for q, _ in quotas]
    # Stable sorting preserves increasing label order on tied remainders.
    order = sorted(range(r), key=lambda j: -quotas[j][1])
    for j in order[:size - sum(counts)]:
        counts[j] += 1
    error = sum(abs(c * total - w * size) for c, w in zip(counts, weights))

    # Each pairing fills one underfull row from an overfull donor. The mass
    # left to pack is always capacity times the number of remaining rows.
    remaining = counts.copy()
    small = [j for j, c in enumerate(counts) if c < capacity]
    large = [j for j, c in enumerate(counts) if c > capacity]
    keep = [capacity] * r
    alias = list(range(r))
    while small:
        j, donor = small.pop(), large.pop()
        keep[j] = remaining[j]
        alias[j] = donor
        remaining[donor] -= capacity - keep[j]
        if remaining[donor] < capacity:
            small.append(donor)
        elif remaining[donor] > capacity:
            large.append(donor)

    return Table(weights, coin_bits, tuple(counts), tuple(keep), tuple(alias),
                 Fraction(error, size * total))


def suffix_cubes(start: int, p: int) -> tuple[tuple[int, int], ...]:
    """Partition [start, 2**p) into aligned (base, free_low_bits) intervals.

    Each pair (x, k) covers [x, x + 2**k). Adding the lowest set bit to
    a positive x increases its number of trailing zeros, giving at most p
    intervals. A start of zero covers the entire register in one interval.
    """
    _natural(start, "start")
    _natural(p, "p")
    stop = 1 << p
    if start > stop:
        raise ValueError("start exceeds the end of the coin register")
    cubes = []
    while start < stop:
        width = (start & -start) or stop
        cubes.append((start, width.bit_length() - 1))
        start += width
    return tuple(cubes)
