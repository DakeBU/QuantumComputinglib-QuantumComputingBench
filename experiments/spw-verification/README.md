# Measuring the fidelity of a path state with local measurements

[This experiment](../../website/research/state-preparation-wiki.json) uses the
same nearest-neighbor signs as [the structured preparation](../spw-structured/README.md)
on one-bit sites. It specializes to uniform magnitudes and adds local
quarter-turn phases. A classical sampler picks one Pauli product per copy.
Its probabilities compensate for calibrated readout errors. It never lists
the exponentially many products or estimates the full density matrix.

Run from the repository root with Python 3.11+.

~~~sh
python -B -m unittest discover -s experiments/spw-verification -v
python -B experiments/spw-verification/examples.py
~~~

The implementation uses the standard library. One additional overflow
regression runs when NumPy is present. From this directory a simulated run is

~~~python
from fractions import Fraction as F
from examples import synthetic
from path_state import PathState
from witness import Protocol

target = PathState([3, 1, 2, 1, 0], 13)
protocol = Protocol(target, F(1, 100))
plan = protocol.plan(epsilon=F(1, 20), delta=F(1, 20))
cost = plan.resources()
result = plan.estimate(synthetic(plan, 20261229))
~~~

The example supplies signed parity fixtures for a mixture with fidelity
$3/4$. It uses synthetic random bits. For a measurement run, fix the plan
and commit the input copy before `ticket = plan.draw(getrandbits)`. Apply
`protocol.setting(ticket).basis()` in order, then measure only the sites
in its `mask`. Pack their classical bits in their original positions, zero
elsewhere. Repeat for exactly `plan.shots` fresh copies, preserving all
ordered `(ticket, bits)` pairs for `plan.estimate`. A failed draw invalidates
the run. Never select transcripts by their observed values. Code validates
record shape and count. It cannot enforce fair coins, causal isolation,
honest measurements or accurate calibrations.

## From the circuit to the local measurement

Write $d=2^n$, $n\ge1$. Wire zero is least significant and comes first in
the returned axis string. Bit $j$ of the edge mask selects the sign on
$(j,j+1)$. Write $E$ for this edge set, $p_j$ for the local exponents in
$\{0,1,2,3\}$, $S=\operatorname{diag}(1,i)$, and
$e(x)=\sum_{(j,k)\in E}x_jx_k$. The target is

$$
|f\rangle = U|0^n\rangle,\qquad
U=\left(\bigotimes_j S^{p_j}\right)\prod_{(j,k)\in E}CZ_{jk}\ H^{\otimes n},
\qquad
f_x=d^{-1/2}i^{\sum_j p_jx_j}(-1)^{e(x)}.
$$

The [cores](path_state.py) pass the current bit to the next site. Given
previous bit $a$ and local bit $b$, the sole allowed outgoing bit is $b$,
and the weight is $i^{p_jb}(-1)^{ab[(j-1,j)\in E]}$. Start with $a=0$
and drop the outgoing bit at the final site. The unique path proves the
formula, with the scalar $d^{-1/2}$ applied once. The bond is at most two.
At an active edge the two possible incoming values give orthogonal
right-hand vectors, since their phases differ by the sign of the next
uniform bit. At an inactive edge the state factors across that cut.

For a binary mask $s$ set $P_s=UZ^sU^\dagger$ and $P_0=I$.
Expanding the input projector yields

$$
|f\rangle\langle f|=d^{-1}\sum_s P_s,\qquad
F=\langle f|\rho|f\rangle.
$$

The input $\rho$ may be any state on the $n$ measured qubits, including a
reduced state after discarding work. This fidelity cannot test that work.
Before conjugation by local phases, $P_s=(-1)^{e(s)}X^s Z^z$ where $z_j$
is the XOR of the selected neighbors of $j$. This follows by expanding
$e(x\oplus s)-e(x)$ modulo two. There are an even number $m$ of positions
with $s_j=z_j=1$, since each internal selected edge is counted twice
modulo two. Each such position replaces $XZ$ by $-iY$, giving a real
sign $(-1)^{e(s)+m/2}$. Conjugating by S cycles
$X\to Y\to-X\to-Y\to X$ and fixes Z. Thus the unsigned factor depends
only on the triple of adjacent mask bits. Keep the overall sign separately.

