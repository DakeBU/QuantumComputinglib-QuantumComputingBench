# Focused evidence on the corrected reader source

The original [focused result](../qualified-layout-attempt02/result.json) remains a record of the pre-correction source. The live reader test failed when it compared those bytes with the corrected docstring. No theorem statement, score, benchmark item, or frozen receipt was changed to fix that mismatch.

At `64dbd11cdaefb0ceab11ae3821844cdc543e6fcf`, the unchanged [rotation-tree replay](../../../../experiments/anthropic-lattices/rotation-tree/replay.py) re-elaborated the corrected module, resolved the consumer's actual compiled import and checked all three theorem signatures/axiom observations under Lean 4.33.0. [The raw result](result.json) retains the digest of the original private transcript. In the [public transcript](public-transcript.log), the four host-specific spellings of the same verified compiler-provided `Init.olean` path are replaced with `<toolchain>/lib/lean/Init.olean`; there are no other changes. These two transcripts therefore do **not** have the same digest. The public copy is for inspection, not a replacement for the private digest.

The [CDF receipt](cdf-qasm.json) is a separate execution on that same commit: the real Lean positive witness passed, the deliberately incorrect empty-parent split failed at the expected leaf, and Qiskit replayed two saved three-wire circuits. Neither receipt admits a scored QA item or certifies efficient angle computation or uniform finite-bit export.

From the repository root, with the dependencies available, use a fresh output directory:

```sh
python experiments/anthropic-lattices/rotation-tree/replay.py --output _out/rotation-reviewed-replay
python experiments/anthropic-lattices/cdf-ideal/executable/check_reviewed_qasm3.py
```
