# Can a stored Gram calculation certify positive mass?

A finite tensor train can have many more amplitudes than stored entries.
A positive number in its first Gram cell alone gives no guarantee that
normalization is safe. [residual.py](residual.py) checks all local defects
of supplied environments and returns an enclosing interval for the exact
squared norm of the represented train. It uses signed integers and directed
rounding. Neither the contraction nor the check enumerates physical words.

This supplies the local certificates requested in the
[residual backlog](../../benchmarks/quantumcomputingbench/tracks/non-lean/packages/3703ef46-1a1d-47ab-a991-dc9d94a0f386/BACKLOG.md)
for the real dyadic case. See the [E1 and G1 contracts](../../benchmarks/quantumcomputingbench/tracks/non-lean/packages/3703ef46-1a1d-47ab-a991-dc9d94a0f386/QUESTIONS.md).
E1 assumes valid operator bounds. G1 analyzes a fixed schedule of rounded
products. The audit accepts environments from either a rounded calculation
or an external supplier. The optional `approximate` routine uses a different
schedule, rounding once after each complete entry. The experiment adds
no benchmark questions, formal declarations or source admissions.

Run from the repository root with Python 3.11+.

```sh
python -B -m unittest discover -s experiments/spw-gram-residual -v
python -B experiments/spw-gram-residual/examples.py
```

## Input and exact target

Choose `input_bits` and `bits` independently as nonnegative integers.
Put $Q=2^{\text{input\_bits}}$ and $B=2^{\text{bits}}$. Inputs are lists
or tuples with integer numerators at scale $Q$. The distinct certificate
grid has step $1/B$. For dimensions $d_0=1,d_1,\ldots,d_n=1$, each
`cores[j]` is a pair of row-major $d_j\times d_{j+1}$ matrices $C_j^t$.
Each `environments[j]` is a square matrix $Z_j$ of order $d_j$, with
$Z_n=[Q]$. Set $A_j^t=C_j^t/Q$ and $\widehat E_j=Z_j/Q$.
No positivity, symmetry or gauge assumption is imposed on intermediate
environments. Internal dimensions can be zero.

Emit the first bit with the first core. For a word $s$, let
$x_s=A_0^{s_0}\cdots A_{n-1}^{s_{n-1}}$ denote the scalar entry. Define

$$
T_j(Y)=\sum_{t=0}^1 A_j^t Y (A_j^t)^T,\qquad
E_n=[1],\qquad E_j=T_j(E_{j+1}).
$$

The [core and word conventions](../../QuantumBlockEncoding/TensorTrainCanonical.lean)
are those of `slice`, `Chain`, `Word` and `contract`. The identity
$E_0=[\sum_s x_s^2]$ follows by expanding one bit at a time, as in
[`gram_eq_sum` and `gram_scalar`](../../QuantumBlockEncoding/TensorTrainNormEnvironment.lean).
The [stored update](../../QuantumBlockEncoding/StoredTensorTrainNorm.lean)
uses two matrix products per slice and caches the tail. See `update_value`
and `gram_value`. The declarations were read as source at
`91c64c150f4cbaeb4c6be69096b221b088b5f8ef` and compared with the
graph source `86b9e677566498da04faebcf4e5ed57f177c6bb1`. Changes in
proof bodies leave the cited identities intact. Those results concern
exact real matrices. The finite-word bounds below require separate
reasoning and have no new Lean replay.

## Construct the operator certificates

The two integer products per slice compute

$$
Y_j=\sum_t C_j^t Z_{j+1}(C_j^t)^T,\qquad
R_j=Q^2 Z_j-Y_j,\qquad
S_j=\sum_{i,k}(R_j)_{ik}^2,\qquad
H_j=\sum_{t,i,k}(C_j^t)_{ik}^2.
$$

The signed integer defect is at scale $Q^3$, including for nonsymmetric
inputs. For the optional approximation, start at the exact terminal and
round $Y_j/Q^2$ to the nearest integer, ties to even, to produce $Z_j$.
Floor division with a nonnegative remainder handles negative ties too.
The audit recomputes $Y_j$ from the **supplied** $Z_{j+1}$.

Form the nonnegative integers

$$
e_j=\left\lceil\frac{\lceil\sqrt{B^2 S_j}\rceil}{Q^3}\right\rceil,
\qquad l_j=\left\lceil\frac{BH_j}{Q^2}\right\rceil .
$$

For positive integer $D$, the least integer $a$ with $aD\ge y$ is also
the least with $aD\ge\lceil y\rceil$. Thus even the nested ceiling gives
the least grid majorant of the Frobenius defect. The inner ceiling uses
the integer square root and a perfect-square check. Every outer quotient
rounds up on nonzero remainder. By the Frobenius bound on the induced
Euclidean norm,

$$
\|\widehat E_j-T_j(\widehat E_{j+1})\|_2\le\sqrt{S_j}/Q^3\le e_j/B,
\qquad
\sum_t\|A_j^t\|_2^2\le H_j/Q^2\le l_j/B .
$$

These are `eps[j]` and `transfer[j]`. They can be loose for high rank.
Initialize $b_n=0$ and compute

$$
b_j=e_j+\left\lceil l_j b_{j+1}/B\right\rceil .
$$

Subtract the exact update from the supplied value. The difference is
$R_j/Q^3+T_j(\widehat E_{j+1}-E_{j+1})$. Submultiplicativity and induction
bound its operator norm by `bounds[j]` $=b_j/B$. In particular,

