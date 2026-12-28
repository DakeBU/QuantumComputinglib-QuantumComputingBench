# Hermite products with adjacent sign couplings

A controlled sign can entangle two sampled profiles while preserving every
basis probability. With axes kept together in the tensor word, one bit of
memory at an active join suffices for this coupling. Inside each axis the
original Hermite bond bound survives unchanged.

This [structured preparation experiment](../../website/research/state-preparation-wiki.json)
gives a mathematical composition of existing one-axis results and a
separate numerical implementation. The multivariate composition, Python
emitter and floating-point error estimates have no new Lean certification.

## Literal target and access

Supply $D\ge1$ triples $(m_i,k_i,L_i)$ in increasing axis order starting at
zero. Widths $m_i\ge1$ and orders $k_i\ge0$ are integers and $L_i>0$.
The code takes exact rational lengths. Also supply a set of joins
$E\subseteq\{0,\ldots,D-2\}$. Write $N_i=2^{m_i}$,
$o_i=\sum_{t<i}m_t$, $M=\sum_i m_i$. Public wire zero is least significant.
The public integer is $x=\sum_i 2^{o_i}j_i$ with $0\le j_i<N_i$.
Use $x_s$ for bit $s$ of that integer. Our samples are

$$
p_{ij}=-\pi L_i+2\pi L_i j/N_i,\qquad
f_i(j)=H_{k_i}(p_{ij}),\qquad
F(x)=(-1)^{\sum_{i\in E}x_{o_{i+1}-1}x_{o_{i+1}}}\prod_i f_i(j_i).
$$

Here $H_k$ is the positive splice
[HermitePolynomial.smoothInitial](../../QuantumBlockEncoding/HermitePolynomial.lean).
It equals $e^p$ for $p<-1$, $e^{-p}$ for $p>0$, and on $[-1,0]$ it is
$e^{-1}B_k(1+p)+B_k(-p)$, where

$$
B_k(t)=(1-t)^{k+1}\sum_{r=0}^k t^r
\sum_{s=0}^r \frac{\binom{k+r-s}{k}}{s!}.
$$

The middle piece has degree at most $2k+1$. The sign is a discrete
function of the specified bits. No smoothness of that sign or generic
multivariate polynomial expansion is assumed. The requested output is the
literal normalized **grid vector** with zero work on the all-zero input.
There is no continuum limit, interpolation outside this grid, truncation or
lossy rank compression in the exact target.

## Supplying the cores and norm

Use [HermiteFiniteChain.sourceChain_contract](../../QuantumBlockEncoding/HermiteFiniteChain.lean)
or its [local normalization form](../../QuantumBlockEncoding/ConstructiveHermitePreparation.lean)
with parameters $(k_i,m_i-1,L_i)$. This substitution is essential at
$m_i=1$. The scalar-boundary axes have bonds at most $r_i=2k_i+6$.
The [word map](../../QuantumBlockEncoding/TensorTrainWord.lean) reads a
word most significant bit first. To preserve the public index, concatenate
axis words in the order $D-1,\ldots,0$, reading each from high wire to low.

For an active join, let $u$ be the last bit of the upper axis and $v$
the first bit of the next lower one. Replace the outgoing scalar index of
the upper core by $s\in\{0,1\}$ and multiply by $[s=u]$. Replace the next
incoming scalar index by $s$ and multiply by $(-1)^{sv}$. Contraction
gives exactly $(-1)^{uv}$. When one site is both first and last, use
both factors on that core, so even two consecutive joins around a
one-wire axis work. [coupled_tt](structured.py) implements these two local
updates. An inactive join retains dimension one.

These cores factor every matricization through the index at its cut.
Hence each internal rank is at most its original $r_i$, and each active
join has rank at most two. In fact the join ranks are exact. Fix all other
bits and vary $u,v$. The resulting $2\times2$ minor is a nonzero diagonal
rescaling on each side of the sign matrix with rows $(1,1),(1,-1)$.
All profile entries are positive, and all other signs are confined to one
side or the other. Thus this minor has nonzero determinant. Inactive joins
separate two nonzero factors and have rank one. These statements depend
on the stated word order.

