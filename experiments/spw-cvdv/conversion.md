# A hybrid conversion with address erasure

[The isometry](README.md) specifies the output. The following explicit
model charges a triangular pulse source, squeezing, displacements,
position-dependent qubit flips and a bank of non-Gaussian mode phases.
The last operation is collective. Its generator is given below. A
synthesis of this generator from a particular optical gate set is open.

## Digital input

Use the [exact-real Hermite circuit](../../QuantumBlockEncoding/ConstructiveHermitePreparation.lean)
`ConstructiveHermitePreparation.prepare_spec` with $(k,m-1,L)$. Its
zero-input column gives the normalized samples on the low $m$ wires
in little-endian order, with $\lceil\log_2(2k+6)\rceil$ clean bond
qubits. Its primitive count and serial depth are each at most
$48m(2k+6)^3$, with no oracle calls. This statement does not budget
classical synthesis of exact rotations. Alternatively supply a literal
one-pass RY/CX list to `bound(..., gates=...)`. It uses the
[existing full-column checker](../spw-structured/trace_certificate.md)
including residual work. The separate numerical compiler in `emitted`
has its own actual count and can have different gates. An empty list
requests a specific identity circuit. Only `None` selects the mathematical
column. Denote the DV column bound by $\eta_d$.

## From index to position

1. Prepare one normalized non-Gaussian mode
   $b(s)=\sqrt6(1-4|s|)_+$ and squeeze to $b(x/h)/\sqrt h$.
   The absolute log scale is $|\log h|$. Displace by $-R$, then by
   $2^i h$ conditioned on bit $i$ for $i=0,\ldots,m-1$.
   On path $j$ the mode is now centered at $x_j$, supported within
   $h/4$. Use $(T_y\psi)(x)=\psi(x-y)$
   on every translated branch, with no extra phase.
2. At each boundary $y=x_0+(j-1/2)h$, $1\le j<N$, use the bits
   of $j\mathbin{\mathrm{xor}}(j-1)$ as a mask. For each set bit
   apply $\exp(i\pi\alpha(x)(I-X)/2)$ to that address qubit with
   $\alpha=\operatorname{clip}_{[0,1]}(1/2+4(x-y)/h)$.
   The ramps are Lipschitz and piecewise linear in phase. Each is
   exactly $X$ above its transition, with no extra relative phase.
   On chip $j$ the XOR of all active masks telescopes to $j$, clearing
   every bit coherently. [address.py](address.py) enumerates the gates
   and evaluates the qubit state on a given path in grid units.
   Each boundary costs $1+\nu_2(j)$ ramps, where $\nu_2$ counts
   trailing zeros. Summing the counts of multiples of $2^r$ gives
   $2N-2-m$ ramps.
3. The oscillator now holds the sum of shifted chips with coefficients
   $v_j$. On one unit cell, write $b_L=b(t)$, $b_R=b(1-t)$,
   $p_L=\phi(t)$ and $p_R=1-\phi(t)$. Within each pair the two
   functions are orthogonal with squared norm $1/2$. The sum and
   difference are thus even and odd unit vectors. Form
   $d_\pm=b_L\pm b_R-(p_L\pm p_R)$. These are orthogonal by
   reflection and nonzero, as seen in the gap between chip supports.
   Let $P$ be the sum of the two normalized rank-one projections
   onto $d_\pm$. The Householder identity $I-2P$ sends each chip
   half to its desired interpolating shape. Apply $e^{i\theta P}$
   from $\theta=0$ to $\pi$ **simultaneously** in all $N+1$ cells,
   scaled and translated by the cell isometries. Use identity elsewhere.
   [modes.py](modes.py) computes the local projectors with quadrature
   exact for the piecewise polynomial products before floating rounding.

The budget above uses one oscillator, $m+1$ translations of which $m$
are controlled, and $2(N+1)$ mode phases at resolution $h$ in a single
synchronized bank, in addition to the chip, squeeze and ramps.
A literal serial ramp schedule takes $2N-2-m$ steps. No table of
the target amplitudes enters the hybrid gates. The resource model
requires spatial resolution, parallel mode control and timing. The
one-bank description charges every mode separately.

## Ideal energy during conversion

At intermediate squeeze scale $\sigma$ between one and $h$, direct
integration gives $\langle x^2\rangle=\sigma^2/160$ and
$\langle p^2\rangle=48/\sigma^2$. Translation with the address retained preserves that
moment. A straight translation path stays within $|x|\le R+h$ after
squeezing. During ideal erasure the qubit rotation on each occupied
chip is constant in position, even at intermediate rotation times.
During the bank the state is exactly
$(1+e^{i\theta})/2$ times the input chip sum plus
$(1-e^{i\theta})/2$ times its final interpolant. It stays continuous
and in the form domain. The derivative cross product is real because
the cell matrix of derivative overlaps of the two shape pairs is
real symmetric by reflection. Thus the kinetic second moment is a
convex combination with weights $\cos^2(\theta/2),\sin^2(\theta/2)$.
These estimates apply to the ideal trajectory after chip supply.

Reflecting a single cell first can leave a jump of
$(\sqrt6-1)/\sqrt h$ on a basis input. Even a small input perturbation
can break regularity. Add a small multiple of
$g=(1-4|t-1/2|)_+$ on just one cell. It has zero boundary values and
is orthogonal to $d_-$. But $\langle g,d_+\rangle=-1/4$ so reflection
adds nonzero values at both endpoints without changing adjacent cells.
Consequently the mathematical unitary on $L^2$ need not preserve
finite energy on general inputs. A physical implementation would need
separate control of derivative errors or a regularized generator.

## Allowances in Faults

Assume unitary primitives on a common space with any clean work included.
Errors below are vector distances or operator norms, with phase retained.
Telescope against ideal stage inputs using norm preservation.

| Field | Assumption | Contribution |
| --- | --- | --- |
| `chip` | State error of the supplied chip | Given value |
| `log_scale` | Absolute error in logarithmic dilation | $\sqrt{3/4}$ times the value |
| `per_shift` | Absolute displacement error per unconditional or controlled translation, in $x$ units | $(m+1)\sqrt{48}/h$ times the value |
| `threshold_offset` | Each ramp center moves by at most $d$ in $x$ units | $2\sqrt{\min(1,64(d/h-1/8)_+^3)}$ |
| `per_ramp` | Further operator error per shifted ramp | $(2N-2-m)$ times the value |
| `per_interval` | Operator error of each complete two-mode operation with the same block decomposition, identity outside | Maximum over cells |

The log-scale and translation derivatives have norms
$\|b/2+s b'\|=\sqrt{3/4}$ and $\|b'\|/h=\sqrt{48}/h$.
For miscentering up to $h/8$ all ideal chips remain on the correct
plateaus. Beyond that, until $d=3h/8$, at most a fraction
$u=(d/h-1/8)_+$ of one grid step is affected at **each** tip.
Each tip has mass $\int_0^u 96s^2\,ds=32u^3$. On the affected set
use worst-case distance two for the whole erasure, without independence.
For larger offsets charge two. Further ramp errors telescope individually.
The final interval operator bound uses a direct sum. Crosstalk requires
a norm bound for the entire bank instead.

Sum the table to get `conversion`. With $\eta=\eta_d+\texttt{conversion}$,
the total unprojected distance is at most `normalized` plus $\eta$.
[The cutoff argument](README.md#energy-and-a-final-number-cutoff)
uses the same $\eta$ even when no energy guarantee on the imperfect
state is available. Imperfect experimental inputs or loss outside this
unitary error model would require a new analysis.
