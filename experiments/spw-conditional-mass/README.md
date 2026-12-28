# A conditional-mass circuit with one previous bit of memory

A path may have many possible futures or no continuation at all. The weight
of the next edge alone is therefore insufficient to choose the next rotation.
For a binary chain, two backward sums per position contain all the future
information the rotation needs. The previous **data wire** then acts as
the only quantum control.

This experiment addresses the mass supplier and angle budget in
[spw-conditional-mass](../../website/research/state-preparation-wiki.json).
It compares two emitted gate lists on the same target. It adds an executable
construction and a mathematical derivation. Formal admission, an adapter to
the local primitive semantics and physical gate synthesis remain open.

## Contract

Use $n$ data wires initially zero, little-endian public index
$x=\sum_{i=0}^{n-1}2^i x_i$, and real amplitudes in the complex computational
basis. For $n>0$ supply an integer pair $w_0(0,t)$ and for $1\le i<n$
integer tables $w_i(s,t)$, each stored in order $00,01,10,11$. Let
$x_{-1}=0$ and define

$$
W(x)=\prod_{i=0}^{n-1} w_i(x_{i-1},x_i),\qquad
T=\sum_x |W(x)|,\qquad
\psi_x=\operatorname{sgn}(W(x))\sqrt{|W(x)|/T}.
$$

Require $T>0$. The empty product at $n=0$ gives the scalar one. Magnitudes
are **mass factors**, with signs supplying phases. Rational tables can be
scaled by one positive common denominator per position without changing
$\psi$. The code takes the resulting integer rows. Rows need not be
stochastic. Forbidden edges, terminal constraints and cancellations of
two negative signs are all allowed. The target is the complete first column
with its phase. Other columns have no prescribed values.

## Supplying the masses

Set $S_n(0)=S_n(1)=1$. Process rows in reverse order, computing

$$
S_i(s)=\sum_{t=0}^1 |w_i(s,t)| S_{i+1}(t).
$$

Here only $s=0$ is needed at the root. Partitioning continuations by the
next bit proves by induction that $S_i(s)$ sums all absolute **suffix**
weights given the preceding bit. In particular $S_0(0)=T$. If the low $i$
bits have signed prefix product $A$ and last bit $s$, their mass is
$|A|S_i(s)$. The two child masses sum to this value, including when $A=0$.
This is the [low_mass](chain.py) query.

For a numerical cumulative weight $F(e)=\sum_{x<e}|W(x)|$, the fixed bits
instead start at the high end. Compute forward sums $H_0(t)=|w_0(0,t)|$
and $H_i(t)=\sum_s H_{i-1}(s)|w_i(s,t)|$. Each counts prefixes ending at
$t$ inclusive. For $0\le e<2^n$, scan the bits of $e$ from high to low.
Each one bit at $j$ contributes the mass of paths first smaller there.
Take $H_j(0)$, multiply by $|w_{j+1}(0,e_{j+1})|$ if there is a higher
neighbor, and by the product of all fixed factors above that neighbor.
The disjoint contributions exhaust $x<e$. The code accumulates the latter
product as it scans, and returns $T$ at $e=2^n$. This proves the [cdf](chain.py)
query without expanding the path table.

For example the pair $(1,1)$ and table $(0,1,0,3)$ yield masses $(0,0,1,3)$.
The first contiguous half has mass zero, but the low-bit-zero paths have
mass one. This reproduces the [worked CDF example](../../docs/lessons/lattice-cdf.md)
up to its constant offset of five. The first low bit has probabilities
$1/4,3/4$ even though the initial factors are equal.

## From suffix sums to a coherent circuit

At position $i$ and last bit $s$, form the signed children

$$
a=w_i(s,0)S_{i+1}(0),\qquad b=w_i(s,1)S_{i+1}(1),\qquad P=|a|+|b|.
$$

Use angle zero if $P=0$. Otherwise start from
$\theta=\arccos((|a|-|b|)/P)$. When $a<0$, replace $\theta$ by
$2\pi-\theta$. Finally negate it when $b<0$. The resulting half-angle
cosine and sine are respectively the signed square roots of $|a|/P$
and $|b|/P$. Thus standard $R_y(\theta)$ on the next zero wire sends
the parent amplitude $\operatorname{sgn}(A)\sqrt{|A|P/T}$ to the two
required child amplitudes. If $P=0$ this holds because the parent and
both children vanish. An unreachable prefix with $A=0$ but $P>0$ uses
the same angle as any other prefix ending in $s$, again acting on zero.
Induction over the wires gives $\psi$. This choice of ideal angles on
unreachable prefixes matters when applying an angle perturbation bound.

The first bit uses one rotation. For $i>0$, let $\theta_0,\theta_1$ be
the angles for the two preceding bits. Apply in time order

1. $R_y((\theta_0+\theta_1)/2)$ on $i$,
2. CX from $i-1$ to $i$,
3. $R_y((\theta_0-\theta_1)/2)$ on $i$,
4. the same CX.

The zero control adds the two angles. The one control subtracts the second
since $XR_y(u)X=R_y(-u)$. Linearity preserves every superposition of
prefixes. The data wires already store the needed control. Classical
preprocessing computes constants once, and there is no quantum memory
lookup, prefix copy, arithmetic scratch, postselection or amplification.
The inverse reverses the gate list and negates stored rotations.

