# Optimizing the channel after measurement

Use the [finite matrix conventions](README.md) with the input and output
on the same space. This is a mathematical derivation for the experiment.
It makes no claim of literature priority or formal verification.

For a channel $\Phi$ with Kraus matrices $K_j$ (flatten the outcome and
alternative indices), define

$$
F(\rho,\Phi)=\sum_j|\operatorname{Tr}(\rho K_j)|^2,\qquad
e(\Phi)=\min_{\rho} F(\rho,\Phi),\qquad
d(\Phi)=\tfrac12\|\mathrm{id}-\Phi\|_\diamond .
$$

The minimum runs over density matrices. Entanglement fidelity uses the
**squared** overlap with the initial purification. Indeed, for any unit
$\psi$ on system then reference, tracing out the reference gives $\rho$
and $\langle\psi,(K_j\otimes I)\psi\rangle=\operatorname{Tr}(\rho K_j)$.
Summing the squared overlaps gives the formula, independently of the
Kraus representation. Every $\rho$ arises this way by purifying its
spectral decomposition.

For fixed effects $E_i$ let $\eta$ be the maximum of $e$ and $\delta$
the minimum of $d$ over all compatible instruments after forgetting the
outcome. Then

$$
\boxed{\quad
\eta=\min_\rho\sum_i\|\sqrt{E_i}\rho\|_1^2,\qquad
\delta=1-\eta .
\quad}
$$

One instrument with one Kraus operator per nonzero effect attains both.
The trace norm $\|\cdot\|_1$ sums singular values. The second equality
concerns optima. Individual channels can have $d(\Phi)>1-e(\Phi)$.

## Pointwise optimization

Fix an input and one outcome. Write $c_a=\operatorname{Tr}(\rho K_{ia})$
and $f_i=\sum_a|c_a|^2$. When $f_i>0$, take
$B=\sum_a\overline{c_a}K_{ia}/\sqrt{f_i}$. Vector Cauchy–Schwarz gives
$B^\dagger B\preceq E_i$. Thus $B=C\sqrt{E_i}$ for a contraction $C$.
Define $C$ on $\sqrt{E_i}x$ by $Bx$ and extend by zero on the orthogonal
complement. Consequently

$$
\sqrt{f_i}=\operatorname{Tr}(B\rho)\le\|\sqrt{E_i}\rho\|_1.
$$

The inequality also holds for $f_i=0$. To see sharpness write
$\sqrt{E_i}\rho=U\Sigma V^\dagger$ with square unitaries. Each diagonal
entry of $V^\dagger C U$ has modulus at most one. Taking $C=VU^\dagger$
makes all of them one and yields a single compatible Kraus operator.
Zero effects contribute zero. This proves the pointwise maximum.

If $\rho$ has full rank and $E_i\ne0$, equality forces $C$ to map each
left singular vector with positive singular value to its corresponding
right singular vector. Indeed, a convex combination with positive weights
of real parts bounded above by one equals one only at equality in every
term. The left vectors span the range of $\sqrt{E_i}$. Hence
$B^\dagger B=E_i$. Rotating Kraus coefficients within the outcome to
make $B$ first leaves the remaining effects summing to zero. They all
vanish. The optimal outcome map for this full-rank input is unique.

## One instrument for all inputs

The feasible instruments are a compact convex set in finite dimension.
For each outcome stack the columns of each $K_{ia}$ into a vector with
input index first, and sum its outer products over $a$. Each resulting
matrix is positive with output partial trace $E_i^\top$. Conversely
spectral decomposition and unstacking recover a Kraus family for every
such matrix. Fixed trace gives boundedness. The payoff is linear in
these matrices since $|\operatorname{Tr}(\rho K)|^2$ is a squared
linear functional of the stacked vector. It is convex in $\rho$.

Here is the minimax step explicitly. On any compact convex input set
let $v=\min_\rho\max_\Phi F(\rho,\Phi)$. If no instrument achieves
at least $v$ on every input, compactness gives finitely many inputs
$\rho_j$ for which the closed constraints already have empty intersection.
The compact convex set of achievable payoff vectors is then disjoint
from the closed orthant $[v,\infty)^m$, with $m$ the number of those
inputs. Strict separation gives nonnegative weights summing to one
such that every achievable weighted mean is strictly below $v$.
Nonnegativity follows from the unbounded positive rays of the orthant.
Convexity in the input would make the maximum at the weighted mixture
strictly below $v$, a contradiction. Thus the two orders of optimization
agree. This proves the first boxed formula.

Now restrict inputs to $\rho\succeq\epsilon I/d$ for $0<\epsilon<1$.
At a minimizing input, every maximizer of the worst restricted payoff
must attain the pointwise optimum, hence has one Kraus per nonzero
outcome by full rank. Write these matrices as $U_i\sqrt{E_i}$ by
extending polar isometries. Take a convergent subsequence of unitary
tuples as $\epsilon$ decreases to zero. For every state $\sigma$,
$(1-\epsilon)\sigma+\epsilon I/d$ belongs to the restricted set,
whose value is at least $\eta$. Passing to the limit proves that the
limiting tuple attains $\eta$ on the unrestricted problem in the
worst case. This argument does not assume that a minimizing state
of the original problem has full rank.

## A common output correction

For a channel difference, half the diamond norm is the supremum of
half the trace norm on joint pure inputs with an arbitrary finite
reference. To recover this from the induced trace norm definition,
embed any trace-norm-one test matrix $X$ into the Hermitian block
matrix with off-diagonal blocks $X/2,X^\dagger/2$ and zero diagonal,
using one more reference bit. Before and after applying the difference
the trace norms agree with those of the original test and its image.
A spectral decomposition and the triangle inequality reduce the
Hermitian test to a pure projector. Schmidt decomposition then allows
reference dimension $d$.

