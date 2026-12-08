# CDF interval addresses versus physical wire order

**Evidence class: local integration diagnostic.** This is a follow-up to the [rotation-tree lesson](../../../docs/lessons/lattice-rotation-tree.md). It does not add a production Lean graph node, change a QA item, or claim an efficient sampler.

The [source interval supplier](https://github.com/anthropics/formal-math/blob/487d55985d80f85f6b749248c513ec43eae38336/lattices/proof/QL/Quantum/Built/Prepare/Grover.lean#L338-L364) uses contiguous dyadic windows: the children of address $r$ have addresses $2r$ and $2r+1$. But in our native little-endian layout the first control fixes wire zero, which selects **even or odd** public indices. For a point mass on index 1 of four, the first contiguous half contains all the mass; the even indices contain none. This rules out identifying the two prefix conventions unchanged. It does not rule out CDF preparation.

The [Lean diagnostic](LayoutProbe.lean) shows where the correction belongs:

1. Use the library's existing `TensorTrainWord.reverseBasis` and `primitiveBasisLEEquiv` to interpret a chronological prefix as an interval address. At **every** depth, appending bit $t$ now sends $r$ to $2r+t$, including depth zero.
2. To prepare a state in the *public* little-endian basis, place each instruction using `PrimitiveWireRename.circuit Fin.revPerm`. Its existing matrix theorem reindexes **both** the input and output; in particular the all-zero input stays all-zero. The probe checks that the actual renamed list preserves total primitive, RY and CNOT counts. This is a choice of gate operands at compile time, not a free postprocessing SWAP on a fixed device.

There is no need for a second bit-string API or a new production wrapper for the matrix or count theorems. The downstream target is to compute each logical rotation from the two child interval masses, handle zero-mass branches, and prove the **placed circuit's** first column on index $j$ equals the nonnegative square root of $\frac{F(j+1)-F(j)}{F(2^g)-F(0)}$ for monotone rational $F$ with positive total increment. A data-dependent phase or a relabelled measurement distribution is not that target. No evaluation, precision, reversible workspace/uncompute, hardware routing or finite-gate synthesis cost follows from this diagnostic. In particular the current full-table multiplexor is not a polynomial gate construction.

Reproduce with the pinned project toolchain from the checkout root:

```sh
lake build QuantumBlockEncoding.TensorTrainWord QuantumBlockEncoding.PrimitiveWireRename
lake env lean experiments/anthropic-lattices/cdf-prefix-layout/LayoutProbe.lean
lake build
lake build Tests
```

The finite witness, the all-width address equation, and the actual circuit reindexing have different scopes. The latter two reuse Mathlib and existing local semantics. See the [run receipt](focused-receipt.json) for the exact provider and the failed elaboration attempts. This WIP is not independent admission of the CDF source theorem or a change to the published rotation-tree theorem.
The [source-only map](source-map.md) distinguishes the ideal column, clean-spare approximation, and staged uniform evaluation; its source audit is separate from our placement probe.
