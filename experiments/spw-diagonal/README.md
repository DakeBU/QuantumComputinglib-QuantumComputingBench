# Signed diagonal filters with a shared phase register

This experiment extends the [staged circuit](../diagonal-operators/result.json)
on the [diagonal route](../../website/research/state-preparation-wiki.json).
It compiles an explicit table to a Clifford+T trace and calculates the
actual amplitude of each clean output, including the effect of imperfect
phase preparation. It trades work qubits for lookup depth while using one
phase gradient. These are original mathematical derivations and finite
Python checks. No Lean compilation, source-paper adjudication or device
performance is claimed.

## Reproduce

From the repository root, with Python 3.11+ and the standard library, run

~~~sh
python -B -m unittest discover -s experiments/spw-diagonal -v
python -B experiments/spw-diagonal/examples.py
~~~

From this directory, a minimal run is

~~~python
from fractions import Fraction
from diagonal import compile_filter, design
from metrics import certify, uniform_retries

p = compile_filter([1, -2, 0, 2], m=4, bits=3, lanes=2)
trace = p.circuit("line", uniform=True)
report = certify(p)
assert report["block"][0] == (Fraction(5, 32), Fraction(5, 32))
budget = uniform_retries(p, Fraction(1, 100), topology="line")
q = design([1, -2, 0, 2], Fraction(1, 4), scope="block")
assert q.block_error_bound() <= Fraction(1, 4)
~~~

## Freeze the input and output

Use integers or Python Fractions for rational data, populations and the
design tolerance in $(0,1]$. Supply integers $m\ge2$ and $p=$ `bits`
with $p\ge0$ and $p\ge1$ if $m>3$.

The input is an explicit list of $N=2^n$ signed rational entries $d_j$,
$n\ge0$, and rational $\alpha\ge1$. Write $D=\mathrm{diag}(d)$ and
$\beta=\alpha\max_j |d_j|$. For the zero table set $\beta=1$ separately.
Set $s_j=d_j/\beta$, $\theta_j=\arcsin(s_j)$ on the principal branch and
$c_j=\sqrt{1-s_j^2}$. The staged signal qubit is first in tensor notation
and is wire $n$ above the little-endian data. Thus $|b,j\rangle$ occupies
index $bN+j$ with higher work wires zero.

On word $j$, the chronological gates are H, $e^{i\theta_j Z}$, H,
$P=\mathrm{diag}(1,-i)$. The exact matrix and a charged final X give

$$
U_j=PH e^{i\theta_j Z}H=
\begin{pmatrix}c_j&i s_j\\ s_j&-i c_j\end{pmatrix},
\qquad
XU_j=\begin{pmatrix}s_j&-i c_j\\ c_j&i s_j\end{pmatrix}.
$$

The staged [literalDilation_projectedBlock](../diagonal-operators/DiagonalProjectedBlock.lean)
uses output signal one on input zero. A zero-to-zero block would instead
read $c_j$ there. The additional X supplies the conventional clean block.
At zero angle the literal rejected amplitude is one. The independent
paper-to-circuit comparison and the phase and sector issues recorded in
the [original seal](../diagonal-operators/statement-seal.json) remain open.
We use the literal gates throughout.

For a normalized complex input $a$, the ideal success probability is
$\|Da\|^2/\beta^2$. The accepted branch is $Da/\beta$. Its conditional unit vector is $Da/\|Da\|$ only when
$Da\ne0$. In the compiled circuit success requires zero on **every** wire
from $n$ up. The data can be arbitrary. The optional uniform input starts
from zero and costs $n$ additional H gates.

## From a table to the emitted gates

1. [Integer bisection](angles.md) gives a signed $m$-bit angle word $k_j$
   with error below $4/2^m$ radians, including near the extrema. The
   shift applied to the positive Fourier gradient must be $-k_j$ at
   signal zero and $+k_j$ at signal one to implement the two opposite
   phases. Reducing these integers modulo $2^m$ gives their low $m$ bits.
2. [The lookup](diagonal.py) uses $L$ lanes with $1\le L\le N$.
   The original key holds data and signal. A doubling CX tree copies it
   in the computational basis into $L-1$ fresh keys. Superpositions
   generally entangle the copies. Distribute the nonzero words round
   robin. For each assigned label, flip its zero controls, compute
   equality including signal into a flag, XOR the appropriate constant
   into the lane word and uncompute the flag. Restore the controls.
3. Transpose the broadcast network on the $m$-bit lane words by reversing
   the CX order and exchanging each control and target. The resulting
   first word is the XOR of all outputs, since the first column of the
   broadcast matrix over $\mathbb F_2$ consists entirely of ones. At
   most one lane is active for each basis key. Thus this XOR is exactly
   the required signed shift. Other lane words can remain live.
4. The existing [phase-gradient compiler](../phase-gradient/README.md)
   prepares a padded product state, calls the lookup, adds the first
   word to the gradient modulo $2^m$, reverses the whole lookup and
   applies the actual preparation adjoint. The adder leaves the keys
   and lane words intact, so reversing the lookup clears even the live
   copies coherently. The gradient and padding may fail to reset.
   Finish with H, $S^\dagger$ and X on the signal.

