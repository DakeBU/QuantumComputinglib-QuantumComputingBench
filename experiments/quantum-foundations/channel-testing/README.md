# How much reference space does perfect channel discrimination need?

Suppose a device applies one of two known quantum channels with equal
probabilities. You may send a system through **once**, keep a reference,
then measure the output and reference together. How large must that
reference be to identify the channel with certainty?

Let the input dimension be $d$, the output dimension $f$, and the reference
dimension $r$. Take any Kraus lists for the two channels,

$$
\Phi(X)=\sum_i K_i X K_i^\dagger,\qquad
\Psi(X)=\sum_j L_j X L_j^\dagger .
$$

[ReferenceBudget.lean](ReferenceBudget.lean) proves that a successful
input exists, even allowing arbitrary mixed states, **if and only if**
there is a system matrix satisfying

$$
\rho\succeq0,\qquad \operatorname{tr}\rho=1,\qquad
\operatorname{rank}\rho\le r,\qquad
\operatorname{tr}(\rho K_i^\dagger L_j)=0 \quad\text{for every }i,j.
$$

The minimum reference dimension is therefore the smallest feasible rank
when a solution exists. A reference of dimension $d$ always suffices in
that case. Dimension one means no additional quantum memory. An empty
reference space cannot hold a state. Either Kraus list can be changed
without affecting feasibility because the other side of the equivalence
depends only on the two maps.

## Why the rank appears

Index the system first and the reference second. For a pure input $\psi$,
compare the vectors $(K_i\otimes I_r)\psi$ and $(L_j\otimes I_r)\psi$.
Their inner product is $\operatorname{tr}(\rho K_i^\dagger L_j)$, where
$\rho$ is the system marginal. Thus vanishing of all these complex numbers
makes the two output spans orthogonal. The projector onto the first span
then distinguishes the channels. Writing $\psi$ as a $d\times r$ array $V$
gives $\rho=VV^\dagger$. Conversely any witness of rank at most $r$ has
a [purification](../purification/README.md) in this same space.

A mixed input needs care. Its system marginal can have rank larger than
$r$. To recover a suitable witness, factor the joint state as $X=CC^\dagger$.
Form $B$ by concatenating the blocks $(K_i\otimes I_r)C$, and form $D$
using $L_j$. The two outputs are $BB^\dagger$ and $DD^\dagger$.
[Binary state testing](../testing-equality/README.md) gives perfect success
exactly when their product vanishes. Taking the trace gives

$$
\operatorname{tr}(BB^\dagger DD^\dagger)=\lVert B^\dagger D\rVert_F^2.
$$

Hence the product vanishes exactly when $B^\dagger D=0$. In block form,
[OutputFactors.lean](OutputFactors.lean) checks the complete condition

$$
C^\dagger (K_i^\dagger L_j\otimes I_r) C=0\qquad\text{for every } i,j.
$$

Take any nonzero column of $C$. Its diagonal entry in each block vanishes,
so normalizing the column's marginal gives the required witness of rank
at most $r$. This step also explains why mixed inputs cannot lower the
minimum reference dimension. Conversely, the witness produces a pure
probe. For a **specified** mixed input the entire block matters, including
entries between different columns.

## A one-qubit reference changes the answer

[QubitSeparation.lean](QubitSeparation.lean) takes the identity against
the channel with Kraus operators

$$
\frac35\begin{pmatrix}1&0\\0&-1\end{pmatrix},\qquad
\frac45|0\rangle\langle1|,\qquad
\frac45|1\rangle\langle0|.
$$

The sum of their adjoint products is $I$. The first trace equation
requires equal diagonal entries. The other two set both off-diagonal
entries to zero. Trace one now forces $\rho=I_2/2$, of rank two.
Thus no unassisted input works, and a single reference qubit suffices.

The Bell state $(|00\rangle+|11\rangle)/\sqrt2$ works. The noise sends
it into the span of the opposite-sign Bell state, $|01\rangle$ and
$|10\rangle$. Both channels fix the mixed state $I_4/4$, which has
the same marginal $I_2/2$. A test on this mixed input can do no
better than guessing. The [independent calculation](example-check.md)
checks these particular probes. The Lean theorem `same_marginal`
uses a purification and the exact mixed-input condition to prove the
separation without choosing a particular purification.

## Replay the experiment

This is an isolated Part III experiment. It adds no production module,
benchmark score or admitted exercise. The [contract](CONTRACT.md),
[formal packet](INTERFACES.md), [blind decoding](decoded.md),
[comparison](comparison.md), [example statements](EXAMPLE.md) and
[proof map](topology.md) record the scope of the AI reviews. No human
review or general approximation guarantee is claimed.

Use a byte-preserving checkout and the pinned Lean toolchain and dependencies.
On Windows disable automatic line ending conversion when cloning.
From the repository root, run

~~~sh
lake build Mathlib.Analysis.Matrix.PosDef Mathlib.LinearAlgebra.Matrix.Trace \
  Mathlib.LinearAlgebra.Matrix.Kronecker Mathlib.Analysis.InnerProductSpace.PiL2 \
  Mathlib.Analysis.Matrix.Order Mathlib.Tactic.Linarith Mathlib.Tactic.Ring \
  Mathlib.Tactic.FinCases
lake env python3 -B experiments/quantum-foundations/channel-testing/replay.py
~~~

The [script](replay.py) checks the Lean version, [file digests](binding.json) and both
statement packets. It compiles the 17 upstream files and five local files
in a fresh directory with warnings treated as errors, then validates
the [compiled proof graph](ChannelTestGraph.lean) and transitive axioms.
Standard output is the graph in JSON. The digest detects drift from this
checkout. It cannot authenticate the checkout itself.
