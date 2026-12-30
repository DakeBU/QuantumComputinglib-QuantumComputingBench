# Multiplying block encodings

The [product card](../../research-wiki/block-encoding-library/cards/BE.Arithmetic.Product.md)
asks how to place two gates on a common system and read out a product.
This experiment supplies the finite complex matrix construction and its
error bounds. The existing rational certificates in
[BlockEncodingClassics](../../QuantumBlockEncoding/BlockEncodingClassics.lean)
start from extracted blocks. Here the gates themselves are the inputs.

## Two independent signal registers

Let $K_U(a)$ denote the block of $U$ selected at signal input and output
$a$. It is the existing [signal operator](../quantum-foundations/measurement-instrument/SignalOperators.lean)
with equal sector labels. The [layout](SignalLayout.lean) packs the two
signals and system as $(ar+b)d+i$. Apply $V$ to the right signal and
system first, then $U$ to the left signal and system. Each gate preserves
the other signal. In the sum over intermediate indices, these two
conditions force the intermediate signals to equal $a,b$. Summing over
the system alone gives

$$
 K_W(ar+b)=K_U(a)K_V(b),\qquad W=L_U R_V.
$$

[DistinctSignals.lean](DistinctSignals.lean) proves the identity for
arbitrary matrices. Unitarity of both gates implies unitarity of $W$ by
the existing block diagonal and reindexing lemmas in
[ComplexLCU](../../QuantumBlockEncoding/Robin/ComplexLCU.lean).
[ProductAction.lean](ProductAction.lean) carries the identity and the
following estimate to an arbitrary input vector using the
[clean output interface](../qasc-ch9/ExactConsumer.lean).

### Where the mixed term enters

Put $X=\alpha K_U(a)$, $Y=\beta K_V(b)$, with positive real scales.
Suppose $\|A-X\|\le\delta$ and $\|B-Y\|\le\varepsilon$ in the Euclidean
operator norm. For unitary encoders, the
[single-block estimates](../qasc-block-error/ApproximateConsumer.lean)
give $\|X\|\le\alpha$ and $\|B\|\le\beta+\varepsilon$. Thus

$$
\begin{aligned}
 AB-XY &= X(B-Y)+(A-X)B,\\
 \|AB-XY\| &\le \alpha\varepsilon+\beta\delta+\delta\varepsilon.
\end{aligned}
$$

If $\|B\|\le\beta$, the same argument drops the mixed term.
If $\|A\|\le\alpha$, use $A(B-Y)+(A-X)Y$ instead.
[NormTransport.lean](NormTransport.lean) and
[DistinctError.lean](DistinctError.lean) prove both alternatives, with
the scales multiplied explicitly. The
[generic growth bound](../hermite-polynomial/precision/nonunitary-transport/NonunitaryTransport.lean)
addresses a related normed-ring question for lists of surrogates. Here
the estimates retain the individual target norms and register layout.

The distinction matters for [Gilyén et al., v1](https://arxiv.org/abs/1806.01838v1),
Definition 43 and Lemma 53. For identity gates take
$A=(\alpha+\delta)I$ and $B=(\beta+\varepsilon)I$.
Both input errors are attained and the output error equals the general
bound. Thus the linear estimate in that version needs additional control
under the given definition. The [formal witness](ProductWitness.lean)
uses one system qubit, one signal qubit per gate and arbitrary positive
errors. This claim concerns the cited version and hypotheses only.

## Using the same signal twice

Let $J$ inject the selected sector, $K_U=J^\dagger UJ$, and let
$D_U=UJ-JK_U$ collect the amplitudes outside it. The
[Gram identity](Leakage.lean) yields

$$
 K_{UV}-K_U K_V=D_{U^\dagger}^\dagger D_V,\qquad
 D_U^\dagger D_U=I-K_U^\dagger K_U
$$

where only the second identity needs $U$ unitary. The first identity
is an exact criterion. The blocks multiply precisely when the two
leakage ranges are orthogonal. Two signal flips return all the amplitude
despite each selected block vanishing. A three-cycle instead gives zero
return even though both leakage maps are nonzero.

For unit scales and unitary targets, $\|I-K_U^\dagger K_U\|\le2\delta$
by splitting the difference from $A^\dagger A$. Apply the corresponding
estimate to $U^\dagger,A^\dagger$ and to $V,B$. The return term is at
most $2\sqrt{\delta\varepsilon}$. Adding the selected product error gives
the [shared-register estimate](SharedError.lean) of Lemma 54, valid
even for tolerances above one.

[SharedChain.lean](SharedChain.lean) iterates this estimate. A list is in
matrix product order, with the rightmost factor applied first. The total
error is bounded by $(\sum_i\sqrt{\varepsilon_i})^2$. An empty product
is exact. For $K$ factors at a common tolerance, $K^2\varepsilon$ suffices
for every length. The direct induction avoids padding in the argument of
Corollary 55. No optimality claim is made for the shared-register bounds.

## Scope and replay

This is a staged experiment. There is no circuit synthesis, gate count,
finite-bit estimate, production admission or benchmark release. The
[contract](CONTRACT.md) records the source boundaries. An independent
agent [decoded](decoded.md) only the [packet](INTERFACES.md). A distinct
agent [compared](comparison.md) that reconstruction to the source. A
further agent reviewed the proofs and edge cases. No human approval is
implied.

[ProductChecks.lean](ProductChecks.lean) checks noncommuting factors with
different signal sizes, a nonzero choice on each signal, orthogonal
leakage and the empty list. [ProductGraph.lean](ProductGraph.lean)
traverses local declarations with values from six roots. Its 39 rows
include private helpers, definitions and generated declarations as well
as 20 public theorems. Type and proof references are recorded separately.
The [lock](binding.json) binds the declared inputs and the graph digest.
Proof edges do not establish semantic depth.

Build the trusted imports with the pinned toolchain, then recompile
four upstream experimental modules and eleven local modules in a fresh
directory with warnings treated as errors.

~~~sh
lake build QuantumBlockEncoding.Robin.ComplexLCU Mathlib.Analysis.CStarAlgebra.Matrix \
  Mathlib.Analysis.Real.Sqrt Mathlib.Algebra.Order.BigOperators.Group.Finset \
  Mathlib.Tactic.Linarith Mathlib.Tactic.FinCases
lake env python3 -B experiments/block-product/replay.py
~~~
