"""Reproduce the complete-circuit resource examples without simulating a state."""
from fractions import Fraction

from gradient import bits_for, build


def main():
    print("m p uses width all_gates all_depth T line_gates line_depth error_squared")
    for m in (3, 4, 5):
        supplier = (("cx", 0, m+1), ("cx", m+1, 1))
        p = bits_for(m, Fraction(1, 8))
        circuit = build(1, m, 1, supplier, bits=p)
        for uses in (1, 8):
            cost = circuit.costs(uses, between=[("h", 0)])
            routed = circuit.costs(uses, between=[("h", 0)], topology="line")
            print(m, p, uses, circuit.width, cost["gates"], cost["depth_upper"],
                  cost["t_count"], routed["gates"], routed["depth_upper"], circuit.error2())


if __name__ == "__main__":
    main()
