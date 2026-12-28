"""MSB-first paired cores for a Walsh-signed modular shift of a Hermite grid."""
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "spw-structured"))
try:
    from grid_certificate import certified_axis
finally:
    sys.path.pop(0)


def _slice(core, pair, first, last):
    """Lift one binary slice choice to a paired slice with a borrow bond."""
    a, j = divmod(pair, 2)
    left, right = len(core[0]), len(core[0][0])
    height = left if first else 2*left
    width = right if last else 2*right
    matrix = [[Fraction(0)] * width for _ in range(height)]

    # The LSB on the right receives borrow zero. The MSB on the left
    # discards its outgoing borrow, giving modular subtraction.
    for incoming in ((0,) if last else (0, 1)):
        raw = j - a - incoming
        outgoing = int(raw < 0)
        digit = raw + 2*outgoing
        start = 0 if first else outgoing*left
        for i, row in enumerate(core[digit]):
            matrix[start+i][incoming*right:(incoming+1)*right] = (
                [-x for x in row] if a and j else row
            )
    return matrix


def joint_axis(m: int, k: int, length: Fraction, bits: int):
    """Return (cores, uniform unnormalized sample error <= 2^-bits).

    Multiply cores[site][2*a_bit+j_bit] from most to least significant.
    The scalar approximates (-1)^popcount(a & j) times the one-axis sample
    at (j-a) mod 2^m. Internal dimensions are at most 2*(2*k+5).
    """
    base, allowance = certified_axis(m, k, length, bits)
    cores = [[_slice(core, pair, site == 0, site == m-1) for pair in range(4)]
             for site, core in enumerate(base)]
    return cores, allowance
