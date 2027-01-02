# Which probes and tests suffice for one channel use?

The device applies one of two known channels $\Phi,\Psi$ with prior
probabilities $p$ and $1-p$. Send the system through once, leaving a
reference untouched. The input space has dimensions $d$ and $r$ in
that order. The output space has dimensions $f$ and $r$. For a unit
vector $v$ write

$$
P_v=vv^\dagger,\qquad A_v=(\Phi\otimes\mathrm{id}_r)(P_v),
\qquad B_v=(\Psi\otimes\mathrm{id}_r)(P_v).
$$

For positive $d,r$, the greatest average probability of a correct
decision over all joint inputs and binary measurements is

$$
\max_{\|v\|=1}\frac{1+\|pA_v-(1-p)B_v\|_1}{2}.
$$

Here $\|H\|_1=\operatorname{tr}\sqrt{H^\dagger H}$. The maximum is
attained by a **pure joint input and a projective test**.
The system part alone can be mixed. The [qubit example](../channel-priors/README.md)
illustrates why discarding that distinction can change the answer.

## Why choosing a mixture cannot help

Let $E$ accept the first channel. For any fixed input, the
[binary decision theorem](../trace-distance/Decision.lean) produces
an optimal projector and gives the weighted trace-norm expression.
The outputs are states because complete positivity applies also to
the reference, and trace preservation keeps its marginal unchanged.

Now fix $E$ and decompose a mixed input into unit vectors with weights
$w_i$. The success probability is linear in the input. Thus

$$
S\left(\sum_i w_iP_{v_i}, E\right)
=\sum_i w_i S(P_{v_i}, E)
\le \sum_i w_i\max_F S(P_{v_i},F)
\le \max_{\|v\|=1}\max_F S(P_v,F).
$$

Every term uses the same $E$ before the inequality. At a valid upper
bound $b$, the shortfall is a sum of nonnegative numbers
$w_i(b-S(P_{v_i},E))$. It vanishes exactly when **one common test**
reaches $b$ on every component of positive weight. This includes
nonorthogonal ensembles. Components of zero weight impose no test
condition. See [ProbeEnsemble.lean](ProbeEnsemble.lean).

For example, take the identity and a bit flip with equal priors.
Each computational basis vector allows perfect discrimination. The
two inputs swap which outcome signals the identity. Their equal
mixture gives identical outputs, so every test scores $1/2$.
Separate perfect measurements therefore do not imply a perfect
measurement of the mixture.

## Attainment and scope

[PureMaximum.lean](PureMaximum.lean) proves continuity of the matrix
expression and compactness gives a maximum on the nonempty unit sphere.
[OptimalProbe.lean](OptimalProbe.lean) combines that maximum with the
projective witness. At a deterministic prior the formula gives one.
For an empty input space the upper-bound equivalence remains valid
and the existence claim does not apply.

This is a local Part III experiment for fixed reference dimension.
It makes no assertion about computation time, repeated uses, production
admission or benchmark performance. The [problem](CONTRACT.md),
[formal packet](INTERFACES.md), [blind reconstruction](decoded.md),
[comparison](comparison.md) and [proof map](topology.md) record the
scope of the AI checks.

## Reproduce

From the repository root with the pinned Lean version and LF checkout,
run the following after obtaining the Mathlib imports.

~~~sh
lake env python3 -B experiments/quantum-foundations/one-use/replay.py
~~~

The [checker](replay.py) verifies [file hashes](binding.json),
compares the public statements with the packet, recompiles the modules
in an empty temporary directory with warnings as errors, and checks
the transitive axioms and [proof references](ProbeGraph.lean).
It prints the graph as JSON. The digest checks consistency relative
to this checkout. It does not authenticate the checkout.
