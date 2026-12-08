# Can the saved gates, including zero-branch angles, be replayed?

Yes, for the two three-wire fixtures in [three-wire-trace.json](three-wire-trace.json). This is a **checked witness** of the sealed Lean circuit, not a general Lean-to-float exporter. The [observed replay](observed.json) binds the exact trace, generated Lean test, providers and errors.

Each fixture gives nine cumulative values, constant past the last endpoint, and seven exact rational fractions. The shared list contains 15 chronological primitives (7 RY, 8 CX); it does not store logical multiplexors. A leaf fraction `p` denotes the angle `ExactAngle.real (2 * Real.arcsin (Real.sqrt (p : ℝ)))`; the remaining nodes use the compiler's `ExactAngle.halfAdd` and `halfSub` operations. Their order matters. Public wire 0 has weight 1, and the first decision is on public wire 2. The state starts at public index 0. There are no ancillas, measurements, postselection or free output permutations.

1. [The binding and replay](replay_trace.py) reads the saved bytes once. It renders Lean terms for **that** gate and angle list. Fresh Lean checks `Fixture_mixed.trace_eq` and `Fixture_disjoint.trace_eq`: in each case the actual `LatticeCDF.circuit 3 F` equals the rendered list as a `PrimitiveCircuit 3`, not just after matrix evaluation. The positions and angle-expression topology reduce definitionally. For each leaf, Lean checks the endpoint indices by conversion and the right/parent ratio by exact rational arithmetic, including totalized (0/0=0). This does not evaluate transcendental real numbers in the prover.
2. A separate standard-library statevector loop reads that same parsed document, computes the floating angles and applies the individual CX and standard half-angle RY matrices. Its independent reference is just the square root of the normalized **adjacent differences** of the CDF. The comparator uses maximum complex amplitude difference without fitting a phase or permuting output coordinates.
3. The runner checks the sealed Git blob and raw worktree contract SHA-256, the provider's library/configuration input digest and toolchain, the exact direct import paths, axioms and unchanged inputs. It records the hashes of those imported oleans, the portable data and the generated equality-checking source. This uses a normal trusted, incrementally built Lake provider; it is not hermetic attestation of every dependency binary.

| Fixture | What makes it discriminating | Observed max amplitude error |
| --- | --- | ---: |
| mixed | Offset 5, total 16, empty first pair, five occupied samples with unequal masses | 2.22e-16 |
| disjoint | Offset −3, total 25, target entries 3/5 at 1 and 4/5 at 6 | 1.11e-16 |

The acceptance tolerance is 1e-12. Reversing the wire labels of every stored instruction (undoing the sealed placement) gives support **3,4**, disjoint from **1,6**, with max error 0.8. Flipping the sign only at 1 leaves the probabilities unchanged and gives max amplitude error 1.2. A stronger control changes the empty-parent fraction in the mixed fixture from 0 to 1/2: a first-column simulation still passes, but Lean rejects the exact gate-list binding. A passing statevector by itself would have missed that defect.

**Replay against the library owner:** for the current corrected-source context, use the [Lean-bound QASM replay](qasm3/README.md). To reproduce the earlier library epoch with its own exact proof inputs, run

```sh
lake build QuantumBlockEncoding.LatticeCDF ABEISTests.LatticeCDF
python -B experiments/anthropic-lattices/cdf-ideal/executable/check_library_trace.py
python -B experiments/anthropic-lattices/cdf-ideal/executable/test_library_trace.py
```

The [library receipt](library-observed.json) binds the same trace bytes to the installed module. Both fixture equalities and both library roots were checked. The empty-branch mutation must fail at its exact Lean equality, not at an import or setup step.

**Reproduce the earlier experimental receipt:** use the [pre-integration checkout](https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench/commit/7a10ce6999526ceb79ed576549ff0ee317f1a700) with its Lean 4.33.0 toolchain and pinned dependencies:

```sh
python -B experiments/anthropic-lattices/cdf-ideal/executable/replay_trace.py
python -B experiments/anthropic-lattices/cdf-ideal/executable/test_replay_trace.py --provider .
```

Alternatively pass `--provider PATH` to each command for an already-built checkout with the identical library proof inputs. Without that flag the test script runs only the four quick parser/statevector tests; the first command always checks both exact bindings before returning a numerical pass. The observed Windows provider was `e70891228d8e0b620ad10ca07c966c6fcd013ef1`. Lake reported an existing local change in the separate Verso documentation package; the tested direct providers are the three quantum modules and the freshly compiled Contract, not Verso.

**Boundary.** The JSON is a proposed exact representation verified against Lean; it is not an automatic export of arbitrary noncomputable `ExactAngle.real` data. The existing selected-RY rational trace exporter covers a different compiler interface and cannot directly export those real leaves. The finite replay is neither a new all-width first-column proof nor a certified uniform rounding bound, efficient CDF oracle, gate-synthesis algorithm, hardware or resource theorem. The [sealed ideal root](../RootGate.lean) remains separate.

To run these two particular circuits in Qiskit, use the [OpenQASM 3 files and round-trip check](qasm3/README.md). They are numeric renderings of the same Lean-bound inputs, not a different construction.
