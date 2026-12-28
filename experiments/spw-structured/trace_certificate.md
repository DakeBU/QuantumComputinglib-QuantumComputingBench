# Checking the actual Hermite preparation column

Given a literal sequence of real RY and CX gates and a [layout](README.md),
[certify](trace_certificate.py) returns an upper bound on

$$
\left\|U|0\rangle-|0_{\rm work}\rangle\otimes
             F/\|F\|_2\right\|_2 .
$$

The vector includes the full bond register. Residual work and a
global minus sign both contribute. This is a mathematical and Python check
of a specific trace. It makes no Lean or hardware claim. A large result
is inconclusive. A small result does not require trusting the QR factors,
cutoff choices, or floating-point residual estimates used by the emitter.

## Reproduce

From this directory, run the following Python. The two parts of the
emitter output are the literal gates and the lengths of the individual
axis stages, excluding the final three-gate joins.

~~~python
from fractions import Fraction as F
from structured import Axis, Layout, round_angles
from trace_certificate import certify, emit

layout = Layout([Axis(4, 2, 1), Axis(1, 1, F(1, 3)), Axis(3, 0, F(2, 5))], [0, 1])
gates, lengths = emit(layout)
for bits in (None, 20, 32):
    trace = gates if bits is None else round_angles(gates, bits)[0]
    result = certify(layout, trace, bits=64, stage_lengths=lengths)
    print(bits, len(trace), float(result.total), result.total <= F(1, 10**8))
~~~

One run emitted 521 RY and 776 CX gates. The axis lengths were 810, 1 and
480, with two joins. These are rounded-up summaries of bounds for that run.

| Angle representation | Column error at most | Meets $10^{-8}$ |
| --- | ---: | --- |
| Original binary64 values interpreted exactly | $1.0\times10^{-15}$ | Yes |
| Multiples of $2^{-20}$ radians | $5.2\times10^{-6}$ | Unresolved |
| Multiples of $2^{-32}$ radians | $8.5\times10^{-10}$ | Yes |

Round only for display. Use the rational return value to test a threshold.
Regenerate the bound after any change in the emitted bytes or platform.
The 20-bit result does not prove failure. For a separately supplied
unitary implementation with operator error at most $\eta_g$ per gate,
add $\sum_g\eta_g$ by telescoping. This check supplies no such physical
synthesis estimates.

## Trace contract

Angles are exact rational radians, integers or the precise finite binary64
values provided, with absolute value at most eight. A gate uses one data
bit at most, together with arbitrary allowed work wires. Axis order is
increasing, and within an axis new data bits appear from high to low.
An untouched bit consumes an identity site. Re-entering a past bit is
rejected. A site can act repeatedly on its own bit. Work-only gates attach
to the preceding site within a stage or to its first site before any data
appears. Supplied stage lengths must partition the whole prefix and every
data index is checked against its stage. If lengths are omitted the same
rule applies across the entire prefix. Both groupings preserve the trace.
Keeping work-only gates on their intended side of a stage boundary can
dramatically sharpen an estimate that compares each stage to a clean output.

The suffix must have the specified join targets, controls and RY, CX, RY
structure. For angles $a,b$ the additional error relative to a CZ is at
most $(|a-\pi/2|+|b+\pi/2|)/2$. This uses the operator norm derivative
$1/2$ of RY. The dyadic approximation of $\pi/2$ has a charged error of
at most $1/S$, with $S=2^p$ and $p$ the replay precision.

## Fresh-bit transfer and rational replay

Treat the numerical compiler as an untrusted producer. For one stage let
$d=2^q$ with $q$ the number of work wires up to the highest one touched
in that stage. Use $d=1$ if none are touched. The other work wires are
spectators. Initialize a $2d$ by $d$ matrix with the columns for fresh
data zero and arbitrary incoming work, and apply each gate to its rows.
Let $B_t(b)$ index incoming work by row and outgoing work by column
for output data bit $b$. These two slices come from transposing the two
row blocks. Their ordered product from incoming work zero yields all
amplitudes, including every final work sector, because a data bit is
never touched again. CX is an exact row permutation.

