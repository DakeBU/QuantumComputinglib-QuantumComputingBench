# What survives simultaneous conjugation?

Let a finite group act by unitaries $U_g$ on $\mathbb C^d$, with $d>1$.
Apply the **same** element to both factors. For a complex matrix $X$
on the pair, define
$$
P(X)=\frac1{|G|}\sum_g (U_g\otimes U_g)X(U_g\otimes U_g)^\dagger,
\qquad t=\operatorname{tr} X,\quad s=\operatorname{tr}(FX),
$$
where $F$ exchanges the two factors. Then
$$
P(X)=\frac{(dt-s)I+(ds-t)F}{d(d^2-1)}
\quad\text{for every }X
$$
if and only if $|G|^{-1}\sum_g |\operatorname{tr} U_g|^4=2$.
The result is a [finite averaging criterion](WernerTest.lean).
It holds for non-Hermitian inputs as well as states.

## Why two traces suffice

1. Conjugation preserves trace. Since exchange commutes with every
   tensor square, $FP(X)=P(FX)$ and the swap trace is also preserved.
2. The [fourth-moment criterion](../two-copy-twirl/README.md)
   identifies the fixed space with the complex span of $I,F$ when
   the moment is two. The average is a projection onto that space.
3. Write $Y=aI+bF$. The swap has $d$ fixed basis labels and squares
   to the identity, giving
   $$
   \operatorname{tr}Y=d^2a+db,\qquad
   \operatorname{tr}(FY)=da+d^2b.
   $$
   Solving this system gives the [reconstruction](WernerBasis.lean)
   displayed above. At $d=1$ the two matrices coincide, so the two
   coefficients cannot be recovered individually.
4. Conversely the displayed formula places every fixed matrix in
   the span. Both generators already commute with the action. The
   fourth-moment criterion gives the reverse implication.

## Product inputs

The [trace identities](ExchangeTrace.lean) give
$t=\operatorname{tr}(A)\operatorname{tr}(B)$ and
$s=\operatorname{tr}(AB)$ for $X=A\otimes B$. Indeed the diagonal
of the swapped product sums to $\sum_{ij}A_{ji}B_{ij}$.
There is no adjoint on $B$.

For two copies of a pure state, $t=s=1$ and the average is
$(I+F)/(d(d+1))$. Orthogonal pure inputs give $t=1,s=0$ and
$(dI-F)/(d(d^2-1))$. This readout distinguishes the two input
relationships even when a single copy averages to $I/d$.

The [quaternion example](../two-copy-twirl/README.md) shows why the
moment hypothesis matters. For two copies of the first qubit basis
state, the eight group elements produce only the first or last basis
projector with equal weight. The average has zero weight on the two
middle labels. The formula for moment two assigns each such label
weight $1/6$. These examples illustrate the general theorem in prose.

## Replay

This experimental Part III extension uses the existing group and matrix
conventions. See its [contract](CONTRACT.md), [statements](INTERFACES.md),
[blind reading](decoded.md), [comparison](comparison.md) and
[proof map](topology.md). Use a trusted LF checkout and the pinned Lean
toolchain with the Mathlib imports built.

~~~sh
lake env python3 -B experiments/quantum-foundations/werner-average/replay.py
~~~

The [checker](replay.py) verifies [digests](binding.json), literal
statements and [compiled references](WernerGraph.lean). It checks the
transitive axioms and rebuilds the experimental modules in a fresh
directory. These local checks do not authenticate the checkout, admit
a production theorem or establish a Haar integration formula.