Write $Z_i=\|f_i\|_2$. Since the signs have modulus one,
$\|F\|_2=\prod_i Z_i$ by distributivity. Normalize axes separately and
avoid forming this potentially enormous product. For raw one-axis slices
$G_s(b)$, initialize the terminal Gram matrix to $[1]$ and sweep backward
using $U_s=\sum_{b=0}^1 G_s(b) U_{s+1} G_s(b)^\top$. Expanding the two
branches at each step gives $U_0=[Z_i^2]$. The
[local norm supplier](../../QuantumBlockEncoding/HermiteFiniteNorm.lean)
budgets at most $9\sum_i m_i r_i^3$ additions and multiplications over
these Gram computations. Obtaining each norm uses one additional
square root, and scaling the input cores also requires normalization.
Uncoupled axis cores store at most $2\sum_i m_i r_i^2$
scalars. The signed TT stores at most $2MR^2$ scalars, where $R$ is the largest
of one, the active join dimension if present, and $r_i$ for axes with
$m_i>1$. A one-wire axis has no internal cut. The updates copy or change signs of entries
within this storage bound. Neither construction uses a full amplitude table.

## One clean register for all axes

[Layout.symbolic](structured.py) supplies calls to
[ConstructiveHermitePreparation.prepare_spec](../../QuantumBlockEncoding/ConstructiveHermitePreparation.lean).
Let $q_i=\lceil\log_2 r_i\rceil$, $Q=\max_i q_i$. Place local data wire
$t$ at $o_i+t$ and local bond wire $m_i+t$ at $M+t$ for $t<q_i$.
All other wires are spectators. This injective placement represents
tensoring with identity and relabeling both rows and columns.

After the first $i$ calls in increasing axis order, the prepared axes are
in their normalized product, the remaining data are zero and **all** $Q$
work wires are zero. For the induction step the next local data and the
selected prefix of the common work register are exactly the zero input of
the cited theorem. Its clean column appends $f_i/Z_i$ and every non-clean
output entry vanishes. Linearity carries previous amplitudes unchanged.
This justifies work reuse without resetting a qubit or presuming a
specified action on dirty inputs.

For each join apply $R_y(\pi/2)$ on its higher wire, CX from the lower
wire to that target, then $R_y(-\pi/2)$ on the target. With a zero control
the rotations cancel. With a one control,
$R_y(-\pi/2)X R_y(\pi/2)=Z$. Reversing those angles would give $-Z$,
introducing an unwanted control phase. The joins act diagonally with
the specified sign even if two share a wire. The full circuit is unitary
as a composition of placed unitaries. Its first column is $F/\|F\|_2$
in the zero-work sector and zero in every other sector.

The exact-real primitive budget and a serial depth bound are both

$$
48\sum_i m_i r_i^3+3|E|.
$$

This charges two additional rotations and one CX per sign, with no
ancillas beyond the $Q$ bond wires. With independent disjoint gates,
even and odd joins form two matching layers of depth at most three each.
The data count is $M$. There are no oracle calls, measurements, restarts
or amplification. The inverse costs the same by reversing gates and
negating rotations. Placement assumes unrestricted connectivity. These
are bounds on the mathematical construction and exclude device routing,
controlled external access, fault tolerance and readout.

## Uniform errors, including the normalizer

The central grid point is exactly zero, giving $f_i(N_i/2)=1$. The
nonnegative half of the grid also gives the lower bound

$$
Z_i^2\ \ge\ \sum_{s=0}^{N_i/2-1} e^{-4\pi L_i s/N_i}
=\frac{1-e^{-2\pi L_i}}{1-e^{-4\pi L_i/N_i}}
\ \ge\ \frac{N_i}{2+4\pi L_i}.
$$

The last step uses $1-e^{-t}\le t$ and $1-e^{-t}\ge t/(1+t)$ for $t>0$.
Suppose real perturbed samples have uniform absolute error at most $e_i$.
Then $\|\Delta f_i\|_2^2/Z_i^2\le u_i=\min(N_i,2+16L_i)e_i^2$,
using both the central sample and $\pi<4$. This bound remains uniform in
grid resolution for bounded $L_i$.

