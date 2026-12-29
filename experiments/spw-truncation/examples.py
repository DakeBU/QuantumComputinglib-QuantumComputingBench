"""Compare two truncation choices on the same signed binary chain."""
from fractions import Fraction as F

from compress import truncate


def signed_chain(n, weight):
    """Each one contributes weight, each adjacent pair of ones a minus sign."""
    if type(n) is not int or n < 2:
        raise ValueError("at least two sites required")
    start = ([[1, 0]], [[0, weight]])
    middle = ([[1, 0], [1, 0]], [[0, weight], [0, -weight]])
    end = ([[1], [1]], [[weight], [-weight]])
    return (1,) + (2,)*(n-1) + (1,), (start,) + (middle,)*(n-2) + (end,)


def pairs(count, weight):
    """Product of |00> + weight |11> pairs in adjacent site order."""
    if type(count) is not int or count < 1:
        raise ValueError("positive number of pairs required")
    start = ([[1, 0]], [[0, weight]])
    end = ([[1], [0]], [[0], [1]])
    return (1,) + (2, 1)*count, (start, end)*count


def main():
    print("sites cap nonzero_drops bits projection_error rounded_error")
    for n in (8, 32, 128):
        for cap in (1, 2):
            data = pairs(n//2, F(1, 16))
            plan = truncate(*data, cap=cap)
            if plan.mass != F(257, 256)**(n//2):
                raise AssertionError("unexpected input mass")
            bits = plan.bits_for(F(1, 1000))
            output = plan.rounded(bits)
            print(n, cap, sum(loss > 0 for loss in plan.losses), bits,
                  f"{float(plan.infidelity):.7g}", f"{float(output.infidelity):.7g}")


    print("signed sites, cap, bits in retained mass denominator")
    for n in (4, 8, 12, 16):
        for cap in (1, 2):
            try:
                result = truncate(*signed_chain(n, F(1, 16)), cap=cap)
                print(n, cap, result.kept.denominator.bit_length())
            except OverflowError as exc:
                print(n, cap, str(exc))


if __name__ == "__main__":
    main()
