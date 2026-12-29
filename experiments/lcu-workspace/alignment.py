"""Align two explicit sampler lists and compile the address permutation."""
from collections import defaultdict, deque
from collections.abc import Sequence

from lcu import _match


def _indices(values):
    if not isinstance(values, Sequence) or isinstance(values, str):
        raise ValueError("expected an ordered sequence of indices")
    values = tuple(values)
    if any(type(x) is not int or x < 0 for x in values):
        raise ValueError("expected nonnegative integer indices")
    return values


def align(f, g):
    """Maximize the number of addresses a with f[a] == g[permutation[a]].

    Pairing occurrences in address order attains the smaller multiplicity
    for every label. Pair the remaining addresses in increasing order.
    """
    f, g = _indices(f), _indices(g)
    n = len(f)
    if len(g) != n or not n or n & (n - 1):
        raise ValueError("sampler lengths must equal the same positive power of two")

    available = defaultdict(deque)
    for b, label in enumerate(g):
        available[label].append(b)
    used = bytearray(n)
    permutation = [-1] * n
    for a, label in enumerate(f):
        if available[label]:
            b = available[label].popleft()
            used[b] = 1
            permutation[a] = b
    remaining = (b for b in range(n) if not used[b])
    return tuple(next(remaining) if b == -1 else b for b in permutation)


def _transpose(x, y, address, scratch):
    """Swap two addresses along a low-bit-first path and restore its interior."""
    path = []
    while x != y:
        difference = x ^ y
        mask = difference & -difference
        i = mask.bit_length() - 1
        # Remove bit i from the control value as well as the wire sequence.
        value = (x & (mask - 1)) | ((x >> (i + 1)) << i)
        path.append((i, value))
        x ^= mask
    for i, value in path + path[-2::-1]:
        controls = address[:i] + address[i+1:]
        yield from _match(controls, value, address[i], scratch)


def _cycles(permutation, address, scratch):
    seen = bytearray(len(permutation))
    for root in range(len(permutation)):
        if seen[root]:
            continue
        # In chronological order, (a b), (a c), ... implement (a b c ...).
        seen[root] = 1
        b = permutation[root]
        while b != root:
            yield from _transpose(root, b, address, scratch)
            seen[b] = 1
            b = permutation[b]


def permutation_gates(permutation, address, scratch=()):
    """Emit X, CX and CCX gates mapping little-endian a to permutation[a].

    A k-bit address requires max(0, k-3) clean scratch wires, restored on exit.
    Validate and snapshot all inputs before returning the gate iterator.
    """
    permutation = _indices(permutation)
    address, scratch = _indices(address), _indices(scratch)
    n = len(permutation)
    if n != 1 << len(address) or len(set(permutation)) != n or max(permutation) >= n:
        raise ValueError("expected a permutation of the entire address register")
    wires = address + scratch
    if len(set(wires)) != len(wires):
        raise ValueError("address and scratch wires must all be distinct")
    if len(scratch) < len(address) - 3:
        raise ValueError("insufficient clean scratch for address permutation")
    return _cycles(permutation, address, scratch)
