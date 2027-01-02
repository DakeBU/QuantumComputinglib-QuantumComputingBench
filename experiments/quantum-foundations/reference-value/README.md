# When does a larger reference stop helping?

Two channels $\Phi,\Psi$ act once on a $d$-dimensional system, leaving a
reference of dimension $r$ untouched. A joint binary effect distinguishes
them with prior probabilities $p,1-p$. Let $V_r$ denote the greatest
average success. Assume $d,r>0$.

**A reference of dimension $d$ always suffices.** In fact, for $r\le s$,
$V_r\le V_s$, with equality whenever $d\le r$. A smaller reference can
also suffice. Among the optimal pure joint inputs at reference dimension
$d$, look for the smallest rank of the reduced system state. This rank
is exactly the smallest reference dimension attaining $V_d$.

## A single search space for every budget

For a unit vector $v$ on the system and a reference of dimension $d$,
write $P_v=vv^\dagger$ and $\rho_v=\operatorname{Tr}_{\rm ref}P_v$.
Use the [one-use score](../one-use/README.md)

$$
Q(v)=\tfrac12\left(1+
\big\|p(\Phi\otimes\mathrm{id})(P_v)
 -(1-p)(\Psi\otimes\mathrm{id})(P_v)\big\|_1\right).
$$

Then

$$
V_r=\max_{\|v\|=1,\ \operatorname{rank}\rho_v\le r} Q(v).
$$

The reference in this display always has dimension $d$.
[BudgetValue.lean](BudgetValue.lean) proves the equivalence for every
upper bound and constructs a witness at the same score by changing the
purification. The rank limit is the only part of the search that varies.

## Why changing the purification preserves the score

For two purifications of the same system matrix, order the reference
dimensions from smaller to larger. An isometry $R$ maps the rows of the
first vector array to the corresponding rows of the second. It acts on
the reference alone. For each Kraus operator $K$, the two operations
commute in the following typed sense, where $f$ is the output dimension.

$$
(K\otimes I_s)(I_d\otimes R)=(I_f\otimes R)(K\otimes I_r).
$$

Thus the **same** isometry $B=I_f\otimes R$ carries both outputs to
their larger counterparts. [ReferenceLift.lean](ReferenceLift.lean)
also checks the change from product coordinates to a single matrix
index. The weighted difference becomes $BHB^\dagger$.

Write the Hermitian $H$ as $P-N$ with positive semidefinite $P,N$ and
$PN=0$. Since $B^\dagger B=I$, conjugating preserves each trace and
keeps the two factors orthogonal. The trace norm remains the sum of
these traces. [ScoreTransport.lean](ScoreTransport.lean) uses this
argument without assuming that the isometry is surjective.

A matrix $\rho$ admits a purification in dimension $r$ exactly when
its rank is at most $r$. This proves both directions of the search
space reduction. Nesting the rank constraints gives monotonicity.
Every system matrix has rank at most $d$, proving stabilization.

For the [earlier qubit pair](../channel-priors/README.md), the optimum
at equal priors rises from $21/25$ to one when the reference grows
from dimension one to two. For deterministic priors even dimension
one suffices. The rank criterion asks for **some pure optimizer**.
A mixed input with the same system marginal can behave differently.

## Evidence and replay

This is an experimental Part III result. It assumes a single use and
a finite reference. It does not bound the cost of finding an optimizer.
See the [contract](CONTRACT.md), [packet](INTERFACES.md),
[blind reconstruction](decoded.md), [comparison](comparison.md) and
[proof map](topology.md) for the scope of the AI reviews.

Use the pinned Lean toolchain and LF checkout with the Mathlib imports
available. Run from the repository root.

~~~sh
lake env python3 -B experiments/quantum-foundations/reference-value/replay.py
~~~

The [checker](replay.py) compares the statements and [hashes](binding.json),
compiles the dependency chain in a fresh directory with warnings as
errors, then verifies transitive axioms and [proof references](BudgetGraph.lean).
The resulting JSON describes this checkout. The digest alone cannot
establish its authenticity.