For RY, sum the sine and cosine series at the half angle through degree
$j-1$, stopping when $|x|^j/j!\le1/(2S)$. Both remainders satisfy this
bound by Taylor's theorem. Nearest rounding to the lattice $1/S$ leaves
each coefficient within $1/S$. Thus the entire block-diagonal rotation
error is at most $2/S$ in operator norm. Round the matrix entries after
the multiplication to the same lattice. The Frobenius norm of this
rounding error is at most $\sqrt{2}d/(2S)\le d/S$.

If the current error from an exact isometry is $e$, the next error is
at most $e+2(1+e)/S+d/S$. Consequently $1+e$ grows by at most a factor
$1+(d+2)/S$. Products of the site maps satisfy the same product bound
by telescoping, extending by identity on previously emitted bits. Write
$B=\sum_{\rm RY}(d+2)/S$ over all non-join rotations using their own stage
dimensions. The sum of per-stage error bounds is at most the product of
all factors minus one, hence at most $B/(1-B)$ for $B<1$ by the geometric
series. Larger budgets are rejected.

## Full residual without a statevector

Use the [rational grid supplier](grid_certificate.md) independently of
the emitter to obtain cores $A_t$ and a uniform error allowance. Let $v$
be the corresponding unnormalized axis vector and $z$ the rounded
transfer output including all final work sectors. Contract three pairs
$(A,A),(A,B),(B,B)$, each by the update

$$
E\ \longleftarrow\ \sum_{b=0}^1 L_t(b)^\top E R_t(b).
$$

Initialize $E$ as the outer product of the left boundary selectors,
using work zero for transfers. By induction this sums the two partial
products over every shared data prefix. The scalar final source entry
gives $h=\|v\|^2>0$. The mixed entry at work zero gives $u$ and the
**trace** of the transfer pair gives $w=\|z\|^2$. The squared distance
to the clean normalized rational target is $1+w-2u/\sqrt h$. Lower
round $u/\sqrt h$ to a multiple of $1/S^2$ by integer square root on its
squared magnitude, taking the negative of the ceiling when $u<0$.
Upper round the square root of the resulting residual to a multiple
of $1/S$. These one-sided operations remain valid near cancellation.

For each axis add this residual and the replay allowance to bound the
exact trace stage on clean incoming work. To justify summing with shared
work, replace stages in order by ideal clean preparations on fresh data.
The earlier ideal stages leave the work zero and the later actual gates
preserve distances, even on dirty inputs. This hybrid never assumes a
trace stage behaves well on arbitrary incoming dirty work. The exact
joins preserve distances as well. Finally add the [joint normalized
source bound](README.md#uniform-errors-including-the-normalizer), using
the rational grid allowances, and the join errors. This gives the stated
column bound.

## Cost of the checker

For $M$ data bits, maximum grid or transfer dimension $R$, and $G$ gates,
the checker uses $O(MR^3+GR^2)$ rational or integer arithmetic steps
besides grid generation, Taylor sums and directed roots. It retains the
gate list and at most one axis of grid cores plus local matrices.
Here $d$ is bounded by twice the largest symbolic bond bound. Rotations
use $O(p+1)$ terms since $|x|\le4$. Exact rational input angles are charged
by encoded length. The transfer matrices have a common dyadic denominator
$S$ per site. The grid has polynomial bit length as established in its
derivation. In a contraction a common denominator can be obtained by
multiplying the denominators of all entries of each participating core
once per occurrence. Its bit length grows at most additively over the
sites. The number of product summands contributes only $O(M\log(2R))$
bits beyond the factor sizes. This gives polynomial bit cost in the stated
input sizes, precision, widths, orders and trace length for checking one
trace. It gives no guarantee that a given emitter will produce a trace
meeting a requested tolerance.
