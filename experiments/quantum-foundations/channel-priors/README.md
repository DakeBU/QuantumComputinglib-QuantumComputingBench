# When is an extra qubit most useful?

A device either leaves a qubit unchanged with probability $p$ or applies
the [noise channel](../channel-testing/QubitSeparation.lean) with probability
$q=1-p$. The three Kraus operators are $3Z/5$, $4|0\rangle\langle1|/5$
and $4|1\rangle\langle0|/5$, where $Z=\mathrm{diag}(1,-1)$.
You may use the device once. What is the best probability of guessing
which channel acted?

With no auxiliary qubit, the optimal success probability is

$$
b(p)=\max\left\{q,\ 1-\frac{8q}{25}\right\}.
$$

With one untouched reference qubit, perfect discrimination is possible
for every prior. The improvement is $\min\{p,8q/25\}$. Its unique maximum
is $8/33$ at $p=8/33$. At equal priors, success rises from $21/25$ to $1$.
[PriorValue.lean](PriorValue.lean) proves these comparisons for attained
maxima, including all positive reference dimensions.

## Two strategies explain the crossing

Always guessing noise gives $q$. Alternatively, prepare
$|+\rangle=(|0\rangle+|1\rangle)/\sqrt2$ and test its projector.
Guess identity on acceptance. Identity always passes. The $Z$ branch
is orthogonal to the input, while each transition contributes $4/25$
to the probability of a false acceptance under noise. The second
strategy therefore scores $1-8q/25$. The two scores agree exactly
when $p=8q/25$.

To see why a third strategy cannot beat both, take any density matrix
$\rho$ and any effect $0\preceq E\preceq I$. Write $T=Z\rho Z^\dagger$.
[QubitResidual.lean](QubitResidual.lean) expands the Kraus sum as

$$
N(\rho)=\frac8{25}\rho+\frac{16}{25}(I-\rho)+\frac1{25}T.
$$

This uses trace one. Each summand is positive semidefinite. In particular,
$I-\rho=J\rho^\mathsf{T}J^\dagger$ with
$J=\left(\begin{smallmatrix}0&1\\-1&0\end{smallmatrix}\right)$.
On substituting into the average success probability we obtain

$$
q+\left(p-\frac{8q}{25}\right)\operatorname{tr}(E\rho)
-\frac q{25}\left[16\operatorname{tr}(E(I-\rho))+\operatorname{tr}(ET)\right].
$$

The first trace lies in $[0,1]$. The bracket is nonnegative, giving
the claimed bound. A zero trace of a product of two positive matrices
forces the product to vanish. Applying that [fact](../testing-equality/Separation.lean)
also to $I-E$ yields every equality case in [BarePrior.lean](BarePrior.lean).

| Prior | All optimal pairs, subject to the state and effect conditions |
| --- | --- |
| $0\le p<8/33$ | $E=0$ |
| $p=8/33$ | $E(I-\rho)=0$ and $ET=0$ |
| $8/33<p<1$ | $E=\rho$, $\rho^2=\rho$ and $\rho T=0$ |
| $p=1$ | $E\rho=\rho$ |

At the tie, for example, the input $|+\rangle$ allows every effect
$t|+\rangle\langle+|$ for $0\le t\le1$. At $p=1$ even the identity
effect works for all inputs.

## What the reference changes

For $r=1$, [ReferenceBridge.lean](ReferenceBridge.lean) explicitly removes
or inserts the singleton coordinate without changing any score. For
$r\ge2$ the [previous threshold](../channel-testing/README.md) supplies
a joint test with balanced success one. Each conditional success is at
most one. Both must equal one, so this same test works for every prior.
The Bell probe and its projector are a concrete example. The decomposition
above uses a single trace-one qubit and does not imply a corresponding
positive lower bound on entangled outputs.

## Replay

This is an isolated Part III experiment for the stated channel pair.
It carries no production admission, human review, benchmark score or
claim about other channels. See the [contract](CONTRACT.md),
[packet](INTERFACES.md), [blind reconstruction](decoded.md),
[comparison](comparison.md) and [proof map](topology.md).

On Windows disable automatic line ending conversion when cloning.
From the repository root, run

~~~sh
lake build Mathlib.Analysis.Matrix.PosDef Mathlib.LinearAlgebra.Matrix.Trace \
  Mathlib.LinearAlgebra.Matrix.Kronecker Mathlib.Analysis.InnerProductSpace.PiL2 \
  Mathlib.Analysis.Matrix.Order Mathlib.Tactic.Linarith Mathlib.Tactic.Ring \
  Mathlib.Tactic.FinCases
lake env python3 -B experiments/quantum-foundations/channel-priors/replay.py
~~~

The [script](replay.py) compares the definitions and statements with
the packet, checks the pinned toolchain and [input hashes](binding.json),
then compiles the upstream and local files in a temporary directory
with warnings as errors. It checks [compiled references](PriorGraph.lean)
and transitive axioms, printing the graph as JSON. Hashes detect changes
relative to this revision. Trust in the revision itself is separate.
