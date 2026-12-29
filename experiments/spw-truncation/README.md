# Truncate a real tensor train and measure the discarded state

A row can be small at one cut and important after multiplication by its
prefix. This experiment chooses pivots by suffix norm and measures the
resulting error on the **full word vector**. It computes the loss at each
cut exactly, then checks the effect of rounding the retained cores. It works
on the supplied cores without constructing their exponential word table.

Run with Python 3.11+ from the repository root.

~~~sh
python -B -m unittest discover -s experiments/spw-truncation -v
python -B experiments/spw-truncation/examples.py
~~~

For a two-site example run the following from this directory.

~~~python
from fractions import Fraction as F
from compress import truncate

cores = (([[2, 0]], [[0, 1]]), ([[1], [0]], [[0], [1]]))
p = truncate((1, 2, 1), cores, cap=1)
assert (p.mass, p.kept, p.losses) == (5, 4, (0, 1))
assert p.infidelity == F(1, 5)
out = p.rounded(p.bits_for(F(1, 1000)))
assert out.infidelity == F(1, 5)
~~~

## Exact source and scope

Use a real binary train with $d_0=d_n=1$, finite nonnegative dimensions
and a pair of $d_j$ by $d_{j+1}$ matrices $A_j^0,A_j^1$ at each site.
Input entries must be integers or fractions. Start at site zero, emitting
one bit per core. The scalar entry of $A_0^{s_0}\cdots A_{n-1}^{s_{n-1}}$
is $x_s$. The empty product gives the scalar one.

The orientation follows [slice, contract and absorb](../../QuantumBlockEncoding/TensorTrainCanonical.lean).
That file requires **unit** orthogonal rows for RightCanonical.
[ConstructiveThinLQ](../../QuantumBlockEncoding/ConstructiveThinLQ.lean)
and [ConstructiveTensorTrain](../../QuantumBlockEncoding/ConstructiveTensorTrain.lean)
retain the backward minimum of the left dimension and twice the next
active dimension, including at deficient rank. The existing
[scaled QR implementation](../hermite-polynomial/mps/scaled_canonicalize.py)
also retains the reduced shape. The following procedure can delete rows and
change the target. Its guarantees are derived here. This is a separate
classical experiment for [the truncation backlog](../../benchmarks/quantumcomputingbench/tracks/non-lean/packages/3703ef46-1a1d-47ab-a991-dc9d94a0f386/BACKLOG.md).
It does not extend a Lean theorem, certify core generation or emit a quantum
circuit.

## Right-to-left sweep

At the terminal cut let $D_n=U_n=[1]$ and $h_n=(1)$. Think of $U_j$
as a matrix of orthogonal suffix word rows with positive squared lengths
$h_j$. Only their small factors and squared lengths need storage. Form

$$
B_j=[A_j^0D_{j+1}\quad A_j^1D_{j+1}],\qquad
W_j=I_2\otimes\operatorname{diag}(h_{j+1}).
$$

Start the residual at $B_j$. Select the largest squared row norm
$rW_jr^T$, with ties going to the smallest original row index. At an
internal bond stop when the maximum is **at most** the absolute squared
threshold `tolerance2`, or when `cap` rows have been taken. An omitted
cap allows every positive pivot. Store the winning residual row $q$
without rescaling, store $h=qW_jq^T$, and subtract
$(rW_jq^T/h)q$ from every residual row $r$. Collect those multipliers
in a column of $D_j$. Zeros are never divided out. At the scalar root
retain its sole row if nonzero, regardless of both controls.

The selected rows form $Q_j$ with $Q_jW_jQ_j^T=\operatorname{diag}(h_j)$.
Indeed each new residual is perpendicular to every earlier pivot. With
$C_j=B_j-D_jQ_j$ we have $C_jW_j Q_j^T=0$. Writing
$V_j=I_2\otimes U_{j+1}$, define $U_j=Q_j V_j$ implicitly. Induction gives
$V_jV_j^T=W_j$ and the stated suffix row lengths. A zero-dimensional
span gives the zero projection. With zero threshold and no cap the number
of selected rows is exactly the row rank of the absorbed block. It need
not be a minimal bond dimension of the state.

## Charge the actual prefix

Let $P_j$ contain the original word prefixes of length $j$ as rows.
Compute $G_j=P_j^TP_j$ from $G_0=[1]$ by
$G_{j+1}=\sum_t(A_j^t)^TG_j A_j^t$. The entry of $G_n$ is
$m=\|x\|^2$. At each cut flatten $Y_j=P_jD_jU_j$ in the same word order.
Then $Y_n=x$ and $Y_0=y$ is the retained vector. Splitting off bit $j$
gives the difference $Y_{j+1}-Y_j=P_j C_j V_j$. It lies in
$L_{j+1}=\mathbb R^{2^{j+1}}\otimes\mathrm{row}(U_{j+1})$ and is
perpendicular to $L_j$ by the residual equation. Since
$L_j\subseteq L_{j+1}$, all these differences and the retained vector
are mutually orthogonal. Consequently

$$
\ell_j=\operatorname{tr}(G_j C_j W_j C_j^T),\qquad
\Delta=\sum_j\ell_j=\|x-y\|^2=m-\|y\|^2 .
$$

The implementation stores the $\ell_j$ in site order and checks the
identity. It needs neither a smallness hypothesis nor a singular-value
estimate. If the threshold stops a stage then
$\ell_j\le\operatorname{tr}(G_j)d_j\,\text{tolerance2}$ by the Frobenius
bound on the weighted residual. A cap alone gives no such guarantee.

