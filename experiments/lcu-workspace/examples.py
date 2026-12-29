"""Fixed-target comparison. Round displayed decimal bounds outwards."""
from certificate import certify
from lcu import build

WEIGHTS = (2, 4, 1, 3)
TERMS = ((0, 0, 0), (1, 0, 1), (0, 1, 3), (1, 1, 2))


def decimal_bound(value, upper):
    scaled = value * 10**7
    n = -((-scaled) // 1) if upper else scaled // 1
    return f"{n // 10**7}.{n % 10**7:07d}"


def main():
    print("mode layout flip width CCX T all_gates depth line_gates depth error_hi p_min_lo p_max_hi")
    for mode, layout, flip in (("direct", "shared", None), ("table", "shared", None),
                               ("alias", "shared", None), ("alias", "disjoint", None),
                               ("alias", "swap", None), ("alias", "shared", 0)):
        plan = build(WEIGHTS, TERMS, 3, mode=mode, placement=layout, flip_address=flip)
        logical, full, line = [plan.costs(t) for t in ("logical", "all", "line")]
        c = certify(plan)
        print(mode, layout, flip, plan.width, logical["counts"].get("ccx", 0),
              full["t_count"], full["gates"], full["depth_upper"],
              line["gates"], line["depth_upper"],
              decimal_bound(c["normalized_error"][1], True),
              decimal_bound(c["min_success"][0], False),
              decimal_bound(c["max_success"][1], True))


if __name__ == "__main__":
    main()
