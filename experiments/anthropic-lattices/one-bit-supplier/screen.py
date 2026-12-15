"""Bounded falsification of onebit-trace-v1; no proof or synthesis claim."""

import argparse
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np
from qiskit import qasm3
from qiskit.quantum_info import Statevector


WIDTHS = range(9)
ATOL = 1e-12


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def parse_trace(raw):
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    if not isinstance(obj, dict) or obj.keys() != {"schema", "circuits"}:
        raise ValueError("expected exactly schema and circuits")
    cases = obj["circuits"]
    if (obj["schema"] != "onebit-trace-v1" or not isinstance(cases, list)
            or len(cases) != len(WIDTHS)):
        raise ValueError("expected onebit-trace-v1, widths 0 through 8")
    for g, case in enumerate(cases):
        if not isinstance(case, dict) or case.keys() != {"width", "gates"}:
            raise ValueError(f"case {g}: expected exactly width and gates")
        if type(case["width"]) is not int or case["width"] != g:
            raise ValueError(f"case {g}: wrong width")
        # Contract E is a structural check only. Replay uses the input rows.
        expected = [["ry", g - 1, 1, 2]] if g else []
        for t in reversed(range(g - 1)):
            expected.extend([["ry", t, 1, 4], ["cx", t + 1, t]] * 2)
        gates = case["gates"]
        if not isinstance(gates, list) or len(gates) != len(expected):
            raise ValueError(f"width {g}: wrong gate count")
        for i, (row, want) in enumerate(zip(gates, expected)):
            # JSON booleans and floats can compare equal to integers.
            if row != want or any(type(x) is not int for x in row[1:]):
                raise ValueError(f"width {g}, gate {i}: expected {want}, got {row!r}")
    return [case["gates"] for case in cases]


def law_column(g):
    """Contract A: reserve a fair coin at every step, discarding unused coins."""
    counts = np.zeros(1 << g, dtype=int)
    for tape in itertools.product((0, 1), repeat=g):
        prev = word = 0
        for coin in tape:
            prev = 0 if prev else coin
            word = 2 * word + prev  # append at the low end; first word bit is MSB
        counts[word] += 1
    return np.sqrt(counts / (1 << g))


def load_qasm(g, gates):
    lines = ['OPENQASM 3.0;', 'include "stdgates.inc";']
    if g:
        lines.append(f"qubit[{g}] q;")
    for row in gates:
        match row:
            case ["ry", t, n, d]:
                lines.append(f"ry({n}*pi/{d}) q[{t}];")
            case ["cx", c, t]:
                lines.append(f"cx q[{c}], q[{t}];")
            case _:
                raise ValueError(f"unsupported gate: {row!r}")
    return qasm3.loads("\n".join(lines) + "\n")


def check_replay(g, gates, circuit):
    if (circuit.num_qubits, circuit.num_clbits, circuit.global_phase) != (g, 0, 0):
        raise ValueError(f"width {g}: register or phase mismatch")
    tail = max(0, g - 1)
    counts = Counter(ry=g + tail, cx=2 * tail)
    if Counter(circuit.count_ops()) != counts or circuit.size() != g + 3 * tail:
        raise ValueError(f"width {g}: loaded gate counts differ from contract F")
    if circuit.depth() > g + 3 * tail:
        raise ValueError(f"width {g}: depth exceeds contract F")
    for i, (row, inst) in enumerate(zip(gates, circuit.data, strict=True)):
        wires = [circuit.find_bit(q).index for q in inst.qubits]
        op = inst.operation
        if row[0] == "ry":
            want_wires, params = [row[1]], [row[2] * math.pi / row[3]]
        else:
            want_wires, params = row[1:], []
        if op.name != row[0] or wires != want_wires or op.params != params:
            raise ValueError(f"width {g}, gate {i}: QASM round-trip mismatch")


def column_error(circuit, expected):
    actual = Statevector.from_instruction(circuit).data
    if actual.shape != expected.shape or not np.isfinite(actual).all():
        raise ValueError("invalid statevector")
    errors = np.abs(actual - expected)  # no phase alignment or squaring
    j = int(errors.argmax())
    return j, float(errors[j])


def check_discriminators(gates):
    """Mutate width two *after* structural checks to exercise the semantic test."""
    reverse = [
        [op, 1 - q, *args] if op == "ry" else [op, 1 - q, 1 - args[0]]
        for op, q, *args in gates
    ]
    phase = [row.copy() for row in gates]
    phase[0][2] = -1  # negate the |10> amplitude only; probabilities unchanged
    polarity = [row.copy() for row in gates]
    polarity[3][2] = -1  # RY angles now (0, pi/2) instead of (pi/2, 0)
    shifted = load_qasm(2, gates)
    shifted.global_phase = math.pi / 2
    mutants = {
        "endian": load_qasm(2, reverse),
        "relative sign": load_qasm(2, phase),
        "polarity": load_qasm(2, polarity),
        "global i": shifted,
    }
    for name, circuit in mutants.items():
        j, err = column_error(circuit, law_column(2))
        if err <= ATOL:
            raise ValueError(f"failed to detect {name} mutation")
        print(f"expected rejection: {name}, width=2 j={j} error={err:.6g}")


def screen(raw):
    traces = parse_trace(raw)
    print(f"trace SHA-256: {hashlib.sha256(raw).hexdigest()}")
    for g, gates in enumerate(traces):
        circuit = load_qasm(g, gates)
        check_replay(g, gates, circuit)
        j, err = column_error(circuit, law_column(g))
        if err > ATOL:
            raise ValueError(f"width {g}, j={j}: amplitude error {err} > {ATOL}")
        counts = circuit.count_ops()
        print(f"width={g} ry={counts.get('ry', 0)} cx={counts.get('cx', 0)} "
              f"depth={circuit.depth()} max_abs_error={err:.6g}")
    check_discriminators(traces[2])
    print("PASS: finite first-column screen only")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path, help="JSON emitted by Trace.lean")
    args = parser.parse_args()
    try:
        screen(args.trace.read_bytes())
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
