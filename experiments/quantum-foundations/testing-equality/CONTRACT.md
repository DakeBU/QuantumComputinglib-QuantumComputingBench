# Equality in binary testing and channel contraction

Frozen 2026-12-30 for the [distance and interpretation topic](../../../docs/quantum-domain-roadmap.md).
These are local consequences of [binary testing](../trace-distance/README.md).
No additional paper theorem, novelty, circuit, resource or source coverage
claim is proposed. This experiment has no production admission.

## Scope

Use the [six signatures](INTERFACES.md). The dimensions, matrix spaces and
scalars fix types. All other hypotheses are explicit domain conditions.
The existing definitions of mass, half trace distance, gain and success
are literal. The operator absolute value is the positive square root
of the adjoint product. A test consists of two complementary positive
effects. No invertibility, commutation, eigenspace dimension, basis
choice, access model or auxiliary system is assumed. A density matrix
requires positivity and unit trace. For perfect success include the
deterministic endpoints of the prior. For the channel statement allow
all Hermitian pairs, without a common trace requirement.

## Construction before implementation

1. Factor the two positive matrices and cycle the trace. The pairing
   vanishes exactly when the cross factor vanishes, forcing the matrix
   product to be zero. Positivity of the product itself is unnecessary.
2. Separate the loss on the positive term from the gain on the negative
   term. Both are nonnegative. Their simultaneous vanishing characterizes
   every saturating effect, including any freedom on a common kernel.
3. Apply the existing variational optimizer to a difference of two
   arbitrary positive semidefinite matrices.
   Equality with the sum of traces gives a separating effect and therefore
   orthogonality. Conversely, orthogonal positive summands make the sum
   the positive square root of the squared difference.
4. Apply this criterion to the two weighted states and use both the
   difference bound and the attained optimum. Preserve zero weights when identifying the product, since
   a certain guess is possible for either deterministic prior.
5. Apply the same criterion after a positive trace-preserving map to
   an orthogonal decomposition. Finally obtain the decomposition for
   each input difference from the earlier spectral construction. The
   equivalence holds for every such choice by the preceding result.
   It refers to the two parts of the difference, even for states with
   overlapping supports. No recovery map or global reversibility follows.

The positive-decomposition lemma accepts a decomposition by design.
The public channel criterion must construct it and obtain positivity
from the existing channel theorem. Complex linearity, complete positivity
and trace preservation retain their previous definitions. No new phase,
register, purification or quotient convention enters these claims.
