# One use at arbitrary priors

Frozen 2027-01-01 on 15e9baf7. This is a local extension of the
[qubit separation](../channel-testing/README.md) for the
[Part III curriculum](../../../docs/quantum-domain-roadmap.md).
The source problem is specified here. It makes no external attribution,
novelty, production admission or gate cost claim.

The unknown channel is the identity on a qubit with prior $p\in[0,1]$.
Otherwise it is the fixed noise with Kraus operators $3Z/5$,
$4|0\rangle\langle1|/5$, $4|1\rangle\langle0|/5$ in the computational
basis, with $Z=\operatorname{diag}(1,-1)$. Use it once on the system,
leaving a reference of any positive finite dimension $r$ untouched.
Allow any joint density matrix, including mixed inputs, and any joint
binary effect. Acceptance guesses identity.

Find and attain the largest average success for every prior and budget.
The target at $r=1$ is the larger of $1-p$ and $1-8(1-p)/25$.
For $r\ge2$ the target is one. In coordinates without a reference,
characterize all maximizing pairs by operator equations, including
the tie and both deterministic priors. Determine the greatest gain
from moving from one to two reference dimensions and its unique
maximizing prior. Check both balanced values exactly.

## Scope of the signatures

The [packet](INTERFACES.md) reuses complex matrices, the Kraus sum,
the ordered system and reference indices, the complementary effects
and the weighted success function without altering their conventions.
The phase of a state vector drops out of its projector. The three new
definitions are literal, including the set of achievable real scores.
A greatest element must be exhibited. The dimensions, scalar fields
and indices are typing data. Prior and positive budget constraints
are domain conditions. A fixed probe and effect require positivity,
trace one and the two effect inequalities. The comparison takes any
two genuine maxima, whose existence the preceding theorem must prove.
No access to a purification, controlled query, rank assumption,
preferred basis for the measurement or projective restriction is added.
The error criterion is exact expected success. The result does not
optimize general noisy channels, repeated uses or gate complexity.