$$
\frac{B(Z_0)_{00}-Q b_0}{BQ}
\le \|x\|_2^2 \le
\frac{B(Z_0)_{00}+Q b_0}{BQ}.
$$

Both endpoints are returned as exact fractions without clipping. A positive
`mass_lower` proves that $x$ can be normalized. If a subsequent raw vector
has independently certified distance $\delta$ from $x$, require
$\delta^2<\text{mass\_lower}$ before using the corresponding E1 branch.
A nonpositive lower endpoint is inconclusive. The empty train has mass
one. Any zero bond forces mass zero and precludes a positive certificate.
A scalar example illustrates the danger of dropping propagation factors.
Take the pairs $(7,0),(0,0)$ at scale one and stored scalar environments
$49,1,1$. The local defects have norms zero and one. Their sum would leave
a false lower bound of 48. Multiplication by the preceding transfer 49
correctly lowers the margin to zero.

### When increased certificate precision helps

Keep the stored matrices fixed. Let $t_n=0$ and
$t_j=\sqrt{S_j}/Q^3+(H_j/Q^2)t_{j+1}$ be the same Frobenius recurrence
without upward rounding. Write $a_j(B)=b_j/B$ and $L_j(B)=l_j/B$.
The grids are nested. Induction using nonnegative factors shows
$a_j(2B)\le a_j(B)$, with $t_j\le a_j(B)$. To quantify the slack define

$$
K_n=0,\qquad K_j=2+a_{j+1}(1)+L_j(1)K_{j+1}.
$$

Indeed the residual and the propagated product each incur at most $1/B$
additional error. Rounding the transfer contributes at most
$t_{j+1}/B$, and the previous slack is multiplied by $L_j(B)$. These
facts give $0\le a_j(B)-t_j\le K_j/B$ by induction. Thus if the stored
center exceeds $t_0$ by a positive gap $g$, taking $B>K_0/g$ suffices.
If the center is at most $t_0$, finer certificate grids alone cannot
prove positivity with these bounds. The gap may be unknown in practice.
One can simply refine until the lower endpoint is positive or a resource
limit is reached. Changing the stored environments changes this analysis.

## Word width, operations and storage

The auditor checks every encoded datum, scale, product, partial sum,
difference, rounded quotient, root and final endpoint numerator and
denominator. For signed integer $z$, the required two's-complement width
is one plus the bit length of $z$ for nonnegative values and of $-1-z$
otherwise. With no cap, `peak_bits` is the maximum for this particular
trace. With `word_bits=w`, a value outside the signed range raises
`OverflowError` before it can feed the next operation. Python uses
unbounded integers to perform these checks. A fixed-width port must
detect overflow before truncating. It must also supply correct integer
root and ceiling-division primitives. Their internal scratch, loop indices,
shape metadata, instrumentation and final Fraction reduction are outside
the data-word count. The optional supplier runs separately with unbounded
integers.

For a stage of shape $l\times m$, put $C=2(lm^2+l^2m)$.
The two passes use $C$ multiplications and $C$ additions, including
accumulation from zero. Scaling and squaring the residual use $2l^2$
of each, counting subtraction as addition. Accumulating the core square
sum adds $2lm$ of each. The remaining scales and recurrence add four
products, one addition, one upward integer root and three upward divisions.
Once per audit add five products and two additions for setup and the final
endpoints. The counters treat each root and ceiling division as a single
operation. Costs in bit operations depend on the actual width and the
implementation of these primitives.

Supplied matrices occupy $2\sum_j d_jd_{j+1}+\sum_j d_j^2$ scalar slots.
Beyond inputs and the $O(n)$ certificate, temporary matrix storage is
$O(\max_j (d_j^2+d_j d_{j+1}))$ scalar slots for nonempty trains.
The optional supplier needs the same contractions, one nearest division
per output entry and storage for its returned environments. This accounts
for classical residual checks only. Approximation of the core inputs,
physical circuit costs and state-preparation accuracy remain separate.

## Examples

With one core $(3/4,0)$ and stored first cell $1/2$, the true mass is
$9/16$. The same stored data yield a lower bound of $-1/2$ at zero
fractional certificate bits and $7/16$ at four. The latter trace requires
14 signed bits.

The second example repeats the scalar pair $(3/4,5/8)$, so the exact
mass is $(61/64)^n$ by the binomial theorem. The script checks the
interval using rational arithmetic before formatting decimals.

| Length | Input bits | Certificate bits | Peak signed bits | Lower bound | Exact mass, displayed | Upper bound |
| --- | --- | --- | --- | --- | --- | --- |
| 256 | 24 | 16 | 128 | −3.31044e−4 | 4.59583e−6 | 3.40343e−4 |
| 256 | 24 | 32 | 160 | 4.33554e−6 | 4.59583e−6 | 4.96279e−6 |
| 1024 | 24 | 32 | 160 | 0 | 4.46126e−22 | 1.19209e−6 |
| 1024 | 80 | 96 | 512 | 4.41974e−22 | 4.46126e−22 | 4.49727e−22 |

The independent test implementation expands all words and bond paths
for small instances, checks minimal outward rounding by squared inequalities
and exercises zero bonds, signed ties, cancellation and range failures.
The 1024-core identity provides a separate analytical check without
constructing its amplitude table.
