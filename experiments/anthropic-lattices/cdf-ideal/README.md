# What would count as preparing a CDF-defined state?

**Status: ideal first column proved locally on Lean 4.33.0.** [IdealColumn.lean](IdealColumn.lean) proves the sealed proposition for all widths. A [separate caller](RootGate.lean) uses the original type verbatim; a [fresh-module replay](focused-result.json) checks the actual compiler providers, exact source hashes, and axioms. This is experimental evidence, not publication or admission of an efficient CDF supplier.

For the receiving library build, use `lake build QuantumBlockEncoding.LatticeCDF ABEISTests.LatticeCDF`; see the [mathematical lesson](../../../docs/lessons/lattice-cdf.md). Do not import this experiment together with the library owner. The files below are the frozen experimental subjects, not a second public API.

To rerun the *historical experimental receipts*, use a checkout at [`7a10ce69`](https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench/commit/7a10ce6999526ceb79ed576549ff0ee317f1a700). Their provider checks deliberately reject later production proof inputs. From that checkout's root:

```sh
python -B experiments/anthropic-lattices/cdf-ideal/test_replay.py
python -B experiments/anthropic-lattices/cdf-ideal/replay.py
```

The optional `--provider` uses an already installed project checkout with identical Lean proof inputs. The original four-file first-column [receipt](focused-result.json) is unchanged. The current [replay](counts-focused-result.json) also requires the separate [gate-count audit](ReferenceCounts.lean). The failure controls remove each required file in turn, alter the seal, check axiom-report binding, and insert an unproved proposition in disposable copies.

**This emitter is exponential.** On $g$ data wires the literal list has exactly $2^g-1$ RY gates and $2(2^g-1-g)$ CNOTs. These are counts of instructions actually emitted, including identity rotations: at $g=0$ the list is empty, and at $g=3$ it contains seven RY and eight CNOT instructions. Relabeling operands changes neither count. This is an upper and lower count for this particular unoptimized list, **not** a lower bound on other CDF algorithms. A polytime classical CDF routine alone does not replace the enumerating multiplexor; a genuinely efficient design must implement the coherent conditional rotation differently. See the [cost model](counts-contract.md) and [independent ideal-column semantic review](../../../reviews/external-intake/anthropic-lattices/cdf-ideal-s17/semantic-review.md).

Let $F$ be a nondecreasing rational cumulative weight and $g$ the number of public wires. The required circuit must give sample $j$ amplitude

$$
\sqrt{\frac{F(j+1)-F(j)}{F(2^g)-F(0)}}.
$$

The denominator must be positive; individual increments and entire subtrees may vanish. There is no assumption that the starting offset is zero or that the total is one. [Contract.lean](Contract.lean) defines the literal angles and emitted circuit. Its `#check` freezes the **question**. It does not prove the equation. See the [statement and binder seal](statement-seal.json), [operand-layout check](../cdf-prefix-layout/README.md) and [independent source audit](../cdf-prefix-layout/source-map-independent-review.md). The upstream [ideal first-column theorem](https://github.com/anthropics/formal-math/blob/487d55985d80f85f6b749248c513ec43eae38336/lattices/proof/QL/Quantum/Built/Prepare/Grover.lean#L346-L354) is separate from numerical approximation or staging.

**What the proof does.** At layer $b$, the invariant is that each chronological prefix has amplitude $\sqrt{P/T}$, where $P$ is the weight of its contiguous window of length $2^{g-b}$ and $T=F(2^g)-F(0)>0$. The one empty prefix starts with amplitude one. If the child weights are $L,R$, endpoint subtraction gives $P=L+R$. For $P>0$, put $u=\arcsin\sqrt{R/P}$. Multiplying the parent amplitude by $\cos u$ or $\sin u$ yields $\sqrt{L/T}$ or $\sqrt{R/T}$. For $P=0$, both children have weight zero, so the same **weighted** identities hold without cancelling by zero. The proof uses the compiled controlled-rotation matrix entries at each layer. Finally it reindexes the actual instructions, restoring the public sample index, with the input column still zero. At width zero there is one sample and the empty circuit has amplitude one.

**Finite regressions.** [ContractTests.lean](ContractTests.lean) applies the actual angle definitions to $F(0),\ldots,F(4)=(5,5,5,6,9)$, constant thereafter. It checks monotonicity and positive total, the first split with masses $0,4$, the empty-parent angle, and the occupied right-prefix angle. It also checks that a constant CDF cannot satisfy the positive-total premise for any width. This is exact rational/symbolic testing.

The [independent three-wire replay](executable/README.md) checks something different: Lean binds two saved primitive gate traces to the literal circuit, and a numerical statevector runner acts on the public wire indices and checks amplitudes, not just probabilities. Reversing the wires moves the support; flipping a relative sign preserves probabilities but fails the amplitude check. Changing an angle in an unoccupied branch can pass the numerical check but fails the Lean binding. This is finite evidence, not a Qiskit export, a uniform precision bound, or a resource advantage.

On 4.33.0, after building `QuantumBlockEncoding.LatticeRotationTree`, `QuantumBlockEncoding.TensorTrainWord` and `QuantumBlockEncoding.PrimitiveWireRename`, run the following using a fresh output directory (POSIX shell, checkout root). Compiling the first file creates the `Contract` module imported by the second; skip neither exit check.

```sh
set -eu
d=experiments/anthropic-lattices/cdf-ideal
out=$(mktemp -d)
lake env lean --root "$d" -o "$out/Contract.olean" "$d/Contract.lean"
lake env sh -c 'export LEAN_PATH="$1:$LEAN_PATH"; exec lean --root "$2" "$2/ContractTests.lean"' sh "$out" "$d"
```

**Observed Windows run:** the same separate-module test compiled with the pinned 4.33.0 provider at `e7089122`; the prerequisite olean was generated from the exact sealed source. Successful test source SHA-256: `0fd0525dc8318c341689a1734b706ed2af5ef6ddcec58372ed11cfa5e9a6d249`. Initial environment lookup via a missing POSIX executable was replaced with Lake's actual environment; two initial proof-script errors were fixed by explicit interval reduction and unfolding the zero basis index. No hypothesis or target changed. No timing, performance or production admission follows from this check.
