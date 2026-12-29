"""Extend distinct offsets to an in-place permutation without a dense table."""

from collections.abc import Sequence
from itertools import chain, pairwise

import shared  # Locate the two shared gate libraries.
from alignment import _indices, _transpose


def swaps(n: int, offsets: Sequence[int]) -> tuple[tuple[int, int], ...]:
    """Return a shortest chronological list of label transpositions.

    Each i below len(offsets) goes to offsets[i]. Close each open path
    separately and fix every label outside the union of sources and images.
    Storage is linear in the number of offsets, measured in label words.
    """
    if type(n) is not int or n < 0:
        raise ValueError("expected a nonnegative integer width")
    f = _indices(offsets)
    if any(y.bit_length() > n for y in f):
        raise ValueError("offset outside the word")
    if any(a == b for a, b in pairwise(sorted(f))):
        raise ValueError("offsets must be distinct")

    r = len(f)
    incoming = bytearray(r)
    for y in f:
        if y < r:
            incoming[y] = 1

    seen = bytearray(r)
    pairs = []
    # Visit path heads first, even if a smaller label occurs inside a path.
    # In the second scan each unvisited source belongs to a cycle.
    heads = (i for i in range(r) if not incoming[i])
    for root in chain(heads, range(r)):
        x = root
        while x < r and not seen[x]:
            seen[x] = 1
            x = f[x]
            if x != root:
                pairs.append((root, x))
    return tuple(pairs)


def loader(n: int, offsets: Sequence[int], word: Sequence[int],
           work: Sequence[int]) -> tuple[tuple, ...]:
    """Overwrite the little-endian word and return clean work wires to zero.

    Supply at least max(0, n-3) clean wires. The returned tuple contains
    chronological X, CX and CCX gates, including all uncomputation.
    """
    pairs = swaps(n, offsets)
    word, work = _indices(word), _indices(work)
    if len(word) != n or len(work) < max(0, n-3):
        raise ValueError("wrong word width or insufficient clean work wires")
    if len(set(word + work)) != len(word) + len(work):
        raise ValueError("word and work wires must all be distinct")
    return tuple(gate for a, b in pairs for gate in _transpose(a, b, word, work))
