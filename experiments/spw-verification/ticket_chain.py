"""Exact classical ticket selection for positive rational factors on a binary path."""

from dataclasses import dataclass
from fractions import Fraction
from math import lcm


def _matrix(values):
    try:
        rows = tuple(tuple(row) for row in values)
    except TypeError as exc:
        raise ValueError("expected rows of eight entries") from exc
    if not rows or any(len(row) != 8 for row in rows):
        raise ValueError("expected at least one row of eight entries each")
    return rows


def _pair_sums(branches):
    """Sum over the right bit of each three-bit index."""
    return tuple(branches[j] + branches[j + 1] for j in range(0, 8, 2))


@dataclass(frozen=True, init=False, slots=True, repr=False)
class Chain:
    """Row i uses index 4*left + 2*current + right, with zero outside the path."""

    n: int
    denominator: int
    tickets: int
    total: Fraction
    _rows: tuple[tuple[int, ...], ...]
    _suffix: tuple[tuple[int, ...], ...]

    def __init__(self, tables):
        rows = []
        denominator = 1
        for row in _matrix(tables):
            if any(type(x) not in (int, Fraction) or int(x.numerator) <= 0 for x in row):
                raise ValueError("weights must be strictly positive int or Fraction")
            d = lcm(*(x.denominator for x in row))
            rows.append(tuple(int(x.numerator) * (d // int(x.denominator)) for x in row))
            denominator *= d

        # Terminal pair (s[n-1], s[n]) must end in zero. For a triple j,
        # the next pair is j & 3. Store all four conditional masses per cut.
        suffix = [(1, 0, 1, 0)]
        for row in reversed(rows):
            after = suffix[-1]
            suffix.append(_pair_sums([w * after[j & 3] for j, w in enumerate(row)]))

        # Only the first two states have s[-1] = 0.
        tickets = suffix[-1][0] + suffix[-1][1]
        object.__setattr__(self, "n", len(rows))
        object.__setattr__(self, "denominator", denominator)
        object.__setattr__(self, "tickets", tickets)
        object.__setattr__(self, "total", Fraction(tickets, denominator))
        object.__setattr__(self, "_rows", tuple(rows))
        object.__setattr__(self, "_suffix", tuple(reversed(suffix)))

    def _walk(self, s: int | None, ticket: int = 0) -> tuple[int, int, int]:
        """Follow a specified mask or locate a ticket by splitting its prefix."""
        mask = lo = pair = 0
        prefix = 1
        for i in range(self.n):
            # Setting bit i completes factor i-1. The first bit has no such factor.
            edge = self._rows[i - 1] if i else (1,) * 8
            child = 2 * (pair & 1)
            split = lo + prefix * edge[2 * pair] * self._suffix[i][child]
            bit = (s >> i) & 1 if s is not None else int(ticket >= split)
            if bit:
                lo = split
                mask |= 1 << i
            prefix *= edge[2 * pair + bit]
            pair = child + bit
        # The fixed external zero completes the last factor.
        return mask, lo, lo + prefix * self._rows[-1][2 * pair]

    def interval(self, s: int) -> tuple[int, int]:
        """Return [lo, hi) in wire-zero-first lexicographic order for mask s."""
        if type(s) is not int or s < 0 or s.bit_length() > self.n:
            raise ValueError("expected a nonnegative n-bit mask")
        _, lo, hi = self._walk(s)
        return lo, hi

    def weight(self, s: int) -> Fraction:
        """Return the original product of factors, before normalization."""
        lo, hi = self.interval(s)
        return Fraction(hi - lo, self.denominator)

    def select(self, ticket: int) -> int:
        """Return the mask containing an integer ticket in [0, tickets)."""
        if type(ticket) is not int or not 0 <= ticket < self.tickets:
            raise ValueError("ticket out of range")
        return self._walk(None, ticket)[0]

    def expect(self, costs) -> Fraction:
        """Average the sum of signed integer local costs under normalized weights."""
        costs = _matrix(costs)
        if len(costs) != self.n or any(type(c) is not int for row in costs for c in row):
            raise ValueError("expected n rows of eight integer costs each")
        moment = (0, 0, 0, 0)
        for i in reversed(range(self.n)):
            mass = self._suffix[i + 1]
            moment = _pair_sums([
                w * (moment[j & 3] + costs[i][j] * mass[j & 3])
                for j, w in enumerate(self._rows[i])
            ])
        return Fraction(moment[0] + moment[1], self.tickets)
