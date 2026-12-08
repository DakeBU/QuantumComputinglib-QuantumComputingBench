# What would count as preparing a CDF-defined state?

Let $F$ be a nondecreasing rational cumulative weight and $g$ the number of public wires. The required circuit must give sample $j$ amplitude

$$
\sqrt{\frac{F(j+1)-F(j)}{F(2^g)-F(0)}}.
$$

The denominator must be positive; individual increments and entire subtrees may vanish. There is no assumption that the starting offset is zero or that the total is one. [Contract.lean](Contract.lean) defines the literal angles and emitted circuit. Its `#check` freezes the **question**. It does not prove the equation. See the [statement and binder seal](statement-seal.json), [operand-layout check](../cdf-prefix-layout/README.md) and [independent source audit](../cdf-prefix-layout/source-map-independent-review.md). The upstream [ideal first-column theorem](https://github.com/anthropics/formal-math/blob/487d55985d80f85f6b749248c513ec43eae38336/lattices/proof/QL/Quantum/Built/Prepare/Grover.lean#L346-L354) is separate from numerical approximation or staging.

**Finite regression.** [ContractTests.lean](ContractTests.lean) applies the actual angle definitions to $F(0),\ldots,F(4)=(5,5,5,6,9)$, constant thereafter. It checks monotonicity and positive total, the first split with masses $0,4$, the empty-parent angle, and the occupied right-prefix angle. It also checks that a constant CDF cannot satisfy the positive-total premise for any width. This is exact rational/symbolic testing, not Qiskit execution or a uniform circuit proof.

On 4.33.0, after building `QuantumBlockEncoding.LatticeRotationTree`, `QuantumBlockEncoding.TensorTrainWord` and `QuantumBlockEncoding.PrimitiveWireRename`, run the following using a fresh output directory (POSIX shell, checkout root). Compiling the first file creates the `Contract` module imported by the second; skip neither exit check.

```sh
set -eu
d=experiments/anthropic-lattices/cdf-ideal
out=$(mktemp -d)
lake env lean --root "$d" -o "$out/Contract.olean" "$d/Contract.lean"
lake env sh -c 'export LEAN_PATH="$1:$LEAN_PATH"; exec lean --root "$2" "$2/ContractTests.lean"' sh "$out" "$d"
```

**Observed Windows run:** the same separate-module test compiled with the pinned 4.33.0 provider at `e7089122`; the prerequisite olean was generated from the exact sealed source. Successful test source SHA-256: `0fd0525dc8318c341689a1734b706ed2af5ef6ddcec58372ed11cfa5e9a6d249`. Initial environment lookup via a missing POSIX executable was replaced with Lake's actual environment; two initial proof-script errors were fixed by explicit interval reduction and unfolding the zero basis index. No hypothesis or target changed. No timing, performance or production admission follows from this check.
