# Robin executable replay: release-environment correction

[Pages job 142672921708](https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench/actions/runs/46642080143/job/142672921708)
tested merge preview `ec1033cf3b35738feceaa9f38be5dc9b526f4c60`. Its Git tree
`ec5e19b8b69ea14f659222d7f331abc482b30870` equals PR head `293df073`'s tree.
The Linux full Lean 4.33.0 gate, Harness, source trust, and other public cases
passed. The aggregate replay reported `passed: false` only for the Robin case,
with an empty `acceptance` object. It did not expose the child traceback or
return code. Blueprint, Linux grading container and reader were not reached.
This failure is preserved; it is not evidence that the mathematical target is false.

**Observed environmental mismatch.** The job downloaded a CPython 3.14 SciPy
wheel and built the frozen NumPy 1.26.4 from source. [NumPy's release notes](https://numpy.org/doc/stable/release/1.26.4-notes.html)
list Python 3.9–3.12 as supported. This mismatch is real, but it is not a
demonstrated unique cause of the Robin failure. A clean isolated checkout of the
same merge preview on Windows, using Python 3.12.14, successfully ran the actual
exporter for all three circuits. All canonical QASM round trips passed; Qiskit
full-operator errors were respectively 0, 2.37e-15 and 4.56e-15. These are
finite executable observations, not a new family certificate. The last main
Pages run at `b5373332` restored prior proof assets and skipped this proof-change
step; it is not a successful Linux replay of the failed command.

**Change.** Keep the exact numerical dependencies, exporter, verifier, circuit,
tolerances, Lean inputs and every original Pages gate. Select Python 3.12 and
require a NumPy wheel. A separate read-only Ubuntu job invokes the real export
directly and prints child failures while historical contracts run in parallel.
It cannot pass artifacts to, or substitute for, the full publication job, which
still independently runs the aggregate replay and explicit exporter. Publication
now additionally depends on that early Ubuntu check.

The historical 17-file reader/CI freeze is not rewritten. At the repository
root, run `python reports/lean-433-migration/c413-current-main/pages-python312-robin/001/check_workflow.py`
with PyYAML to compare the new workflow against its predecessor. This comparison
passed on workflow LF SHA256 `d734c2a513051cb5f46419db396dc58fc33a6f9f5245ca4af89a530992c37a6a`.
Rollback is limited to the Pages workflow hunk. The failure and observations
remain historical; merge and deployment require actual successor CI results.
