"""Replay two Lean-bound lists as numeric OpenQASM 3; not a general CDF exporter."""
import json
import math
from pathlib import Path

import qiskit
from qiskit import QuantumCircuit, qasm3
from qiskit.quantum_info import Statevector

import check_library_trace as library
import replay_trace as trace

PACK = Path(__file__).resolve().parent / "qasm3"


def fixture(doc, case):
    angles = [2 * math.asin(math.sqrt(n / d)) for n, d in case["right_fractions"]]
    for kind, i, j in doc["angle_nodes_after_seven_leaves"]:
        u, v = angles[i], angles[j]
        angles.append((u + v if kind == "halfAdd" else u - v) / 2)
    circuit = QuantumCircuit(doc["width"])
    for op, i, j in doc["chronological_gates"]:
        if op == "ry":
            circuit.ry(angles[j], i)
        else:  # trace.checked has already restricted this tag to cx.
            circuit.cx(i, j)
    return circuit


def instructions(c):
    return [(i.operation.name, tuple(c.find_bit(b).index for b in i.qubits),
             tuple(float(v) for v in i.operation.params)) for i in c.data]


def check_word(c, reference):
    trace.require((c.num_qubits, c.num_clbits, float(c.global_phase)) == (3, 0, 0),
                  "wrong registers or extra global phase")
    expected, actual = instructions(reference), instructions(c)
    trace.require(len(expected) == len(actual) and dict(c.count_ops()) == {"ry": 7, "cx": 8},
                  "wrong primitive counts")
    for (name, wires, params), (op, qs, xs) in zip(expected, actual, strict=True):
        trace.require((name, wires, len(params)) == (op, qs, len(xs)) and
                      all(abs(x - y) <= 2e-14 for x, y in zip(params, xs, strict=True)),
                      "primitive order, operand or numeric angle differs")


def amplitude_error(c, target):
    amplitudes = Statevector.from_instruction(c).data
    return max(abs(z - a) for z, a in zip(amplitudes, target, strict=True))


def numeric(doc, folder):
    out = {}
    for name, case in doc["cases"].items():
        ideal_word = fixture(doc, case)
        raw = (folder / (name + ".qasm")).read_bytes()
        c = qasm3.loads(raw.decode("utf-8"))
        check_word(c, ideal_word)
        f = case["cdf"]
        target = [math.sqrt((v-u)/(f[-1]-f[0])) for u, v in zip(f[:-1], f[1:], strict=True)]
        error = amplitude_error(c, target)
        trace.require(math.isfinite(error) and error <= trace.TOL, "wrong signed column: " + name)
        row = {"file_sha256": trace.digest(raw), "max_complex_amplitude_error": float(error),
               "primitive_counts": dict(c.count_ops())}
        if name == "disjoint":
            reversal = amplitude_error(c.reverse_bits(), target)
            flipped = c.copy()
            flipped.z(0)  # changes the sign at 001 but not 110, keeping their probabilities
            phase = amplitude_error(flipped, target)
            trace.require(reversal > .7 and phase > 1, "weak wire-order or phase discriminator")
            row.update(reversed_wires_error=float(reversal), relative_sign_error=float(phase))
        out[name] = row
    return out


def main():
    # Fresh kernel binding of both fixtures and rejection of the empty-parent mutation.
    bound = library.main()
    raw = trace.TRACE.read_bytes()
    trace.require(trace.digest(raw) == bound["trace_sha256"] == library.TRACE, "stale binding")
    return {"scope": "two fixed three-wire numeric OpenQASM 3 files, no uniform exporter",
            "qiskit": qiskit.__version__, "source_sha256_lf": bound["source_sha256_lf"],
            "trace_sha256": bound["trace_sha256"], "library_render_sha256": bound["library_render_sha256"],
            "tolerance": trace.TOL, "cases": numeric(trace.checked(raw), PACK)}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, allow_nan=False))