Measure Z directly, X after H, and Y after $S^\dagger$ then H. Skip I.
Multiply $(-1)$ to the power of the reported Hamming weight by the retained
sign. For example the full mask on three joined sites with zero local
exponents gives $-YXY$. The X and phase conventions follow the definitions
in [PrimitiveSemantics](../../QuantumBlockEncoding/PrimitiveSemantics.lean)
and [PrimitiveMacros](../../QuantumBlockEncoding/PrimitiveMacros.lean).
The [shared gate counter](../phase-gradient/gates.py) accepts the emitted
traces. No Lean implication for the measurement or inference is assumed.

## Why the setting law depends on readout quality

Fix one nominal symmetric flip rate $0\le r_{j,A}<1/2$ for each active
axis $A=X,Y,Z$ on each wire, or one rate shared by all. Put

$$
\lambda_s=\prod_{j:A_j(s)\ne I}(1-2r_{j,A_j(s)}),\quad
W=\sum_{s\ne0}\lambda_s^{-1},\quad
B=W/d,\quad q_s=1/(W\lambda_s).
$$

Under independent nominal flips, independent also of the ideal outcomes,
the signed parity $R$ satisfies
$\mathbb E[R\mid s]=\lambda_s\operatorname{Tr}(\rho P_s)$.
Sample only nonidentity masks. The known identity contributes $1/d$.
Then $V=1/d+BR$ has mean $F$ and variance $B^2-(F-1/d)^2$.
The point estimate clips the sample mean to $[0,1]$. Only the raw mean
is asserted unbiased in this model.

This minimizes the worst-case single-copy variance among scores unbiased for every state and based
only on a sampled nonidentity setting and its one reported parity.
Every score is $a_s+b_sR$. The operators $P_s$ are trace-orthogonal by
unitary conjugation. Unbiasedness for all states therefore forces
$\sum q_sa_s=1/d$ and $q_s b_s\lambda_s=1/d$. At $I/d$ the variance is

$$
\operatorname{Var}_q(a_s)+d^{-2}\sum_{s\ne0}\frac1{q_s\lambda_s^2}
\ge B^2
$$

by Cauchy–Schwarz. Equality requires constant intercept and precisely
the law above. The proposed score attains it. Collective measurements,
several parities from the same record, or a noiseless inverse preparation
are different experiments.

The [integer recurrence](chain.md) computes every local factor from three
bits and stores four suffix masses per cut. It assigns weight one to
identity, which occupies the first D integer tickets for the common
denominator D. The public ticket range has size $T=DW$ and starts at
zero. Add D before selection. This handles arbitrary holes in the path
and anisotropic rates without building a dense distribution.

## Error budget, drift and stopping

Choose an absolute rate radius $u\ge0$ with every $r_{j,A}+u<1/2$.
The actual flip rates must be nonnegative and within $u$. Conditional on
the setting and ideal outcomes, the flips must be independent across sites.
The rate at each site may vary within its interval. Also allow an extra
conditional total variation distance $v\in[0,1]$ between the resulting
signed parity law and the actual law. Such a bound for coherent basis
errors or unexplained correlations must be supplied separately.

Each attenuation ratio differs from one by at most $2u/(1-2r_{j,A})$.
Expand the product of one plus each signed error and apply the triangle
inequality, pointwise before averaging over the ideal outputs. A change of
total variation $v$ changes the expected sign by at most $2v$. The total
absolute bias of the raw single-copy score is therefore at most

$$
b = \frac1d\sum_s\left(
 \prod_{j:A_j(s)\ne I}\left(1+\frac{2u}{1-2r_{j,A_j(s)}}\right)-1
\right)+2Bv.
$$

The identity summand is zero. A second four-mass recurrence evaluates
this bound. Equal marginal rates alone do not establish independence.
For example two flips always occurring together leave their product
unchanged. The nominal product attenuation then overcorrects. If the
calibration event has its own failure probability, add that failure
probability to the total guarantee or allocate the budgets in advance.

Fix $0<\delta<1$ and $b<\epsilon<1$ before collecting data. For each
trial, condition on prior history and the current input state, fixed
before fresh setting randomness. The target is the average of the
resulting conditional fidelities $F_t$. This reduces to $F$ for IID
copies. Write $m_t$ for the conditional expectation of $V_t$ before the
setting draw. Then $|m_t-F_t|\le b$. The centered conditional variable
has mean zero and range length $2B$. Its log moment-generating function
has second derivative equal to the exponentially tilted variance, at most
$B^2$ by the same interval bound. Integrating twice from zero gives
$\log\mathbb E[e^{h(V_t-m_t)}\mid\text{past}]\le h^2B^2/2$.
Iterate conditional expectations and apply the exponential Markov bound
at $h=\pm(\epsilon-b)/B^2$ to obtain

