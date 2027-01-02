# When is the invariant matrix a density operator?

Let $F$ exchange two copies of $\mathbb C^d$. Use ordinary matrix
trace. The [finite averaging formula](../werner-average/README.md)
takes two complex arguments. For trace one the second argument has a
direct physical interpretation. It is the expectation of exchange.

For $d>1$ set
$$
W(1,s)=\frac{(d-s)I+(ds-1)F}{d(d^2-1)}.
$$
Then $W(1,s)$ is a density operator **exactly when** $s$ is real and
$-1\le s\le 1$. Each value in this interval gives a different state.

## The expectation bound

The swap matrix is a real permutation matrix with $F^\dagger=F$ and
$F^2=I$. Given **any** density operator $X$ on the pair, write
$z=\operatorname{tr}(FX)$. Both matrices
$(I\pm F)X(I\pm F)^\dagger$ are positive semidefinite. By cyclicity
their traces are $2(1\pm z)$. Each trace is real and nonnegative,
so $z$ is real and belongs to the required interval. The
[argument](SwapExpectation.lean) does not require $FX=XF$.

## Endpoints and mixtures

The identities $\operatorname{tr}(F)=d$ and $F^2=I$ give
$\operatorname{tr} W(t,s)=t$ and $\operatorname{tr}(FW(t,s))=s$.
These hold for arbitrary complex $t,s$. Applying the expectation
bound to $W(1,s)$ proves necessity.

Conversely $I\pm F$ are positive semidefinite, since
$(I\pm F)^\dagger(I\pm F)=2(I\pm F)$. For real $s$ we have
$$
W(1,s)=
\frac{1+s}{2}\frac{I+F}{d(d+1)}
+\frac{1-s}{2}\frac{I-F}{d(d-1)}.
$$
The endpoint matrices each have trace one. The weights are nonnegative
on the whole interval, including its endpoints. This proves
[sufficiency](WernerPositive.lean). In dimension one the antisymmetric
space vanishes, $F=I$, and the only possible expectation is one.

## Which symmetry suffices?

Suppose a finite group acts by a unitary representation $g\mapsto U_g$
and $|G|^{-1}\sum_g|\operatorname{tr} U_g|^4=2$. The
[fourth-moment criterion](../two-copy-twirl/README.md) then identifies
the commutant of the simultaneous tensor squares with the span of $I,F$.
The [classification](InvariantStates.lean) follows by reconstructing
each invariant density from its two traces. Conversely each $W(1,s)$
in the interval is a density in that span. The swap trace forces the
parameter to be unique.

The moment assumption is used only for this classification. It cannot
simply be dropped. For the trivial action in dimension two, the first
basis projector on the pair is invariant with swap expectation one,
but differs from $(I+F)/6$. The latter has weight $1/6$ on each middle
basis label. This example and the dimension-one observation explain
the boundaries in prose.

## Scope and replay

This Part III experiment concerns finite actions. It does not address
Haar integration or separability. See the [contract](CONTRACT.md),
[interfaces](INTERFACES.md), [blind decoding](decoded.md),
[independent comparison](comparison.md) and [proof map](topology.md).

From a trusted LF checkout with the pinned Lean toolchain and Mathlib
imports built, run

~~~sh
lake env python3 -B experiments/quantum-foundations/werner-states/replay.py
~~~

The [replay](replay.py) checks [input digests](binding.json), literal
interfaces and [compiled dependencies](DensityGraph.lean). It rebuilds
the experimental chain in a fresh directory. This is local consistency
evidence. Production admission and source authentication remain separate.
