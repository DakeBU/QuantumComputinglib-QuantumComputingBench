"""Reproduce the worked examples. The table formats rational bounds as decimals."""
from fractions import Fraction as F
from math import ceil

from guarantee import design
from walsh import Series


def examples():
    g = Series(3, {0: 2, 1: -1, 4: F(1, 10)})
    for eps in (F(1, 100), F(1, 10000)):
        yield "three-term", eps, design(g, eps)
    xs = [F(i, 256) for i in range(256)]
    f = [(4*x*(1-x))**16 for x in xs]
    reference = Series.samples(8, f)
    eps = F(1, 100)
    for label, series in (("left-128", Series.samples(8, f[::2])),
                          ("top-32", reference.top(32))):
        yield label, eps, design(series, eps, reference=reference)


if __name__ == "__main__":
    print("profile eps d tau bits error p_low p_high policy rounds gates depth_upper "
          "attempt_p_low expected_gates_ceiling capped_trials")
    for label, eps, plan in examples():
        for policy, run in plan.costs(failure=F(1, 100)).items():
            print(label, eps, f"{float(plan.target_relative):.6g}", f"{float(plan.tau):.6g}",
                  plan.angle_bits, f"{float(plan.infidelity):.6g}", f"{float(plan.success_low):.6g}",
                  f"{float(plan.success_high):.6g}", policy, run["rounds"], run["gates"],
                  run["depth_upper"], f"{float(run['success_lower']):.6g}",
                  ceil(run["expected_gates_upper"]), run["capped_trials"])
