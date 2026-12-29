"""Matched width/depth runs. Decimal output is for display only."""
from fractions import Fraction as F

from diagonal import compile_filter, design
from metrics import certify, uniform_retries


def main():
    data = list(range(-29, 35))
    print("64 entries, m=5, bits=8, alpha=1, uniform input, all-to-all")
    print("lanes width gates depth T expected_gates_upper expected_depth_upper limit")
    for lanes in (1, 2, 3, 4, 8):
        p = compile_filter(data, 5, 8, lanes=lanes)
        run = uniform_retries(p, F(1, 100))
        cost = run["per_attempt"]
        print(lanes, p.width, cost["gates"], cost["depth"], cost["t_count"],
              run["expected_gates_upper"], run["expected_depth_upper"], run["attempt_limit"])
    results = certify(p)
    print("ideal_success", results["ideal_success"])
    for key in ("normalized_error", "scaled_error", "success", "infidelity", "expected_attempts"):
        print(key, *(f"{float(x):.15f}" for x in results[key]))

    print("4 entries, tolerance 1/4, uniform input, all-to-all")
    print("scope m bits width gates depth T")
    for scope in ("column", "block"):
        p = design([1, -2, 0, 2], F(1, 4), scope=scope)
        c = p.costs(uniform=True)
        print(scope, p.phase.m, p.phase.bits, p.width, c["gates"], c["depth"], c["t_count"])


if __name__ == "__main__":
    main()
