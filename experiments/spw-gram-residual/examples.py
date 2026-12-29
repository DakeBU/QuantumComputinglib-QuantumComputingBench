"""Two finite-precision examples with analytical mass, independent of the audit."""
from fractions import Fraction

from residual import approximate, audit


def repeated(n, input_bits, bits):
    """The train has 2**n amplitudes. Only the two local numerators are needed."""
    q = 1 << input_bits
    if q % 8:
        raise ValueError("both slices must be exactly representable")
    dims = (1,)*(n+1)
    cores = (([[3*q//4]], [[5*q//8]]),)*n
    env = approximate(dims, cores, input_bits)
    return audit(dims, cores, env, input_bits, bits)


def main():
    # Check the scalar fixture at its minimum sufficient signed width.
    args = ((1, 1), (([[3]], [[0]]),), ([[2]], [[4]]), 2, 4)
    c = audit(*args, word_bits=14)
    print("Single core", c)
    if (c.mass_lower, c.mass_upper) != (Fraction(7, 16), Fraction(9, 16)):
        raise AssertionError("incorrect interval")

    print("length input_bits bits peak_bits lower mass upper positive_margin")
    for n, a, b in ((256, 24, 16), (256, 24, 32), (1024, 24, 32), (1024, 80, 96)):
        mass = Fraction(61, 64)**n
        c = repeated(n, a, b)
        if not c.mass_lower <= mass <= c.mass_upper:
            raise AssertionError("exact word mass outside the computed interval")
        print(n, a, b, c.peak_bits, f"{float(c.mass_lower):.7g}", f"{float(mass):.7g}",
              f"{float(c.mass_upper):.7g}", c.can_normalize)


if __name__ == "__main__":
    main()
