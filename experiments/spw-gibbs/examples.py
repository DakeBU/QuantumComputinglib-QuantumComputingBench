"""Resource caps for the cold, even, zero-field path. No dense arrays."""
from fractions import Fraction as F

from thermal import XX, plan


if __name__ == "__main__":
    print("n  k  bits  Givens  Z  resets  fair_bits  mixing  thermal  rotations")
    for n in (4, 8, 16, 32):
        chain = XX(n, 0, 1, 4*n)
        for direct in (True, False):
            p = plan(chain, F(1, 100), direct=direct)
            e = p.errors()
            assert sum(e.values()) <= F(1, 100)
            print(n, p.k or "-", p.bits, *p.cost.values(),
                  *(f"{float(e[key]):.4g}" for key in ("mixing", "thermal", "rotations")))