For example $I_2=\operatorname{diag}(1,4)\operatorname{diag}(1,1/4)$.
The last row has squared length $1/16$, but dropping it with threshold
$1/16$ loses one full unit of physical mass. The factorization changes
which rows a greedy rule keeps. No optimality over gauges is claimed.

## Normalize and round with sign intact

At the root the sole surviving pivot coefficient is $+1$, so its squared
length is $s=\|y\|^2$. A zero retained mass precludes normalization.
This includes every zero internal bond and can occur with nonzero input.
For positive $s$, $\langle x,y\rangle=s$. Conditional on normalizing both
vectors the squared overlap is $s/m$ and the infidelity is $\Delta/m$.

The rational rows stored by the sweep are orthogonal in their suffix
metric. The corresponding real right-canonical cores have entries

$$
R_j[i,(t,k)]=Q_j[i,(t,k)]\sqrt{h_{j+1,k}/h_{j,i}} .
$$

Their row Gram is the identity. Cancellation of adjacent square roots
makes their product $y/\sqrt{s}$ with its original sign. To round each
entry to a multiple of $2^{-b}$, square its scaled magnitude, compute
the floor of the square root by integer arithmetic and compare with
the squared midpoint. Use the even neighbor on ties and restore the sign.

Write $r_j$ for the retained dimensions. Each rounded row matrix has
operator error at most
$\delta_j=2^{-b-1}\lceil\sqrt{2r_jr_{j+1}}\rceil$ by counting entries in
its Frobenius norm. The exact maps preserve norm even with passive bits.
If the accumulated absolute error is $e$, the next error is at most
$(1+\delta_j)e+\delta_j$ by adding and subtracting the rounded map
on the exact input. Thus for the rounded vector $z$,

$$
\|z-y/\sqrt s\|\le\prod_j(1+\delta_j)-1 .
$$

`bits_for` finds the smallest nonnegative integer meeting **this bound**
for a supplied radius $0<\rho<1$, by doubling then binary search.
The bound decreases to zero, so this terminates and excludes zero output.
At these precisions the literal normalized distance to the original is at
most $\sqrt{2-2\sqrt{s/m}}+2\rho$ by the triangle and reverse triangle
inequalities. The radius covers rounding alone.

For a chosen precision, compute what actually happened. A mixed update
$M_{j+1}=\sum_t(A_j^t)^T M_j Z_j^t$ from $M_0=[1]$ contracts matching
prefixes of the original and rounded trains. Here $Z_j^t$ are the rounded
slices. This gives $c=\langle x,z\rangle$ and the self-pair gives
$u=\|z\|^2$. For $u>0$, `infidelity` evaluates $1-c^2/(mu)$.
`within_distance2` compares $2-2c/\sqrt{mu}$ with a squared budget using
the sign before squaring. Both reject zero output. `defects2` gives the
squared Frobenius row Gram defect at each site. These local diagnostics
alone cannot establish target fidelity. Core rounding can move $z$ outside
the retained subspace, so adding two squared errors would be unsound.

## Resource and precision checks

For maximum supplied dimension $D\ge1$, each prefix update, absorption,
pivot sweep and weighted trace takes $O(D^3)$ rational operations per
site. There are at most $D$ pivots, each costing $O(D^2)$. Prefix Grams
and saved factors occupy $O(nD^2+1)$ rational slots. A rounded replay
adds $O(nD^2)$ integer roots and $O(nD^3)$ rational operations. Precision
selection takes $O(1+\log(1+b))$ evaluations of a product of $n$ factors.
These counts exclude integer bit costs and any gate implementation.

**Why the width check matters.** In `signed_chain`, each one contributes
$w=1/16$ and each adjacent pair of ones flips the sign. With cap one,
the retained suffix rows after $k$ steps are $v_k,c_k v_k$, starting at
$c_0=1$. The next two rows are $(v_k,\pm w c_k v_k)$. Their norms tie.
Choosing the first gives $c_{k+1}=(256-c_k^2)/(256+c_k^2)$. For odd
coprime $c_k=p/q$ the next numerator and denominator are odd and coprime,
since a common odd prime must divide both $p$ and $q$. Hence
$256q^2\le q_{k+1}\le257q^2$, and the denominator has $\Theta(2^k)$
bits. Even rescaling a rational rank-one product cannot remove this
obstruction for this output. Its first two local entries have ratio
$w c_{n-1}$, forcing their combined bit length to accommodate that
reduced denominator. The original rank-two input has fixed local entries.

The default `factor_bits=4096` raises `OverflowError` when an input entry,
prefix Gram entry, absorbed block, selected squared length, coefficient,
residual or local loss exceeds that many bits in the absolute numerator
or denominator. The guard checks stored quantities after evaluation.
Temporary arithmetic, total memory and the separate rounded replay are
outside its scope. `None` disables the guard. The signed example reaches
the guard at 12 sites with cap one. At 16 sites cap two retains every
amplitude and the mass denominator needs only 129 bits.

A second fixture tensors copies of $|00\rangle+|11\rangle/16$.
Each pair resets the bond. At 128 sites, cap one loses a fraction
$1-(256/257)^{64}\approx0.22082$ of the mass. Cap two loses none.
For a rounding radius of $10^{-3}$ both sufficient bit counts are 17.
The measured infidelity from exact contractions after rounding at cap
two is about $1.45\cdot10^{-11}$. The tests check all 64 individual
losses against their prefix weights, and use full word enumeration on
small inputs as a separate control.
