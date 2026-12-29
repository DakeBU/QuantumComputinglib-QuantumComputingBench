"""Coherent address removal, in units of one grid step from the first node."""
from fractions import Fraction as F
import math


def _size(width):
    if type(width) is not int or width < 1:
        raise ValueError("positive integer width required")
    return 1 << width


def translations(width):
    """Yield (wire, displacement/h), with None for the unconditional shift."""
    n = _size(width)
    yield None, -(n//2)
    for wire in range(width):
        yield wire, 1 << wire


def ramps(width):
    """Yield (wire, threshold) for a sequence of Lipschitz controlled X ramps."""
    for j in range(1, _size(width)):
        mask = j ^ (j-1)
        for wire in range(mask.bit_length()):
            yield wire, F(2*j-1, 2)


def erase(width, j, coordinate, *, offset=F(0)):
    """Qubit factors on a single path at x=x_0+coordinate*h.

    The ramp interval has width h/4. The optional common shift uses grid
    units, unlike the absolute error budget in bridge.Faults.
    """
    if type(j) is not int or not 0 <= j < _size(width):
        raise ValueError("invalid address")
    if any(type(x) not in (int, F) for x in (coordinate, offset)):
        raise ValueError("grid coordinates must be exact rationals")
    phase = [(j >> wire) & 1 for wire in range(width)]
    for wire, threshold in ramps(width):
        t = 4*(coordinate-threshold-offset) + F(1, 2)
        phase[wire] += min(1, max(0, t))

    def amplitudes(t):
        r = t % 2
        if r == 0 or r == 1:
            return (1-int(r), int(r))
        z = complex(math.cos(math.pi*float(r)), math.sin(math.pi*float(r)))
        return ((1+z)/2, (1-z)/2)

    return tuple(map(amplitudes, phase))
