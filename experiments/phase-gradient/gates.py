"""Chronological logical gates, literal Clifford+T lowering and line routing."""

_ARITY = {"x": 1, "h": 1, "z": 1, "s": 1, "sdg": 1, "t": 1, "tdg": 1,
          "cx": 2, "ch": 2, "ccx": 3}
_ADJOINT = {"s": "sdg", "sdg": "s", "t": "tdg", "tdg": "t"}


def _wires(wires):
    if any(type(w) is not int or w < 0 for w in wires) or len(set(wires)) != len(wires):
        raise ValueError("expected distinct nonnegative integer wires")


def _checked(trace):
    for gate in trace:
        if (not isinstance(gate, (tuple, list)) or not gate or not isinstance(gate[0], str)
                or _ARITY.get(gate[0]) != len(gate)-1):
            raise ValueError("unknown gate or wrong arity")
        _wires(gate[1:])
        yield tuple(gate)


def inverse(trace):
    """Return an explicit reverse-adjoint trace, including all phase signs."""
    return tuple((_ADJOINT.get(op, op), *wires)
                 for op, *wires in reversed(tuple(_checked(trace))))


def mcx(controls, target, scratch=()):
    """Use the first max(0,k-2) clean scratch wires and restore them all."""
    controls, scratch = tuple(controls), tuple(scratch)
    _wires(controls + (target,) + scratch)
    n = len(controls)
    if len(scratch) < n-2:
        raise ValueError("insufficient clean scratch")
    if n == 0:
        return (("x", target),)
    if n == 1:
        return (("cx", controls[0], target),)
    ladder = []
    carry = controls[0]
    for i in range(1, n-1):
        ladder.append(("ccx", carry, controls[i], scratch[i-1]))
        carry = scratch[i-1]
    return (*ladder, ("ccx", carry, controls[-1], target), *reversed(ladder))


def lower(trace):
    """Expand CCX and CH to unitary primitives without dropping relative phases."""
    for g in _checked(trace):
        if g[0] == "ccx":
            # Match PrimitiveMacros.lean, primitiveCCXMiddle and primitiveCCXProgram.
            _, a, b, t = g
            yield from (("h", t), ("cx", b, t), ("tdg", t), ("cx", a, t),
                        ("t", t), ("cx", b, t), ("tdg", t), ("cx", a, t),
                        ("t", b), ("t", t), ("cx", a, b), ("t", a),
                        ("tdg", b), ("cx", a, b), ("h", t))
        elif g[0] == "ch":
            # B = S H T H S† = exp(i pi/8) Ry(pi/4), so B† X B = H.
            _, c, t = g
            yield from (("sdg", t), ("h", t), ("t", t), ("h", t), ("s", t),
                        ("cx", c, t),
                        ("sdg", t), ("h", t), ("tdg", t), ("h", t), ("s", t))
        else:
            yield g


def _swap(a, b):
    return (("cx", a, b), ("cx", b, a), ("cx", a, b))


def line(trace):
    """Route lowered gates on a bidirectional line, restoring each wire placement."""
    for g in _checked(trace):
        if len(g) == 2:
            yield g
        elif g[0] == "cx":
            _, control, target = g
            step = 1 if control < target else -1
            neighbor = target-step
            path = range(control, neighbor, step)
            for wire in path:
                yield from _swap(wire, wire+step)
            yield "cx", neighbor, target
            for wire in reversed(path):
                yield from _swap(wire, wire+step)
        else:
            raise ValueError("lower logical gates before routing")


def tally(width, trace):
    """Count listed gates and ASAP depth with unit durations and no wire overlap."""
    if type(width) is not int or width < 0:
        raise ValueError("invalid circuit width")
    counts, ready = {}, {}
    for gate in _checked(trace):
        op, wires = gate[0], gate[1:]
        if max(wires) >= width:
            raise ValueError("wire outside circuit width")
        end = 1+max(ready.get(wire, 0) for wire in wires)
        for wire in wires:
            ready[wire] = end
        counts[op] = counts.get(op, 0)+1
    return dict(gates=sum(counts.values()), depth=max(ready.values(), default=0),
                counts=counts, t_count=counts.get("t", 0)+counts.get("tdg", 0))
