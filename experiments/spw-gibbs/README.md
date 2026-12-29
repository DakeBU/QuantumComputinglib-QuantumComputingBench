# An exactly solvable Gibbs sampler for a weighted XX chain

This [low-temperature experiment](../../website/research/state-preparation-wiki.json)
gives a finite-dimensional KMS generator, an explicit mixing rate and a
finite-bit implementation with a full trace-norm budget. The key access
assumption is the ability to reset **qubits after a compiled change of
basis**. Each reset generally acts on the entire chain in the physical
frame. For a bounded-range bath see the disconnected subfamily below.
No assumption about access to an energy oracle or a prepared Gibbs state
is needed.

From the repository root, use Python 3.11+ and NumPy for the tests.

~~~sh
python -B experiments/spw-gibbs/examples.py
python -B -m unittest discover -s experiments/spw-gibbs -v
~~~

From this directory, construct both circuits as follows.

~~~python
from fractions import Fraction as F
from thermal import XX, plan
from secrets import randbits

c = XX(8, 0, 1, 32)
for direct in (True, False):
    p = plan(c, F(1, 100), direct=direct)
    print(p.k, p.bits, p.cost, p.errors())
    # One randomized circuit, in execution order. None means leave that wire alone.
    before, reset_to, after = p.decode, p.draw(randbits), p.encode
~~~

For this example the direct preparation uses 28 adjacent Givens rotations,
4 Z gates, 8 resets and 112 fair bits. The finite-time channel at
$t=12\log 2$ uses 56 rotations, 8 Z gates and at most 8 resets and 224
bits. The latter preserves some information from the input. Its error
caps for mixing, thermal probabilities and rotations are respectively
0.003904, 0.000190 and 0.003418 (rounded up). These are logical budgets.
[Compilation and costs](compiler.md) describes how to add device errors.
The requested state is the **average** output, with the random record
discarded. One sampled bit string does not describe that density matrix.

## Physical target and change of basis

Let $n\ge 1$ and use qubit zero as the least significant bit. Let
$P_j=|1\rangle\langle1|_j$ and take exact rational inputs $h$ of either
sign, $J\ge0$ and finite $\beta\ge0$. On the open chain set

$$
H=h\sum_{j=0}^{n-1}P_j-\frac{J}{2n}\sum_{j=1}^{n-1}
\sqrt{j(n-j)}(X_{j-1}X_j+Y_{j-1}Y_j).
$$

At $J=0$ the warm-up is a product of independent thermal qubits.
For $J>0$, $n\ge3$, denote successive edge terms by $B_j,B_{j+1}$.
On a single excitation $e_{j+1}$ their commutator gives
$J^2\sqrt{j(n-j)(j+1)(n-j-1)}\,e_{j-1}/n^2$.
The uniform total field commutes with hopping.

In the one-excitation sector the matrix is $T=hI-JA/n$ with path
weights $A_{j-1,j}=A_{j,j-1}=\sqrt{j(n-j)}$. Put $N=n-1$.
On normalized symmetric weight states of $N$ auxiliary bits, the sum
of single-bit X operators has matrix $A$. Indeed each weight-$i$
string has $N-i$ neighbors at weight $i+1$ and each neighbor has $i+1$
predecessors. Tensor Hadamards conjugate this sum to the sum of Z's.
Grouping the signs of their entries by the intersection of the two
strings gives the orthogonal diagonalizer

$$
O_{ir}=\sqrt{\frac{\binom Ni}{2^N\binom Nr}}\,[z^r](1-z)^i(1+z)^{N-i},
\qquad d_r=h-J(N-2r)/n,\qquad T=O\,\mathrm{diag}(d_r)\,O^\top.
$$

This also rules out a hidden commuting short-range description of this
connected path. For $n\ge2$, the vacuum expectation of the commutator
of the Heisenberg-evolved lowering operator on site zero with the raising
operator at the far end equals
$(e^{-itT})_{0,N}=e^{-iht}(i\sin(Jt/n))^N$. The last formula follows by
factoring the exponential of the auxiliary sum of X's. It is nonzero at
generic times for $J>0$. If $H$ were a sum of mutually commuting terms
each of diameter less than $N$, only those touching site zero could
affect that evolution and none would touch the far end.

For $J>0$ lift $O$ to $U=\Gamma(O)$ by identifying a bit string with
the wedge of its occupied sites in increasing order. Between equal-size
sets of occupied sites $S,T'$ the amplitude is $\det O[S,T']$. It is
zero across sectors and one on the vacuum. The additive action of the
one-body Hamiltonian on a wedge charges $h$ per occupied site. A hop
onto an occupied site vanishes and an adjacent hop into a vacancy never
reorders the remaining sites. This gives exactly the matrix elements
of $H$, since $(XX+YY)/2$ exchanges a single excitation. Consequently

$$
H=U\left(\sum_r d_r P_r\right)U^\dagger,\quad
Z_\beta=\prod_r (1+e^{-\beta d_r}),\quad
\sigma=\frac{e^{-\beta H}}{Z_\beta}=U\tau U^\dagger,
\quad \tau=\bigotimes_r \mathrm{diag}(1-p_r,p_r),
\quad p_r=\frac1{1+e^{\beta d_r}}.
$$

**At $J=0$ fix $U=I$**, including for finite-time dynamics. Equal energies
leave the basis ambiguous, and the following reset channel can depend
on that choice. Zero-energy modes are unbiased at every finite temperature.

