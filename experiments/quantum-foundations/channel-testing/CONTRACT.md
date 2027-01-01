# Exact one-use channel discrimination with a bounded reference

Local extension of [state testing](../testing-equality/README.md),
[purification](../purification/README.md) and the [finite channel model](../channels/README.md)
for Part III of the [curriculum](../../../docs/quantum-domain-roadmap.md).
Frozen 2027-01-01 against contribution commit 52a1335b. The mathematical
source here is the following local problem. No paper transcription,
novelty, production admission or circuit cost claim is intended.

## Problem and boundary

Use one unknown channel from a known pair with equal priors. Prepare any
joint density matrix on a d-dimensional complex system followed by an
r-dimensional reference. The channel acts on the first register only,
producing an f-dimensional output. A single unrestricted joint binary
measurement should identify the channel with probability one.

For given Kraus lists $K,L$, characterize the exact reference budget by
the existence of a positive matrix $\rho$ of trace one and rank at most
$r$ on the input with $\operatorname{tr}(\rho K_i^\dagger L_j)=0$
for every pair of Kraus indices. For each unit pure input the test must
reduce to those same equations on its marginal. Finally remove the
Kraus lists from the channel-level statement and prove that dimension
$d$ suffices whenever any finite reference works.

The [sealed signatures](INTERFACES.md) use natural dimensions, finite
indices and complex matrices as typing data. The given Kraus action
on every matrix and trace preservation on every matrix are domain
hypotheses. Complete positivity follows from that action. In the final
statement complete positivity on all finite extensions replaces the
given families. The pure-input claim takes a unit vector. The mixed
state, the marginal witness, any factorization and the output test are
constructed or quantified inside the results. No minimality,
invertibility or preferred Kraus representation is required. Empty
input or reference spaces have no normalized input.

Readout is the literal entrywise amplification reindexed by the
system-first product equivalence. Perfect means existence of an effect
with positive complement attaining equal-prior success one. Feasible
quantifies all joint density matrices. Vanishes imposes every complex
trace equation. These are literal definitions. Global phase disappears
in a vector projector. Neither a purification nor a Kraus family is
unique. The operational left side fixes the meaning for any such family.

## Additional test

Require an explicit pair of qubit channels for which dimension two
works and one fails, even for mixed input. The first is the identity.
The second has Kraus matrices $3Z/5$, $4|0\rangle\langle1|/5$ and
$4|1\rangle\langle0|/5$, with $Z=\operatorname{diag}(1,-1)$.
Check the channel premises and derive the separation from the budget
criterion. No inference about smaller error, repeated uses, or general
optimal success probabilities is included.