## Matched reference and finite precision

The comparison [compiler](chain.py) uses chronological high-to-low wires
and numerical interval differences from $F$. Only at the final split are
the two increments signed using the full path products. This extension
recovers the same signed target. For nonnegative factors its ideal column
is the one in
[LatticeCDF.ideal_firstColumn](../../QuantumBlockEncoding/LatticeCDF.lean).
All $2^i$ contexts at depth $i$ are retained. The
[recursive multiplexor](../../QuantumBlockEncoding/UniformlyControlledRy.lean)
replaces the first control by half-sums and half-differences with the
same two CX gates as above, then recursively processes remaining controls.
This uses $2^i$ rotations and $2(2^i-1)$ CX gates even on empty subtrees.

For requested positive accuracy bits $h$, choose

$$
B=h+\left\lceil\frac{\lceil\log_2(\max(1,n))\rceil}{2}\right\rceil+5,
\qquad u=2^{-B}.
$$

All sums and angle arguments are exact rationals. The
[dyadic arccos routine](../spw-envelope/PRECISION.md) on $[0,1]$
has error at most $4u$. Compute $\pi$ as twice its value at zero, with
error at most $8u$. A negative cosine argument uses
$\arccos(c)=\pi-\arccos(-c)$. The sign reflections add at most another
$16u$, so each logical angle has error at most $\delta=28u$. The
half-sums and differences are exact on the stored rationals. They require
at most $B+1$ fractional bits for the chain and $B+n-1$ for the reference
when $n>0$.

For parent amplitudes $v,w$ and split angle difference $d$, summing the
squared child errors gives $(v-w)^2+2vw(1-\cos(d/2))$. The increment is
at most $(v^2+w^2)d^2/8$. Each column is normalized, so summing over
all parents adds at most $\delta^2/4$ per depth. This is the mechanism
of [firstColumn_error_sq_le](../../QuantumBlockEncoding/LatticeRotationTree.lean).
The same argument works in high-to-low order and with negative amplitudes.
Either circuit acting exactly at its emitted dyadic radian angles has

$$
\|\widetilde\psi-\psi\|_2^2\le196nu^2 < 2^{-2h}.
$$

The proof controls first-column error. It supplies no whole-operator
bound. If each emitted rotation also incurs synthesis error at most
$\eta$ in operator norm and CX is exact, add at most $N_{Ry}\eta$ to
the vector error by telescoping. For example, with $n>0$, requesting
$h+1$ and choosing $\eta\le 2^{-h-1}/N_{Ry}$ suffices for total error
$2^{-h}$. No Clifford+T synthesizer or device model is assumed.

## Costs and checks

For $n>0$, before simplification, the exact counts are

| Construction | $R_y$ | CX | Extra qubits |
| --- | ---: | ---: | ---: |
| Low-bit chain | $2n-1$ | $2(n-1)$ | 0 |
| High-bit CDF reference | $2^n-1$ | $2(2^n-1-n)$ | 0 |

At $n=0$ both lists are empty. Serial depth is at most the sum of the
counts. The chain needs only nearest-neighbor CX in wire order. Reference
counts assume direct connectivity. These counts compare the emitted
lists with the same input data. They give no lower bound on other CDF
implementations.

If each magnitude is below $2^L$ with $L\ge1$, the sum of at most
$2^n$ products is bounded by $2^{n(L+1)}$. Both message tables together
take $O(n)$ integer operations and $O(n^2(L+1))$ bits of storage. Each
prefix or CDF query takes at most $O(n)$ further integer operations.
The chain computes $2n-1$ logical angles, each using an integer square
root on $O(n(L+1)+B)$ bits and $O(B)$ rational series steps with
$O(B^2+B\log B)$-bit intermediates, apart from a single shared
approximation to $\pi$. Total preprocessing is polynomial in $n,L,h$.
The emitted list takes $O(n(B+\log(n+1)))$ bits. The explicitly expanded
reference uses $O(n2^n)$ integer operations for masses, $2^n-1$ logical
angles, and $O(n2^n)$ rational half-sum operations. Its list takes
$O(2^n(B+n))$ bits. Neither count includes reading out a full statevector.

Run from the repository root.

~~~sh
python -B -m unittest discover -s experiments/spw-conditional-mass -v
cd experiments/spw-conditional-mass
python -B - <<'PY'
from test_chain import compare

rows = [(2, -5)] + [(1, 3, -1, 2) if i % 2 else (0, -5, 2, -1) for i in range(1, 8)]
for plan, error in compare(rows, 15):
    print(len(plan.gates), error, float(plan.error_squared_bound)**0.5)
PY
~~~

The eight-wire example gives 29 versus 749 gates and binary64 vector
errors about $3.31\cdot10^{-7}$ and $3.24\cdot10^{-7}$, respectively.
The common analytical bound is $9.45\cdot10^{-6}$ rounded up. Tests also
exercise the empty chain, signed phases, inaccessible suffixes, root
rejection, large integer weights and inverse replay. All 729 two-wire tables
with entries in $\{-1,0,1\}$ are checked, including rejection of 121 zero
roots. The 128-wire example checks messages and gate counts only.
No Lean execution or formal transfer of the signed construction is claimed.
