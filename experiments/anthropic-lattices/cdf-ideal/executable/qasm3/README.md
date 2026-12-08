# Run the two CDF examples in Qiskit

[Mixed weights](mixed.qasm) and [disjoint support](disjoint.qasm) are OpenQASM 3 circuits on three qubits. Both start at `000`; qubit 0 is the least significant bit. For the disjoint example the only nonzero output amplitudes should be 3/5 at index 1 and 4/5 at index 6. No relabeling or global phase fit is permitted.

With the project's Lean 4.33.0 environment and pinned [executable dependencies](../../../../../requirements-executable.txt), run from the repository root:

```sh
lake build QuantumBlockEncoding.LatticeCDF ABEISTests.LatticeCDF
python -B experiments/anthropic-lattices/cdf-ideal/executable/check_qasm3.py
python -B experiments/anthropic-lattices/cdf-ideal/executable/test_qasm3.py
```

The first Python command rechecks the exact gate list in Lean, including its empty-branch negative control. It then imports the **saved files** with Qiskit, compares all 15 instructions (ordered wires, radians, seven RY and eight CX), and checks the complex statevector against the square roots of adjacent CDF increments. The [observed run](observed.json) gave maximum errors of 2.22e-16 (mixed) and 1.11e-16 (disjoint). Reversing the disjoint example's wires gave an error of 0.8; adding Z on qubit 0 gave 1.2 even though it left the probabilities unchanged. The second command tests file-level failures and does not run Lean.

To reproduce the numeric rendering, the writer is `qiskit.qasm3.dumps(fixture(doc, case), disable_constants=True)` from the [checker](../check_qasm3.py) and the [frozen trace](../three-wire-trace.json). Decimal angles are compared with absolute tolerance 2e-14 radians, and amplitudes with tolerance 1e-12. These are finite data-exchange tests of two reference circuits, not an exporter for arbitrary real-valued Lean expressions, a hardware run, an all-width error guarantee, or evidence of polynomial gate complexity.

**Independent executable review (8 December 2026, `qasm3_interchange_review`).** A separate reviewer recomputed all 14 right-child fractions from the CDF endpoints, checked input and file hashes, and matched both files byte-for-byte to the documented writer. A separate gate-by-gate statevector calculation without Qiskit reproduced both errors above. Changing an empty branch from 0 to 1/2 preserved the mixed first column to 2.22e-16 but failed the ordered-gate comparison. The reviewer ran all four file-level tests; the fresh Lean binding was run by the integration operator, not by this reviewer.
