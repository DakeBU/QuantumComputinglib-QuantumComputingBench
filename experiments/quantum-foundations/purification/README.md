# How large a reference does a state need?

A finite density matrix $ρ$ has a normalized purification in a reference
of dimension $r$ exactly when $\operatorname{rank}ρ\le r$. At $r=1$ this
is the [extreme point criterion](../../qit-first-slice/purity/README.md).
For example, the maximally mixed qubit needs two dimensions. Adding an
unused third dimension is harmless. No dimension-zero reference works.

This is a staged Lean experiment for Part III. The [contract](CONTRACT.md)
identifies the source claims and the additional implications. Production
admission, reader review, integration after merge and benchmark use are
separate decisions.

## Which subsystem remains?

Write the system index first and the reference index second. The
[definition](MarginalBase.lean) sums the common reference index. For any
joint matrix $X$ and any system test $M$ the
[characterization](Marginal.lean) gives

$$
 Y_{ij}=\sum_k X_{(i,k),(j,k)}
 \quad\Longleftrightarrow\quad
 \operatorname{tr}(YM)=\operatorname{tr}\bigl(X(M\otimes I)\bigr)
 \quad\text{for all } M.
$$

The left side holds for every pair of indices. Expanding the trace proves
the forward direction. In the reverse direction the test with a single
one at $(j,i)$ reads out $Y_{ij}$. The map preserves the ordinary trace
and takes positive semidefinite matrices to positive semidefinite matrices
because it adds principal submatrices.

## Constructing and comparing witnesses

For amplitudes $ψ(i,k)$ let $C_{ik}=ψ(i,k)$. Tracing the reference out
of $ψψ^\dagger$ gives $CC^\dagger$. The rank of this product is at most
the number of columns of $C$. Conversely, take the spectral decomposition
$ρ=\sum_j w_j u_j u_j^\dagger$. Assign every nonzero eigenvalue its own
reference coordinate, put $\sqrt{w_j}u_j$ in that column and put zeros
elsewhere. Such an assignment exists precisely under the rank bound.
The trace of the product is the squared norm of $ψ$, giving normalization.
The [factorization](Purification.lean) itself works for arbitrary positive
semidefinite matrices.

For reference sizes $r\le s$, first embed the smaller reference into
the larger by the initial coordinates. Two purifications of the same
matrix have identical Gram matrices of system slices. Lean's inner product
conjugates its first argument, so the pair $(i,j)$ uses entry $(j,i)$ of
the marginal. Consequently every linear combination of slices has the
same norm on both sides. The map matching the two families respects all
linear relations, descends through the kernel and is an isometry on the
span. [Extend it](ReferenceIsometry.lean) to the common ambient space
and compose with the embedding. This argument also covers dependent
slices and zero vectors. The [converse](ReferenceBoundary.lean) follows
from inner product preservation. This establishes existence with exact
phase. It gives no gate or access cost.

## Application to a local measurement

Use the [finite instrument](../measurement-instrument/LeanInstrument.md)
with a recorded outcome $i$ and alternatives $a$. Extend each operator
$K_{ia}$ to $K_{ia}\otimes I_R$. For an arbitrary joint input, including
an entangled state, [InstrumentMarginal.lean](InstrumentMarginal.lean)
shows that tracing out $R$ commutes with each unnormalized outcome branch.
The same branch weight is obtained by acting on the system marginal alone.
Cyclicity moves the operators onto a test, reducing the calculation to
the characterization above.

If $\sum_{i,a}K_{ia}^\dagger K_{ia}=I$, discarding the outcome preserves
every reference expectation. The reference test commutes through each
extended operator with the appropriate input and output identities.
Trace preservation for the complete extended family then applies. This
last conclusion concerns the sum over outcomes. Conditioning on a
particular outcome can change the reference state.

## Checks and limits

The [interface](INTERFACES.md) went to a separate agent for
[blind decoding](decoding.md). A second agent compared that reconstruction
to the [source](comparison.md) and independently verified the PDF digest.
The contract records the earlier page inspection. A further agent checked
proof reuse and boundary cases. These are agent reviews. They carry no
human approval.

[Regression checks](MarginalChecks.lean) cover a Bell vector with a complex
global phase, the sign of an imaginary off-diagonal entry, all reference
sizes for the maximally mixed qubit and a zero-dimensional domain.
The [exporter](MarginalGraph.lean) traverses local dependencies in compiled
values from five roots and lists type references separately. The 20 rows
include the definition, 12 public theorems, four private helpers and three
compiler-generated declarations. The [lock](binding.json) binds the
inputs and the digest of the full graph. Proof references and transitive
axioms are checked separately. A declaration count does not measure
mathematical depth.

From the repository root with the pinned toolchain and packages, build
the trusted production and Mathlib imports first. The replay compiles
four upstream experiments and eight local modules in a fresh directory
with warnings treated as errors.

~~~sh
lake build QuantumBlockEncoding.ConcreteSemantics Mathlib.Analysis.Convex.Extreme \
  Mathlib.Analysis.Matrix.PosDef Mathlib.LinearAlgebra.Matrix.Rank \
  Mathlib.Analysis.Complex.Basic Mathlib.LinearAlgebra.Matrix.PosDef \
  Mathlib.LinearAlgebra.Matrix.Trace Mathlib.LinearAlgebra.Matrix.Kronecker \
  Mathlib.Analysis.InnerProductSpace.PiL2 Mathlib.Tactic.FinCases
lake env python3 -B experiments/quantum-foundations/purification/replay.py
~~~
