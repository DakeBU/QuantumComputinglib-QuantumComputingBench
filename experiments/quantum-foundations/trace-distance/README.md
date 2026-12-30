# What a binary measurement can distinguish

For two density matrices $\rho,\sigma$ with equally likely labels, the
best possible probability of guessing correctly is $(1+D)/2$, where

$$
D = \tfrac12\operatorname{Tr}|\rho-\sigma|.
$$

Here $|H|=\sqrt{H^\dagger H}$. The [matrix conventions](TestLayout.lean)
use the ordinary trace and column action. `mass` is the full trace norm.
`gap` is half the norm of a difference. Watrous uses the term trace
distance for the full norm in [Chapter 1, p. 34](https://cs.uwaterloo.ca/~watrous/TQI/TQI.1.pdf).
The factor matters when converting distinguishability to a probability.

## A single effect determines both outcomes

For $0\preceq E\preceq I$, guess the first label on effect $E$ and the
second on $I-E$. Write $g(E,H)=\operatorname{Re}\operatorname{Tr}(EH)$.
Separate any Hermitian $H$ in its [eigenbasis](SpectralParts.lean) into
$H=P-N$ with $P,N$ positive and $|H|=P+N$. Let $E_+$ have eigenvalue one
on the strictly positive spectrum of $H$ and zero elsewhere. Then
$E_+P=P$, $E_+N=0$ and $E_+^2=E_+$.

For any effect, factor $P=VV^\dagger$ using the
[finite column factorization](../channels/ChannelFactor.lean).
Cyclicity gives $g(E,P)=\operatorname{Tr}(V^\dagger E V)\ge 0$.
Applying the same argument to $I-E$ bounds this by $\operatorname{Tr}P$.
Subtracting $g(E,N)\ge0$ and using $E_+$ for equality gives the
[variational formula](TestBounds.lean)

$$
\max_E g(E,H)=\operatorname{Tr}P
   =\frac{\operatorname{Tr}|H|+\operatorname{Tr}H}{2}.
$$

For prior $p\in[0,1]$ set $H=p\rho-(1-p)\sigma$.
Success is $1-p+g(E,H)$. Since $\operatorname{Tr}H=2p-1$,
the [optimal success probability](Decision.lean) is

$$
\frac{1+\operatorname{Tr}|p\rho-(1-p)\sigma|}{2}.
$$

Dropping the signed trace before substituting a general prior would
give the wrong answer, for example when $p=1$. Equal traces allow
the shorter formula for the maximum signed or absolute difference of
the two outcome probabilities. Idempotence and positivity of $E_+$
give complementary orthogonal projections, including in the presence
of a kernel.

## Why a channel cannot improve the guess

For arbitrary positive $A,B$ the same test bound gives
$\operatorname{Tr}|A-B|\le\operatorname{Tr}A+\operatorname{Tr}B$.
Apply it to $\Phi(P),\Phi(N)$. Their supports may overlap, but positivity
and trace preservation suffice to get

$$
\operatorname{Tr}|\Phi(H)|\le\operatorname{Tr}|H|.
$$

[Contraction](Contraction.lean) covers **Hermitian inputs** and
complex-linear positive trace-preserving maps between finite matrix
spaces. The channel corollary obtains positivity through the existing
[Kraus characterization](../channels/ChannelLift.lean) and
[instrument action](../measurement-instrument/MixedInstrument.lean).
[Metric laws](GapMetric.lean) hold for arbitrary Hermitian pairs.
For normalized states the distance is in $[0,1]$.

A [strict example](DiscardTest.lean) sends every qubit state to the
one-dimensional state by taking its trace. Its Choi matrix is the identity.
Two distinct basis states have gap one before the channel and zero after.
The zero-dimensional space has no trace-one state.

## Evidence and reproduction

The [contract](CONTRACT.md) records source scope, including the restriction
of Watrous (3.241). One agent [reconstructed](decoded.md) five
[statement interfaces](INTERFACES.md) independently of the source.
Another [compared](comparison.md) the reconstruction against the sources.
A separate static review covered the proofs and strict example. This
experiment awaits library admission and makes no learner or circuit claims.

Run from the repository root.

~~~sh
lake build Mathlib.Analysis.Matrix.PosDef Mathlib.LinearAlgebra.Matrix.Trace \
  Mathlib.LinearAlgebra.Matrix.Kronecker Mathlib.Analysis.InnerProductSpace.PiL2 \
  Mathlib.Analysis.Matrix.Order Mathlib.Tactic.Linarith Mathlib.Tactic.Ring
lake env python3 -B experiments/quantum-foundations/trace-distance/replay.py
~~~

The [replay](replay.py) checks [input hashes](binding.json) and statement
headers, then builds ten upstream and eight local files in a fresh directory
with warnings as errors. The [graph check](TestGraph.lean) walks proof
values from eight roots to 49 local declarations including 28 public
theorems. It records type references separately and checks the axiom list.
A reference only in a type cannot satisfy a required proof dependency.
