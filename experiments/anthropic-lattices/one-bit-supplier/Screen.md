# One remembered bit · finite replay v1

Run `python screen.py trace.json` on the UTF-8 JSON output of [Trace.lean](Trace.lean)
for the sealed [Statement.lean](Statement.lean). The input is
`{"schema":"onebit-trace-v1","circuits":[{"width":0,"gates":[]},…]}`,
one case per width 0–8 in order. Rows are chronological:
`["ry",target,n,d]` means RY(nπ/d) in reduced form, and
`["cx",control,target]` flips on one. Wire q[k] has weight 2^k.

[screen.py](screen.py) checks the exact placed rows against [Contract](Contract.md)
E, serializes the **input** rows to OpenQASM 3 in memory, and loads that text
with Qiskit. It checks parsed operands, angles, registers, RY/CX counts and
the logical depth bound (F). Width zero uses no register and has amplitude 1.
The reference enumerates every fair coin tape, ignoring a coin immediately
after an output one (A). It appends bits MSB first and takes the positive
square root of each word frequency. No CDF or circuit supplies those values.
The all-zero input column is compared entrywise as complex numbers, without
phase alignment. The absolute tolerance 1e−12 is diagnostic only.

Replay with Python 3.12.14, NumPy 1.26.4, Qiskit 2.4.2 and
qiskit-qasm3-import 0.6.0 on trace SHA-256
`d77a1b178cd0a8bc1774dae72044aed88b6b3c62f4450e8d4740a1ad1716dbd9`
passed all 511 amplitudes (max error 1.67e−16, rounded). Width 8 loaded
15 RY, 14 CX, depth 22. At width 2 the amplitude test alone rejected
reversed wires, a relative minus sign, opposite control polarity and a
global factor i. This tests neither the full unitary nor arbitrary widths,
the CDF comparator, a uniform error bound or finite-gate synthesis.