The physical register order is data, signal, first word, lookup work
(copy keys, extra words, then ladders), gradient, factor padding and
synthesis/adder scratch. Each tuple has controls before the target.
`logical` retains CCX and CH. The default `all` lowers both. The
`line` mode also routes each CX by adjacent swaps and restores placement.

## Accuracy and successful cost

Let $r=\max(0,m-3)$ and $p$ be the integer `bits` setting. With work
initialized, the phase preparation and reset contribute squared vector
error at most $24r/2^p$ by the [gradient estimate](../phase-gradient/README.md).
For exact gradients this term is zero. A diagonal phase difference has
operator norm at most the largest angle difference. Add the two norm
allowances, then square using $(u+v)^2\le 2(u^2+v^2)$ if needed.
This bounds the full initialized action on every data superposition.

For the clean block a stronger estimate follows from the eigenvector
property of the ideal gradient. The [two-carry calculation](correlation.md)
gives gradient error at most $12r/2^p$ in amplitude and evaluates each
actual diagonal entry $b_j$ exactly in $\mathbb Q(\sqrt2)$. At a requested
normalized tolerance `design` reserves half for the grid and half for
gradient error. With `scope="column"` it bounds the full output vector.
With `scope="block"` it bounds only the projection and can save gates.
The original operator error is $\beta \max_j|b_j-s_j|$.

Given exact populations $w_j=|a_j|^2$, [the evaluator](metrics.py)
returns rational enclosures. Default weights are $1/N$. Define
$q=\sum_j w_j b_j^2$ and $q_0=\sum_j w_j s_j^2$. With both positive
the conditional infidelity is

$$
1-\frac{(\sum_j w_j b_j s_j)^2}{q q_0}.
$$

The input phases cancel because both actions are real diagonal.
When either vector vanishes, infidelity is undefined. For independent
fresh attempts, compute $1/q$ by conjugating the radical before rounding,
only for $q>0$. The report encloses each radical $a+b\sqrt2$ by flooring
$2^t |b|\sqrt2$ with an integer square root, with $t=$ `places`.
These display bounds round independently and can be looser than the
design guarantee at small $t$. The guarantee concerns the actual error.

At $\alpha=1$ each extremal label of a nonzero table gives a quarter turn
in either direction, changing only exact high gradient bits. Its clean
amplitude is exactly $\pm1$. Thus for $K_{\max}$ extremal entries,
uniform expected attempts are at most $N/K_{\max}$. At larger scales an
entire table can round to zero.

If $A$ bounds $1/q$ from above and $0<\delta<1$, the trial cap
$\lceil A\lceil\log_2(1/\delta)\rceil\rceil$ gives failure at most
$e^{-\lceil\log_2(1/\delta)\rceil}\le\delta$. One attempt suffices at
$q=1$. The code charges the full uniform circuit and zero tests on every
attempt. Supply separate costs for nonuniform input preparation, physical
measurements, disposal, reset and readout. No amplitude amplification,
hardware error or free memory access is assumed.

## Work and depth

Each lookup uses $(L-1)(n+1+m)+L\max(1,n)$ work wires beyond the key
and first word. Communication costs $(L-1)(n+1+m)$ CX per direction.
Each nonzero word costs four $(n+1)$-control flips, twice the number of
zero data bits plus two X gates, and one CX per set bit of each of the two
signed constants. Include all these again for the inverse. For $K$ active
labels the all-to-all lookup depth is
$O(\lceil K/L\rceil(n+m)+\log L)$ with direct clean ladders. The single
adder and gradient preparation have their own costs. The compiler stores
the explicit lookup and one preparation circuit. Trace counting uses
unit-time gates with disjoint wires, scheduling each gate as early as its
wires permit. An arbitrary input table still takes exponential space in $n$.

For $d_j=j-29$ on 64 words, $\alpha=1$, $m=5$, $p=8$, uniform input
and all-to-all lowering, the actual clean success is about 0.30080748
and conditional infidelity about 0.00746287. The conservative cap is 24
attempts at failure budget 0.01. All schedules use 47,902 T or T† gates
per attempt. Expected depth is rounded up using the retry bound.

| Lanes | Wires | Gates per attempt | Depth per attempt | Expected depth upper bound |
|---:|---:|---:|---:|---:|
| 1 | 32 | 106,739 | 45,717 | 151,981 |
| 2 | 50 | 106,763 | 23,263 | 77,336 |
| 3 | 68 | 106,787 | 16,785 | 55,800 |
| 4 | 86 | 106,811 | 16,785 | 55,800 |
| 8 | 158 | 106,907 | 16,785 | 55,800 |

At three lanes the extra parallelism stops shortening this trace.
For $d=(1,-2,0,2)$ and tolerance $1/4$, the full-column design uses
$m=5,p=12$ and 52,979 gates. The clean-block design uses $m=5,p=8$
and 31,095 gates. Both counts include uniform preparation.

## Review boundary

An independent AI decoder reconstructed both signal columns and the
charged X from the gate sequence alone. Separate AI workers developed the
angle enclosures and carry calculation. The tests use an independent
double-angle order check, exact eighth-root gate simulation, a direct
sum over padded states, all-key lookup checks, and sign, sector and
small-success regressions. The route supplies a candidate bridge from a
finite signed table to postselected preparation. General Lean verification,
independent primary-source review and integration remain outstanding.