## Bath, adjoint and gap

In the mode frame, let $R_j$ discard qubit $j$ and insert $\tau_j$ in
its position. Its four Kraus operators are
$\sqrt{\tau_j(a,a)}|a\rangle\langle b|_j$ tensored with identities.
The sum of their adjoint products is identity. Thus each $R_j-I$ is
a Lindblad generator. Use $\mathcal L=\sum_j(R_j-I)$ on states at
unit rate per wire. Conjugate input by $U^\dagger$ and output by $U$
to get the physical dynamics. These jumps exchange particles with the
bath. A fermionic parity string on a qubit reset can change spectator
coherences and would implement another channel.

Use the observable convention of Ding, Li and Lin,
[Definition 4, Eq. (2.8)](https://arxiv.org/pdf/2404.05998).
The construction and rate here follow directly from the product model.
For $\langle A,B\rangle_\tau=\mathrm{Tr}(\sqrt{\tau}A^\dagger\sqrt{\tau}B)$,
$R_j^*$ maps $X_j\otimes B$ to $\mathrm{Tr}(\tau_jX_j)I_j\otimes B$.
This is orthogonal projection onto the identity factor because the
inner product factorizes and that factor has norm one. Hence the
Heisenberg generator is KMS symmetric. In row-major vectorization of
states the weighted identity is $L W=W L^\dagger$ with
$W=\sqrt{\tau}\otimes\overline{\sqrt{\tau}}$.

Each $R_j$ fixes $\tau$. Each local observable space splits into the
identity and a three-dimensional kernel. The resulting tensor basis
has generator eigenvalues $-m$ with multiplicities $\binom nm3^m$.
The gap is one, or $1/n$ after rescaling to unit total rate. Only the
identity survives in the observable kernel. The stationary state is
unique and faithful, and the positive probability of resetting all
wires at every positive time gives primitivity.

## How fast does the channel mix?

Write $u=e^{-t}$. Commuting idempotents give the exact channel
$T_u=e^{t\mathcal L}=\prod_j(u I+(1-u)R_j)$. With probability
$(1-u)^n$ all wires are reset. Even for any entangled reference $F$,
the physical output $\rho_t$ therefore satisfies

$$
\|\rho_t-\sigma\otimes\rho_F\|_1\le 2[1-(1-u)^n]\le 2nu .
$$

For a lower bound, pick one majority bit per mode, breaking ties at zero,
and start in the complementary mode string. The probability of observing
the majority string is $(1-u)^n C$ instead of $C$, where
$C=\prod_j\max(p_j,1-p_j)$. Thus the full norm is at least
$2C[1-(1-u)^n]$. One may restrict to any subset and replace $n,C$
by its size and product. For $h=0$, even $n$, $J>0$, a geometric series
over positive and negative odd multiples of $J/n$ gives
$1-C\le2e^{-\beta J/n}/(1-e^{-2\beta J/n})$. In particular the bound
becomes sharp as $\beta J/n$ grows. For this generator the supremum
over finite temperatures and initial states is exactly the upper bound.
This does not imply a lower bound for preparing from scratch.

**High-temperature comparison, system alone.** Work in the mode frame.
By Schatten Cauchy applied to $\sqrt{\tau}\tau^{-1/2}D$, for Hermitian
$D=T_u\rho-\tau$,

$$
\|D\|_1^2\le \mathrm{Tr}(D\tau^{-1}D)
=\mathbb E_S\,\mathrm{Tr}(\rho_S\tau_S^{-1}\rho_S)-1
\le \prod_j(1+u^2 e^{\beta|d_j|})-1 .
$$

Indeed $R_j$ is self-adjoint for $\mathrm{Tr}(A^\dagger\tau^{-1}B)$
by partial trace. Move $T_u$ to the other side and expand
$T_u^2=T_{u^2}$ by its retained set $S$. Tracing away the reset factors
gives the equality. Bound the reduced purity by one and the inverse
weight by $\prod_{j\in S}(1+e^{\beta|d_j|})$. Average with independent
retention probability $u^2$. For bounded $\beta(|h|+J)$ and fixed error,
$\frac12\log n+O(1)$ suffices. At $\beta=0$ the all-zero mode input
gives the lower bound
$2[1-((\sqrt{1+u}+\sqrt{1-u})/2)^n]\ge 2(1-e^{-nu^2/8})$
by bounding the common probability mass by the product of the
single-bit affinities. This matches the high-temperature scale.
At unit total rate multiply all times by $n$.

## Scope of the result

For a **disconnected** family of disjoint blocks of at most $w$ sites,
run the same code per block with a common $k$ and independent draws.
Even with cross-block entanglement the all-reset argument uses the total
site count. For a full error target $\epsilon$ and $m$ blocks, planning
each at $\epsilon/m$ and taking the largest returned $k$ suffices by
the conservative caps in [compiler.md](compiler.md). For fixed $w\ge3$
this gives bounded-support jumps and noncommuting edges within each
interacting block. A bounded-range bath for the **connected** growing
chain remains open here.

The [tests](test_thermal.py) compare against independent site-matrix
diagonalization, Kraus maps and spectra. A separate agent also rebuilt
the chain using creation operators and checked 11 small instances through
four sites. Numerical agreement only checks examples. The route has no
pinned Lean declaration for these channel identities. This handoff adds
no formal theorem, general low-temperature sampler, hardware result or
hardness transfer.