Testing the initial purification projector gives $d(\Phi)\ge1-e(\Phi)$.
For the converse after optimizing, fix a channel with $e=e(\Phi)>0$
and a minimizing input $\rho_0$. Put $c_j=\operatorname{Tr}(\rho_0 K_j)$
and

$$
B=\frac{\sum_j\overline{c_j} K_j}{\sqrt e}.
$$

The one-sided derivative of $F$ along the segment from $\rho_0$ to
any density matrix $\sigma$ gives
$\operatorname{Re}\operatorname{Tr}(\sigma B)\ge\sqrt e$.
Testing unit vectors shows $\|Bx\|\ge\sqrt e\|x\|$. The coefficients
have unit norm, so $B$ is a contraction and can be made one Kraus
operator by a unitary change of Kraus basis for the **forgotten channel**.
This change need not preserve individual outcomes. It is used only in
the proof.

Write $B=U|B|$. Apply the same output unitary $U^\dagger$ to every
original Kraus operator. This physical correction preserves each
effect. The corrected forgotten channel has a Kraus representation
containing $K=|B|$ with $tI\preceq K\preceq I$ for $t=\sqrt e$.

Given a joint pure input $\psi$ and a unit test vector $b$, put
$x=|\langle b,\psi\rangle|$. Since
$\|K-(1+t)I/2\|\le(1-t)/2$, the expectation of the input projector
minus corrected output on $b$ is bounded above by

$$
x^2-|\langle b,(K\otimes I)\psi\rangle|^2
\le x^2-\max(0,(1+t)x/2-(1-t)/2)^2\le1-t^2 .
$$

The middle expression is increasing on $[0,1]$, as the subtracted
positive part is bounded by $x$ and has slope at most one. The
traceless difference has at most one positive eigenvalue because it
is nonpositive on the orthogonal complement of $\psi$. Its half trace
norm is therefore at most $1-e$.

Apply the correction to a maximizing instrument. Its worst fidelity
cannot increase beyond $\eta$, and the distance lower bound forces
both optima simultaneously. The correction preserves the number of
Kraus operators per outcome. If $e=0$, the original distance is already
one by the projector test. In the POVM optimization $\eta>0$ since
$\sum_i\sqrt{E_i}\succeq I$ and the Lüders choice gives at least
the reciprocal of the outcome count by Cauchy–Schwarz.

## Why the qubit case differs

For two dimensions $S_i=\sqrt{E_i}$ obeys
$S_i^2-(\operatorname{Tr}S_i)S_i+(\det S_i)I=0$.
At $\rho=I/2$ the Lüders operators therefore satisfy

$$
\sum_i\operatorname{Tr}(\rho S_i) S_i
=\tfrac12\left(1+\sum_i\sqrt{\det E_i}\right) I = c I .
$$

This certifies a minimum of $c$ by the derivative test. All products
$S_i\rho$ are positive and saturate the pointwise bound. Hence
$\eta=c$ and $\delta=1-c$. Since the witness is full rank, equality
requires the Lüders outcome maps, up to Kraus representation, for
either criterion. The qutrit example shows where this rule stops.

A pure system input can hide the cost seen by a reference. For the
six effects $(I\pm\sigma_j)/6$ along the three Pauli axes the value
is $1/2$. For any pure input with Bloch vector $r$ the Lüders overlap
is $\sum_{j,\pm}(1\pm r_j)^2/12=2/3$, since $\|r\|=1$.
The six axial checks in the test file exercise this distinction.

## Executable certificate

The checker accepts $K_{ia}=\sqrt{w_{ia}/D}\,M_{ia}$ and $\rho=R/N$
with $N=\operatorname{Tr}R$. Set

$$
z_{ia}=\operatorname{Tr}(M_{ia}R),\quad
q_i=\sum_a w_{ia}|z_{ia}|^2,\quad
S_i=\sum_a w_{ia}\overline{z_{ia}}M_{ia},\quad
A_i=\sum_a w_{ia}M_{ia}^\dagger M_{ia}.
$$

Let $Q=\sum_i q_i$ and $G=\sum_i S_i$. The checker returns
$F=Q/(DN^2)$. Convexity and the directional derivative above show
that this input minimizes the supplied channel's fidelity exactly when

$$
N(G+G^\dagger)-2QI\succeq0 .
$$

If also $G$ is Hermitian, the aligned Kraus operator is already positive
and the distance bound is exact without correction. When $Q=0$ the
projector test suffices.

To certify optimality **over all instruments** at this minimizer,
the checker requires equality in every pointwise bound. For $q_i>0$
it checks

$$
S_iR\succeq0,\qquad (S_iR)^\dagger(S_iR)=q_i R A_i R .
$$

Thus $S_iR$ is the unique positive square root of $q_i R A_i R$.
Its trace is $q_i$, so
$\operatorname{Tr}\sqrt{R A_i R}=\sqrt{q_i}$. After division by
$N\sqrt D$ this is the required trace-norm equality. For $q_i=0$
the test is $R A_i R=0$. These checks suffice even at singular inputs.
Failure to saturate at a supplied minimizer alone does not exclude
saturation at a different one.

## Verification boundary

The executable checks integer matrix equalities and positivity using
positive multiples of Schur complements. At a zero diagonal, positivity
requires the corresponding row and column to vanish by the two-dimensional
principal minors. The tests cover supplied matrix data. The minimax
and dilation arguments are mathematical proofs in this note.

The local predecessor supplies a coherent Hilbert-product isometry.
A formal successor still needs a checked conversion to a tensor basis,
density and partial trace identities, a shared channel representation,
the optimization lemmas and the full Lean and publication gates. The
matrix calculations introduce no production API and certify no oracle,
amplification or circuit costs.
