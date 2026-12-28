# Paired cores for a coherent shift family

For integers $m\ge1$, $k\ge0$, a positive rational $L$ and
$0\le a,j<N=2^m$, put $M=N/2$ and define

$$
f(t)=H_k\!\left(\pi L(t/M-1)\right),\qquad
F(a,j)=(-1)^{\operatorname{popcount}(a\mathbin{\&}j)}
          f\big((j-a)\bmod N\big).
$$

Here $H_k$ is the [one-axis Hermite splice](../spw-structured/README.md#literal-target-and-access).
The sign uses the **output** $j$, including every bit. Every row has
the same Euclidean norm $Z=\|f\|_2\ge1$ because the shift permutes
the samples, the signs have unit modulus, and $f(M)=1$.

For integer $p=\texttt{bits}\ge0$, [joint_axis](joint_grid.py)
returns rational cores and an allowance $\epsilon\le 2^{-p}$.
Multiply `cores[site][2*a_bit+j_bit]` from the most significant bit
to the least. The contraction $\widetilde F(a,j)$ obeys

$$
\max_{a,j}|\widetilde F(a,j)-F(a,j)|\le\epsilon .
$$

Each paired site has four choices and each internal bond dimension
is at most $2(2k+5)$. This is a joint classical coefficient supplier.
The implementation and argument here have no new Lean certification.
Preparing coherent rows also requires a circuit preserving $a$, the
relative phases and the clean workspace.

## A borrow flows opposite the matrix product

Write $a_i,j_i$ for bits of weight $2^i$, numbering from the LSB.
Let $G_i(t_i)$ be the [one-axis core](../spw-structured/grid_certificate.md)
at Python site $m-1-i$. The right bond at that site includes the
incoming borrow $b_i$. The left bond includes $b_{i+1}$. With
$b_0=0$, define

$$
q_i=j_i-a_i-b_i,\qquad b_{i+1}=[q_i<0],\qquad
t_i=q_i+2b_{i+1}.
$$

Each $q_i\in\{-2,-1,0,1\}$ yields one pair of binary outputs.
For each choice of $b_i$, place the block
$(-1)^{a_i j_i}G_i(t_i)$ in block row $b_{i+1}$ and block column
$b_i$. All other blocks vanish. At the LSB keep only column zero.
At the MSB discard the outgoing borrow by summing the two block rows.
Only one of them is allowed in each column. If $m=1$ both rules
apply to the same site, giving slices $v_0,1,1,-v_0$ where $v$ is
the rational one-axis vector.

Although the product reads MSB first, contraction sums over all
internal borrow bits. Exactly one borrow path obeys the constraints,
as follows successively from $b_0=0$. Multiply the digit equations
by $2^i$ and sum to obtain

$$
\sum_i 2^it_i=j-a+Nb_m.
$$

Thus the surviving product uses the modular difference. Its sign is
$\prod_i(-1)^{a_i j_i}$ as required. The same reasoning works even
if a selected numerical block vanishes. It gives the exact identity

$$
\widetilde F(a,j)=(-1)^{\operatorname{popcount}(a\mathbin{\&}j)}
                     v\big((j-a)\bmod N\big).
$$

The one-axis allowance therefore applies simultaneously to all
parameters with no factor of $N$. All rational rows have norm
$\|v\|_2\ge1$, and the distance between corresponding normalized
rows equals $\|v/\|v\|_2-f/Z\|_2$ for **every** $a$. An internal
one-axis bond of size $r$ becomes a bond of size $2r$. The lift
stores at most $4m[2(2k+5)]^2$ rationals and uses only copying,
sign changes and zeros beyond the polynomial bit cost of the
one-axis construction. No parameter table is needed.

## Exact-real representation

The same power, tail and pending states give an exact representation
of $f$. In the [one-axis construction](../spw-structured/grid_certificate.md#what-the-bond-stores)
use $R=\pi L$, step $R/M$, cutoff $\min(M,\lfloor M/R\rfloor)$
and $E(x)=e^{-x}$ throughout. All digit updates and the terminal
binomial expansion are identities with these choices. Hence $f$ has
real bond dimension at most $2k+5$ and $F$ at most $2(2k+5)$ in
the paired order. A common division by $Z$ preserves these bounds.

This representation can use symbolic expressions for $\pi$ and
exponentials. To determine the exact cutoff for rational $L>0$, refine
rational enclosures of $\pi$ until both reciprocal endpoints give
the same floor for $M/(\pi L)$. The enclosures in the radius argument
converge, and irrationality of $\pi$ rules out an integer limit.
This gives termination without a numerical equality oracle. No
precision or runtime bound for that exact decision is used here.
The rational program instead takes a cutoff on its rounded grid
and charges the displacement using global continuity with an explicit
Lipschitz bound.

## Why the order matters

If all parameter bits precede all output bits, contraction through
their shared cut factors the $N\times N$ matrix through the bond.
Its rank lower-bounds that dimension. Two regimes illustrate the cost.

**Fixed length, even with approximation.** Take $k=0$, $L=1/32$.
For negative grid coordinates $x$, $H_0(x)=1+(1-e^{-1})x$.
For $x\ge0$, $H_0(x)=e^{-x}\ge1-x$. Since $\pi L<1/8$, every
sample lies in $[7/8,1]$. The Walsh matrix
$W_{aj}=(-1)^{\operatorname{popcount}(a\mathbin{\&}j)}/\sqrt N$
is orthogonal. For two different rows, pairing column indices by
flipping a bit at which the rows differ cancels the inner product.

Every row of $F/\sqrt N$ is within $1/8$ of the corresponding row of
$W$ in Euclidean norm. By the reverse triangle inequality, normalizing
each row changes it by at most another $1/8$. If $Y$ approximates
$F/Z$ with row errors at most $\eta$, then

$$
N-\operatorname{rank}(Y)
\le \|W-Y\|_F^2 \le N(1/4+\eta)^2 .
$$

For the first inequality sum the squared action of $W-Y$ on an
orthonormal basis of the kernel of $Y$, then extend to a full basis.
Thus even $\eta=1/4$ forces bond dimension at least $3N/4$ in the
separated order.

**Exact full rank.** For $L=M$ and any $k$, the central entry of
row $a$ occurs at $j=a\mathbin{\mathrm{xor}}M$ and equals
$(-1)^{\operatorname{popcount}(a\bmod M)}$. Every other entry has
magnitude $e^{-\pi |t-M|}$ for $t=(j-a)\bmod N$. Their row sum
in absolute value is at most $2/(e^\pi-1)<2/7$. Permuting the
columns to put the central entries on the diagonal gives strict
diagonal dominance. A nonzero kernel vector would violate the row
equation at a coordinate of largest magnitude. The rank is therefore
$N$. The rational supplier also has full rank if
$(N-1)\epsilon<5/7$, since the centers are exact.

These are lower bounds for a specific tensor ordering. They impose
no such gate lower bound on coherent preparation.

## Regression checks

Run `python3 -B -m unittest discover -s experiments/spw-controlled -p test_joint_grid.py -v`
at the repository root. The small tests compare every entry against
an independent integer shift and bit count applied to the one-axis
samples. They check row norms, the Walsh estimate and the signed dominant entries.
A 192-bit test probes long borrow chains and wraparound without a
dense matrix.
