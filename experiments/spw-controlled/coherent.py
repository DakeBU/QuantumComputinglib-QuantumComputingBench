"""Coherent modular shifts of a signed Hermite column with one shared carry."""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "spw-structured"))
try:
    from structured import Axis, Layout, round_angles
    from trace_certificate import certify, emit
finally:
    sys.path.pop(0)


def _width(m):
    if type(m) is not int or m <= 0:
        raise ValueError("width must be a positive integer")


def ripple(m):
    """Chronological CX/CCX circuit on data, addend, one initially zero bit."""
    _width(m)
    # Low to high. The current addend wire receives the carry.
    for i in range(m-1):
        a, x, c = m+i, i, m+i-1 if i else 2*m
        yield "cx", a, x
        yield "cx", a, c
        yield "ccx", c, x, a
    yield "cx", 2*m-1, m-1
    if m > 1:
        yield "cx", 2*m-2, m-1
    # Undo the carry calculation while writing the sum in place of x.
    for i in reversed(range(m-1)):
        a, x, c = m+i, i, m+i-1 if i else 2*m
        yield "ccx", c, x, a
        yield "cx", a, c
        yield "cx", c, x


def _toffoli(a, b, t):
    """Exact CCX, including the relative phases on all eight inputs."""
    yield "h", 0, t
    for wire in (a, b, t):
        yield "t", 0, wire
    # The parity on t visits b+t, a+b+t, a+t, t over the binary field.
    for control, phase in ((b, "tdg"), (a, "t"), (b, "tdg"), (a, None)):
        yield "cx", control, t
        if phase:
            yield phase, 0, t
    yield "cx", a, b
    yield "tdg", 0, b
    yield "cx", a, b
    yield "h", 0, t


def suffix(m):
    """Full physical suffix. All integer positions are little endian."""
    for gate in ripple(m):
        if gate[0] == "cx":
            yield gate
        else:
            yield from _toffoli(*gate[1:])
    # Apply the phase to the sum, with the addend restored.
    for i in range(m):
        yield "h", 0, i
        yield "cx", m+i, i
        yield "h", 0, i


def resources(axis: Axis):
    layout = Layout([axis]).symbolic()
    m = axis.width
    ccx = 2*(m-1)
    cx = 1 if m == 1 else 4*(m-1)+2
    fixed = {"cx": cx+6*ccx+m, "h": 2*ccx+2*m, "t": 4*ccx, "tdg": 3*ccx}
    return dict(data=m, parameter=m, clean_work=layout["clean_work"],
                ripple_ccx=ccx, ripple_cx=cx, suffix=fixed,
                ideal_gates_at_most=layout["gates_at_most"]+sum(fixed.values()))


def _place(wire, m):
    return wire if wire < m else wire+m


def _unplace(wire, m):
    if type(wire) is not int or m <= wire < 2*m:
        raise ValueError("base preparation may not use the parameter")
    return wire if wire < m else wire-m


def _map(gate, m, move):
    kind, operand, target = gate
    if kind == "cx":
        operand = move(operand, m)
    elif kind != "ry":
        raise ValueError("expected RY/CX preparation")
    return kind, operand, move(target, m)


def compile_family(axis: Axis, angle_bits=None):
    """Build the numerical trace once, independently of the parameter value."""
    gates, _ = emit(Layout([axis]))
    if angle_bits is not None:
        gates, _ = round_angles(gates, angle_bits)
    m = axis.width
    return tuple(_map(gate, m, _place) for gate in gates) + tuple(suffix(m))


def inverse(gates):
    """Adjoint of a compiled stream, in chronological order."""
    out = []
    for kind, operand, target in reversed(gates):
        if kind == "ry":
            operand = -operand
        elif kind in ("t", "tdg"):
            kind = "tdg" if kind == "t" else "t"
        elif kind not in ("cx", "h"):
            raise ValueError("unknown gate")
        out.append((kind, operand, target))
    return tuple(out)


def action_bound(axis: Axis, gates, bits=60):
    """Uniform operator bound on the whole zero-data, clean-work input subspace."""
    gates = tuple(gates)
    m = axis.width
    expected = tuple(suffix(m))
    cut = len(gates)-len(expected)
    if cut < 0 or any(type(g) is not tuple or len(g) != 3
                      or type(g[1]) is not int or type(g[2]) is not int
                      or g != ref for g, ref in zip(gates[cut:], expected)):
        raise ValueError("the exact signed shift suffix is required")
    raw = tuple(_map(gate, m, _unplace) for gate in gates[:cut])
    return certify(Layout([axis]), raw, bits=bits)


if __name__ == "__main__":
    example = Axis(5, 1, Fraction(2, 3))
    program = compile_family(example, 32)
    bound = action_bound(example, program, bits=64)
    print(resources(example))
    print(dict(Counter(g[0] for g in program)))
    print(float(bound.total), bound.total <= Fraction(1, 10**8))
