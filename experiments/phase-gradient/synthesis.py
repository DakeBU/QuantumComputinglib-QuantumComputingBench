"""Approximate one Fourier factor, then synthesize its padded dyadic vector."""
from math import isqrt

from gates import inverse, mcx


def natural(x):
    if type(x) is not int or x < 0:
        raise ValueError("expected a nonnegative integer")
    return x


def digits(k, bits):
    """Gaussian numerators at scale 2^bits, with the factor qubit at local bit 0."""
    if natural(k) < 4 or natural(bits) < 1:
        raise ValueError("use exact gates through k=3 and at least one fractional bit")
    scale = 1 << bits
    grid = scale*scale
    # Bracket cos(2 pi / 2^(k-1)) with denominator grid. Start at cos(pi/2).
    lo = hi = 0
    for _ in range(3, k):
        lo = isqrt((grid+lo)*grid//2)
        r = (grid+hi)*grid//2
        hi = 1+isqrt(r-1)
    # Each retained magnitude is a lower approximation.
    a = isqrt(grid//2)
    b = isqrt((grid+lo)//4)
    c = isqrt((grid-hi)//4)
    vector = [(a, 0), (b, c)]
    deficit = grid-a*a-b*b-c*c
    if deficit < 0:
        raise ArithmeticError("magnitude enclosure failed")
    # A base-four digit at place r gives that many copies of (2^r)^2.
    unit = 1
    while deficit:
        deficit, count = divmod(deficit, 4)
        vector.extend([(unit, 0)]*count)
        unit *= 2
    size = 1 << (len(vector)-1).bit_length()
    return tuple(vector + [(0, 0)]*(size-len(vector)))


def _condition(label, data, target, scratch):
    """Flip target exactly on one specified assignment of data."""
    flips = tuple(("x", w) for i, w in enumerate(data) if not (label >> i) & 1)
    return flips + mcx(data, target, scratch) + flips


def _phase(index, turns, data, scratch):
    op = (None, "s", "z", "sdg")[turns % 4]
    if op is not None:
        compute = _condition(index, data, scratch[0], scratch[1:])
        yield from compute
        yield op, scratch[0]
        yield from inverse(compute)


def _others(label, skip, data):
    # Delete the target position from a packed little-endian assignment.
    low = (1 << skip)-1
    return (label & low) | ((label >> (skip+1)) << skip), data[:skip]+data[skip+1:]


def pair_map(a, b, data, scratch):
    """Apply exp(-i pi/4) H to the ordered pair a<b, identity elsewhere."""
    data, scratch = _registers(data, scratch)
    if not natural(a) < natural(b) < 1 << len(data):
        raise ValueError("expected an increasing pair of basis indices")
    target = (a ^ b).bit_length()-1
    # Move b next to a, staying entirely in the target-one half.
    path = []
    for i in range(target):
        if (a ^ b) & (1 << i):
            value, controls = _others(b, i, data)
            path.extend(_condition(value, controls, data[i], scratch))
            b ^= 1 << i
    yield from path
    value, controls = _others(a, target, data)
    flag = scratch[0]
    compute = _condition(value, controls, flag, scratch[1:])
    yield from compute
    yield "tdg", flag
    yield "ch", flag, data[target]
    yield from inverse(compute)
    yield from inverse(path)


def _reduce(vector, bits, data, scratch):
    """Map the exact Gaussian vector to literal |0> with zero scratch."""
    # Change denominator 2^p to (1+i)^(2p) by a common i^p numerator rotation.
    nums = list(vector)
    for _ in range(bits % 4):
        nums = [(-y, x) for x, y in nums]
    for _ in range(2*bits):
        odd = []
        for i, (x, y) in enumerate(nums):
            if (x+y) % 2:
                odd.append(i)
            else:
                # This entry is already divisible by 1+i.
                nums[i] = ((x+y)//2, (y-x)//2)
        if len(odd) % 2:
            raise ArithmeticError("unpaired odd norm")
        for a, b in zip(odd[::2], odd[1::2], strict=True):
            x, y = nums[a]
            u, v = nums[b]
            if (x-u) % 2:
                yield from _phase(b, 1, data, scratch)
                u, v = -v, u
            yield from pair_map(a, b, data, scratch)
            # Divide the sum and difference by (1+i)^2 = 2i.
            nums[a] = ((y+v)//2, -(x+u)//2)
            nums[b] = ((y-v)//2, -(x-u)//2)
    occupied = [i for i, z in enumerate(nums) if z != (0, 0)]
    if len(occupied) != 1:
        raise ArithmeticError("integer vector must have a single unit")
    i = occupied[0]
    turns = ((1, 0), (0, 1), (-1, 0), (0, -1)).index(nums[i])
    yield from _phase(i, -turns, data, scratch)
    for j, w in enumerate(data):
        if i & (1 << j):
            yield "x", w


def _registers(data, scratch):
    data, scratch = tuple(data), tuple(scratch)
    if not data:
        raise ValueError("register size mismatch")
    if len(scratch) < max(1, len(data)-1):
        raise ValueError("need clean scratch for the equality flag and ladder")
    wires = data+scratch
    if any(type(i) is not int or i < 0 for i in wires) or len(wires) != len(set(wires)):
        raise ValueError("expected distinct nonnegative wire indices")
    return data, scratch


def synthesize(vector, bits, data, scratch):
    """Prepare the given Gaussian numerators divided by 2^bits, in little-endian order."""
    data, scratch = _registers(data, scratch)
    if len(vector) != 1 << len(data):
        raise ValueError("register size mismatch")
    if any(not isinstance(z, (tuple, list)) or len(z) != 2 or
           any(type(c) is not int for c in z) for z in vector):
        raise ValueError("expected Gaussian integer pairs")
    if sum(x*x+y*y for x, y in vector) != 1 << (2*natural(bits)):
        raise ValueError("Gaussian vector is not normalized")
    return inverse(_reduce(tuple(map(tuple, vector)), bits, data, scratch))
