# When does a channel preserve trace distance?

Write the Hermitian difference of two states as $\rho-\sigma=P-N$
with $P,N\succeq 0$ and $PN=0$. A channel $\Phi$ preserves their
trace distance precisely when

$$
\Phi(P)\Phi(N)=0.
$$

The two matrices to compare are the images of the **parts of the
difference**. The states themselves can overlap both before and after
the channel. [NoLoss.lean](NoLoss.lean) constructs the decomposition
for arbitrary Hermitian inputs. For a given orthogonal decomposition,
positivity and trace preservation of the complex-linear map suffice.

## Where equality enters

For any positive semidefinite $P,N$, even if the difference is indefinite,
the earlier [binary test bound](../trace-distance/TestBounds.lean) gives
$\operatorname{Re}\operatorname{tr}(E(P-N))\leq\operatorname{tr}P$
for $0\preceq E\preceq I$. Its shortfall is the sum of the two
nonnegative pairings of $I-E$ with $P$ and of $E$ with $N$.
For $A=UU^*$ and $B=VV^*$, cyclicity gives
$\operatorname{tr}(AB)=\lVert U^*V\rVert_F^2$. Thus a zero pairing
forces $AB=0$. Every saturating test satisfies $EP=P$ and $EN=0$.
Since $E$ is Hermitian this also gives $PE=P$ and $PN=PEN=0$.

By the attained variational bound, equality in
$\lVert P-N\rVert_1\leq\operatorname{tr}P+\operatorname{tr}N$
produces such a test. Conversely, if $PN=0$, taking adjoints gives
$NP=0$. Then $(P+N)^2=(P-N)^2$ and $P+N$ is the positive square root.
[Separation.lean](Separation.lean) proves both implications. Applying
them before and after the channel proves the criterion.

For prior $p\in[0,1]$, the weighted matrices $p\rho$ and $(1-p)\sigma$
have total trace one. The [optimal success probability](../trace-distance/Decision.lean)
is one exactly when their product vanishes. At either deterministic
endpoint a constant decision succeeds. For an interior prior, perfect
success is equivalent to orthogonality of the supports.

## A preserved distance without recovery

[NoRecovery.lean](NoRecovery.lean) checks a qubit example with dephasing
$D$ in the computational basis. Each state is a common positive rank-one
term plus half a basis projector.

$$
\rho=\frac14\begin{pmatrix}3&1\\1&1\end{pmatrix},
\qquad
\sigma=\frac14\begin{pmatrix}1&1\\1&3\end{pmatrix}.
$$

The channel fixes their difference, whose diagonal is $(1/2,-1/2)$,
so the distance stays at $1/2$. The output product is $3I/16$.
A single linear map recovering both inputs must send
$3D(\rho)-D(\sigma)=\operatorname{diag}(2,0)$ to

$$
3\rho-\sigma=\begin{pmatrix}2&1/2\\1/2&0\end{pmatrix}.
$$

The latter determinant is $-1/4$. This rules out even a positive linear
recovery without a trace constraint. The proof also checks complete
positivity of dephasing in every finite dimension through the
[Choi criterion](../channels/ChannelKraus.lean).

## Evidence

The [contract](CONTRACT.md) extends the local testing experiment.
One AI reviewer [read](decoded.md) only the [six statements](INTERFACES.md).
A second [compared](comparison.md) that reading to the contract and earlier
definitions. An [independent plan review](topology.md) supplied the
[additional example](EXAMPLE.md). A separate static review compared all
seven headers and checked the example with rational arithmetic.
These experimental results await library admission.

From the repository root with the pinned dependencies, run

~~~sh
lake build Mathlib.Analysis.Matrix.PosDef Mathlib.LinearAlgebra.Matrix.Trace \
  Mathlib.LinearAlgebra.Matrix.Kronecker Mathlib.Analysis.InnerProductSpace.PiL2 \
  Mathlib.Analysis.Matrix.Order Mathlib.Tactic.Linarith Mathlib.Tactic.Ring
lake env python3 -B experiments/quantum-foundations/testing-equality/replay.py
~~~

The [replay](replay.py) checks [input hashes](binding.json) and all seven
headers, then compiles 15 upstream and four local files in a fresh directory
with warnings as errors. [EqualityGraph.lean](EqualityGraph.lean) follows
proof values from three roots to 23 local declarations including private
helpers. Type references are recorded separately. The replay checks the
proof dependencies, graph digest and transitive axiom list.
