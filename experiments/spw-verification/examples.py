"""Exact preflight figures and a complete synthetic run with known fidelity."""
from fractions import Fraction as F
from random import Random

from path_state import PathState
from witness import Protocol


def synthetic(plan, seed):
    """Mixture of the target with a fixed orthogonal graph-basis state.

    Every record is a parity fixture. The packed bits encode its sign only.
    This is not a sample of the full local bit-string distribution.
    """
    rng = Random(seed)
    for _ in range(plan.shots):
        # Choose the input *before* generating its fresh setting.
        y = int(rng.randrange(4) == 0)
        ticket = plan.draw(rng.getrandbits)
        setting = plan.protocol.setting(ticket)
        parity = ((setting.word & y).bit_count() & 1) ^ (setting.sign < 0)
        for i, axis in enumerate(setting.axes):
            if axis != "I":
                rate = plan.protocol.rates[i]["XYZ".index(axis)]
                parity ^= rng.randrange(rate.denominator) < rate.numerator
        bit = setting.mask & -setting.mask
        yield ticket, bit if parity else 0


def main():
    print("sites, flip probability, scale, copies, expected H, expected S-dagger, expected reads")
    for n in (4, 16, 32, 64, 256):
        state = PathState([0]*n, (1 << (n-1))-1)
        for rate in (0, F(1, 100), F(1, 20)):
            p = Protocol(state, rate)
            plan = p.plan(F(1, 20), F(1, 20))
            means = p.mean_actions()
            print(n, rate, round(float(p.scale), 6), plan.shots,
                  *(round(float(means[k]), 5) for k in ("h", "sdg", "reads")), sep=", ")
    p = Protocol(PathState([3, 1, 2, 1, 0], 13), F(1, 100))
    plan = p.plan(F(1, 20), F(1, 20))
    result = plan.estimate(synthetic(plan, 20261229))
    print("Synthetic population fidelity", F(3, 4))
    print("Copies", plan.shots, "estimate", float(result.point))
    print("Interval endpoints", float(result.lower), float(result.upper))


if __name__ == "__main__":
    main()
