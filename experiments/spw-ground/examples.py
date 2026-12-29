"""Symbolic preparation budgets on the same Hamiltonian in two modes."""
from fractions import Fraction as F

from filter_plan import Chain, plan


def sample(n):
    # The one-body radii are exactly 17/16.
    return Chain([F(15, 16)]*n, [F(1, 2)]*(n-1), [F(1, 2)]*n)


if __name__ == "__main__":
    print("sites mode gap_floor trial_population_floor steps success_floor loss_cap attempts gates")
    for n in (2, 4, 8, 16, 32, 64):
        for tilted in (False, True):
            label = "tilted" if tilted else "path"
            try:
                result = plan(sample(n), F(1, 100), F(1, 100), tilted=tilted)
            except ValueError as exc:
                print(n, label, "unresolved", exc)
                continue
            p = result.promise
            print(n, label, f"{float(p.gap):.5g}", f"{float(p.population):.5g}",
                  result.steps, f"{float(result.success):.5g}", f"{float(result.infidelity):.5g}",
                  result.attempts, result.gate_cap)