For raw cores, suppose both bit slices at site $t$ have induced infinity
norm at most $a_t$ and perturbations of norm at most $d_t$ in the same
basis and dimensions. Expand the perturbed product and bound every
nonempty perturbation term by submultiplicativity. This gives the
uniform sample allowance
$e_i=\prod_t(a_t+d_t)-\prod_t a_t$, evaluated by
[core_error](structured.py) in rationals. Any separate model, grid or
sample-arithmetic discrepancy must be added to the allowance. Obtaining
the enclosures from a numeric implementation is a separate obligation.

Require $u_i<1$. Each perturbed vector is nonzero and has positive inner
product with its exact counterpart. Projecting the exact vector onto the
perturbed line shows the sine of their angle is at most $\sqrt{u_i}$.
The product overlap of the normalized factors is therefore at least
$\prod_i\sqrt{1-u_i}$. Identical signs cancel in the inner product, so

$$
\|\widetilde\psi-\psi\|_2^2
\le 2\left(1-\prod_i\sqrt{1-u_i}\right)
\le \min\left(2,\sum_i\frac{2u_i}{2-u_i}\right).
$$

The final rational bound uses $1-\prod t_i\le\sum(1-t_i)$ for
$t_i\in[0,1]$ and $\sqrt{1-u_i}\ge1-u_i$ in the rationalized denominator.
[Layout.source_error_sq](structured.py) computes this last expression.
Real sample errors matter here. Unrestricted complex phase errors need
their own bound.

To the square root of this budget add each axis compiler's **joint**
column error, including dirty work. This follows by telescoping with
ideal earlier stages and unitary implemented later stages, so each local
comparison has a clean input. No reset is used. Add any uncounted
physical gate operator errors. In particular, rounding actual rotation
angles by at most $\eta$ contributes at most $N_{Ry}\eta/2$ by
telescoping. [round_angles](structured.py) computes the sum of individual
half-errors exactly relative to the supplied binary64 numbers. The
probability of nonzero work is bounded by the squared total vector bound.
The rounding budget alone cannot certify the source or QR calculations.

## Reproduce the diagnostic

Use Python 3.11 or later and NumPy. From the repository root run

~~~sh
python -B -m unittest discover -s experiments/spw-structured -v
cd experiments/spw-structured
python -B - <<'PY'
from collections import Counter
from fractions import Fraction
from structured import Axis, Layout, numeric_circuit, round_angles
layout = Layout([Axis(3, 0, 1), Axis(2, 2, Fraction(1, 2)), Axis(2, 0, 2)], [1])
gates = tuple(numeric_circuit(layout))
print(layout.symbolic())
print(Counter(g[0] for g in gates))
print(float(round_angles(gates, 13)[1]))
PY
~~~

The diagnostic uses the existing
[stable formula cores](../hermite-polynomial/mps/mps_stable_cores.py),
[local numerical completion](../hermite-polynomial/mps/mps_ry_compiler.py)
and [recursive emitter](../hermite-polynomial/mps/recursive_ry_trace.py).
The first builds a dyadic cutoff path and polynomial subdivision core
with two exponential tails. The second uses local QR and Gray plane
rotations. Each plane with $q$ active control bits emits $2^q$ rotations
and $2(2^q-1)$ CX gates. The code remaps each local bond to the same
work area. For this example one run emitted 268 rotations and 381 CX
gates, with non-clean norm below $4\cdot10^{-16}$. Numerical counts can
depend on floating-point elimination. The tests also check a 192-wire
formula-to-core example without allocating a statevector at that width.

Cutoff separation, working precision, underflow, exact-zero pruning,
QR conditioning and primitive synthesis remain distinct issues. The
symbolic plan stores one call per axis and a pair per sign. The given
Gram and primitive budgets omit full classical evaluation of the
one-axis exact-real compiler. No uniform end-to-end bit-cost claim or
equality of the numerical trace with the Lean list follows here.