$$
\Pr\left[\left|N^{-1}\sum_t(V_t-F_t)\right|>\epsilon\right]
\le 2\exp\left(-N(\epsilon-b)^2/(2B^2)\right).
$$

No independence across trials is needed beyond this conditional model.
If the source sees $s$ in advance and $n\ge2$, it can prepare $U|y\rangle$
for nonzero $y$ with $s\cdot y=0$ modulo two. This has zero fidelity
but gives exactly the target's parity for that setting under nominal noise.

Use the following integer budgets, with exact rational inputs.

$$
N=\left\lceil\frac{2B^2}{(\epsilon-b)^2}
      \left\lceil\log_2(4/\delta)\right\rceil\right\rceil,\qquad
k=\lceil\log_2 T\rceil,\qquad
A=\left\lceil\log_2(2N/\delta)\right\rceil.
$$

The binary log upper bounds the natural log here. This assigns at most
$\delta/2$ to statistical error. Draw $k$ fresh uniform bits per attempt,
accepting the first integer below T. For $T=1$ no bits are needed. Couple
each draw to an unlimited rejection sampler. The chance any trial uses
more than A attempts is at most $N2^{-A}\le\delta/2$. In every other case
the two transcripts agree. Thus abort or a completed interval missing
the target average has probability at most $\delta$. Clipping cannot
increase distance to the target. A fixed budget is essential here.

## Resource model and evidence

The experiment consumes at most N copies, $N A k$ random bits, $nN$
single-site measurements and $2nN$ basis gates in depth at most two per
copy. `resources()` reports exact mean basis and read counts under the
ideal ticket law using additive costs with identity removed. The ideal
reference preparation alone takes $n+3|E|+\#\{j:p_j\ne0\}$ gates in
depth at most eight on a line, using H–CX–H for each controlled sign and
alternating edge colors. If this is the source, charge that cost for each
copy. Arbitrary experimental sources must supply their own acquisition
cost. No claim about pulse duration or wall time follows from these counts.

The input has $n$ phase symbols, $n-1$ edge bits and up to $3n$ rational
rates plus the error parameters. See [the bit analysis](chain.md) for
preprocessing and each lookup. Use the reduced sizes of the derived
reciprocals and calibration factors there. Each is constructed by a
constant number of rational operations. Per copy allow up to A comparisons
of k-bit draws, one ticket selection, a linear number of shifts and
bit operations on n-bit masks, and one signed counter of
$O(1+\log N)$ bits. Replaying an archived transcript pays another selection
per record. Store $N(k+n)$ packed bits for that archive or stream the
records. All confidence arithmetic uses integers and fractions. The
example's decimal display is separate.

At $\epsilon=\delta=1/20$ with exact calibration, no added TV error,
all path edges and equal flip rates, the sufficient copy counts are

| Sites | No flips | 1% per site | 5% per site |
| ---: | ---: | ---: | ---: |
| 4 | 4,922 | 5,603 | 9,706 |
| 16 | 5,600 | 9,106 | 72,688 |
| 64 | 5,600 | 39,142 | 157,746,280 |

In the ideal model $B=1-1/d$. For equal rate $r$ every selected site is
active, so the binomial expansion gives
$B\ge((1-r)/(1-2r))^n-1/d$, with equality on an edgeless path.
Even a product target can have an exponential copy budget under this
specific noisy protocol. The minimax calculation concerns a fixed
measurement and scoring class. It is no lower bound for all possible
verification procedures.

Independent AI decoding of three anonymous circuits recovered all 44
signed measurements, including their matrix phases. Separate AI code and
math review tested 2,420 targets, enumerated flip patterns for 741
nonidentity masks, and caught an overflow when rational components used
machine-width integers. Inputs now convert both components before
arithmetic. The integer sampler, circuit tests and statistical checks are
finite diagnostics. These are original derivations for the
[verification route](../../website/research/state-preparation-wiki.json).
The [atlas](../../website/research/atlas.json) lists preparation and
verification as separate premises. No hardware result, paper-specific
shadow method, Lean proof or production graph change is claimed. The
[hardware source record](../../website/research/sources.json) still needs
primary-text review.
