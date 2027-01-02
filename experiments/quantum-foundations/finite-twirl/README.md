# When does averaging over a finite group erase the input?

Let $U$ be a unitary representation of a finite group $G$ on $\mathbb C^d$.
Pick a group element uniformly, apply its matrix and discard the label.
The resulting channel is the **twirl**

$$T(X)=\frac1{|G|}\sum_{g\in G} U_g X U_g^\dagger.$$

It is a projection onto the matrices commuting with the representation.
For $d>0$, the following conditions are equivalent.

* $T(X)=\operatorname{tr}(X)I/d$ for every complex matrix $X$.
* The vectors $U_gv$, for $g\in G$, span $\mathbb C^d$ for each $v\ne0$.

The second condition is irreducibility. The span of an orbit is
invariant, and an invariant subspace containing a vector contains
its orbit. In particular, every density operator then goes to $I/d$.

## Proof

Each $U_g/\sqrt{|G|}$ is a Kraus operator. Trace cyclicity and unitarity
give trace preservation. Conjugating the average by $U_h$ just permutes
the sum by $g\mapsto hg$. Thus every output commutes with every $U_h$.
Conversely every commuting input is fixed term by term. Applying this to
the output proves idempotence.

Suppose every nonzero orbit spans. A commuting complex matrix $A$ has
an eigenvector $v\ne0$. Every $U_gv$ has the same eigenvalue. The
eigenspace is the whole space, so $A$ is scalar. Applying this to $T(X)$
and comparing traces yields the first condition. The argument works
even when $X$ is neither Hermitian nor normal.

For the converse, fix $v\ne0$ and apply the formula to $vv^\dagger$.
The sum of the rank-one matrices $(U_gv)(U_gv)^\dagger$ divided by $|G|$
has image in the orbit span. But this average is $\|v\|^2 I/d$, which
has full image. This proves the spanning condition.

## How many Kraus operators?

The trace formula sends $E_{ij}$ to $\delta_{ij} I/d$. With the
[output-first Choi convention](../channels/ChannelLayout.lean) its Choi
matrix is $I_{d^2}/d$. The rank is $d^2$, so the [Kraus length criterion](../channels/ChannelKraus.lean)
allows exactly the lengths $r\ge d^2$, counting repeated and zero
operators. The group construction supplies $|G|$ slots. Hence
$|G|\ge d^2$ for an irreducible unitary action.

For instance the two matrices $I$ and $\operatorname{diag}(1,-1)$
on a qubit form a group. Their average conjugation removes off-diagonal
entries but keeps both diagonal entries. The first coordinate vector
has a one-dimensional orbit span, in agreement with the criterion.
The group-size bound is necessary. Size alone cannot force mixing,
as a trivial action on dimension two illustrates.

## Evidence

This experimental Part III development uses ordinary representations,
including nonfaithful ones. It makes no circuit-cost claim. The
[contract](CONTRACT.md), [statements](INTERFACES.md), [blind reading](decoded.md),
[comparison](comparison.md) and [dependency analysis](topology.md) delimit
the AI reviews.

From an LF checkout with the pinned toolchain and Mathlib imports available,
run the [checker](replay.py) from the repository root.

~~~sh
lake env python3 -B experiments/quantum-foundations/finite-twirl/replay.py
~~~

The checker verifies the statement text and [input digests](binding.json).
It recompiles the experimental sources in an empty directory with warnings
as errors, checks transitive axioms and verifies a [proof graph](TwirlGraph.lean).
This detects drift relative to this checkout. It does not authenticate
the source or publish a course chapter.
