"""Compare DV and CV budgets. No circuit is sent to hardware."""
from fractions import Fraction as F

from bridge import Axis, Faults, bound, emitted


if __name__ == "__main__":
    print("width  DV cap  ramps  mode phases  state bound  mean number cap  Fock addend")
    for width in (6, 10, 14, 18, 24, 48):
        axis = Axis(width, 2, F(width, 4))
        c = bound(axis, 1 << 24)
        r = c.resources
        print(width, r.exact_real_gate_cap, r.ramps, r.mode_phases,
              *(f"{float(x):.7g}" for x in (c.total, c.mean_number, c.project()[1]-c.total)))

    axis = Axis(10, 1, F(5, 2))
    gates, c = emitted(axis, 1 << 24)
    print("literal DV gates", len(gates), "column bound", float(c.dv_column))
    print("with ideal conversion", float(c.total))
    errors = Faults(chip=F(1, 10000), log_scale=F(1, 10000), per_shift=F(1, 10**8),
                    threshold_offset=F(1, 1000), per_ramp=F(1, 10**7),
                    per_interval=F(1, 10000))
    c = bound(axis, 1 << 24, errors, gates=gates)
    print("with illustrative fault budgets", float(c.total))
