# Rotation tree: independent post-merge reader audit

**MERGED, not PURIFIED. Exposition Seal withheld.** Reviewer: `deferred_lattice_routes_review`, 8 December 2026; the reviewer did not write the rotation-tree module, modify files, or claim a new Lean build. This record concerns [the actual merge](https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench/commit/3bd14197bb0734d200de0c45b3635ce3017f97be), tree `63fdaf0a3df771085f92367ef66675d88f1a5e75`, identical to the tested reader source at `472d3c71`. It does not describe a later correction or count the downstream CDF branch as a consumer.

The old source docstring and its generated Library/Blueprint entries said that zero occurs **only** at unused levels. Counterexample with positive norm: take two wires and a table supported on 00. The active low-bit prefix 1 has children (0,0), so the prescribed `splitAngle` returns rational zero. The [definition](https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench/blob/3bd14197bb0734d200de0c45b3635ce3017f97be/QuantumBlockEncoding/LatticeRotationTree.lean#L155-L163) and [worked lesson](../../../docs/lessons/lattice-rotation-tree.md) allow this. The false converse is in the public description, not the Lean theorem.

| Purification question | Independent finding on the landed tree |
| --- | --- |
| Dead declarations | Each private column/helper has a proof use. No separate cross-module production caller of the new root was found. |
| Duplicate APIs | The table specialization is identified with the old preparer by equality of gate lists; it is not a second loader. |
| Wrappers | Reality of complex entries, equality of lists, and comparison to a specified target have distinct consequences. |
| Imports and shared primitives | Both direct imports supply used results. The proof reuses the existing circuit, basis, angles, controlled RY compiler, wire lift and table semantics. |
| Proof compression | Pair signed siblings, use conservation of prefix mass, induct by level, then identify the concrete table circuit. |
| Graph compression | The conditional-mass method links the actual declarations and the pinned lesson, not an unconditional conversion. The non-test consumer `normalized_target_error_sq_le` uses the stability root, list identity and existing preparation theorem. |
| Elaboration | Recorded production run: 16 s for the module and 13 s for its tests. The final same-tree Lean 4.33 gate included both; these times are not a fresh clean-build benchmark or a circuit cost. |
| Reader compression | **Revise.** The published Library and Blueprint repeat the false converse. Retain the correct signed, zero-input-column error, no-ancilla and logical-versus-physical resource boundaries. |

The reviewer checked the independent decoder, source-first, topology and upstream source-region bindings as well as the same-tree reader. Required repair: say that unused levels default to zero and used levels take the prescribed split angle, which **may also be zero**. Regenerate the reader and refresh the full-module bindings; do not alter the historical verdict or replace it retrospectively with a pass.
