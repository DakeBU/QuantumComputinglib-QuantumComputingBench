# Compile and bound a Walsh interference loader

This experimental Python supplier starts from real rational Walsh coefficients
or dyadic samples. It emits a chronological gate list, bounds conditional
infidelity and success, and charges both fresh attempts and coherent amplification.
It complements the exact branch identities in [WalshInterference.lean](WalshInterference.lean).
The [existing seal](statement-seal.json) covers a matrix calculation. The
wire map, compiler, estimates and examples here are separate mathematical
derivations and executable checks. Lean replay and integration remain open.

Run with Python 3.11+ from the repository root.

```sh
python -B -m unittest discover -s experiments/walsh-loader -v
python -B experiments/walsh-loader/examples.py
```

A minimal use from this directory is

```python
from fractions import Fraction as F
from guarantee import design
from walsh import Series

g = Series(3, {0: 2, 1: -1, 4: F(1, 10)})
plan = design(g, F(1, 100))
gates = plan.circuit()
policies = plan.costs(failure=F(1, 100))
```

## From samples to a controlled phase

Take the terminating expansion of $x/N$, where $N=2^n$ and $0\le x<N$.
On little-endian data wires $0,\ldots,n-1$, bit $r$ of Walsh index $j$
selects data wire $n-1-r$. Thus
$w_j(x/N)=(-1)^{\mathrm{popcount}(x\mathbin{\&}\mathrm{rev}_n(j))}$.
For example, $w_1$ changes sign halfway across the grid. This follows
[A1–A4 of the primary paper, v3](https://arxiv.org/pdf/2307.08384v3)
and the most-significant-bit tensor order in
[the implementation comment, II.2, Eq. (6)](https://arxiv.org/html/2502.05193v1).
The explicit zero-based formula avoids an ambiguous bit offset.

For $M=2^m\le N$, `Series.samples(n, values)` computes
$a_j=M^{-1}\sum_{q=0}^{M-1}v_q w_j(q/M)$ for $j<M$.
The butterfly replaces pairs by sums and differences, giving the character
transform one bit at a time. Reversing its output addresses gives the
convention above. Distinct characters have mean product zero by flipping
a differing bit. Each character has mean square one. Inverting therefore yields
$g(x/N)=v_{\lfloor xM/N\rfloor}$. Sampling the left endpoints $q/M$ differs
from retaining the first $M$ coefficients of a fine-grid transform, which
averages each cell. For samples $0,1,2,3$ at $N=4$ and $M=2$ the former
reconstructs $0,0,2,2$ and the latter $1/2,1/2,5/2,5/2$.

The flag is wire $n$. For a nonconstant term take its most significant
active Walsh bit as pivot and accumulate the other selected data bits into
that wire by CX. Write $y$ for the resulting parity and $b$ for the flag.
With $P(t)=\mathrm{diag}(1,e^{it})$ and $\lambda=\tau a_j$, apply
$P(\lambda)$ on the pivot, CX from flag to pivot, $P(-\lambda)$ on the
pivot and the same CX again. The exponent divided by $i$ is

$$
\lambda[y-(y\mathbin{\mathrm{xor}} b)]=-b\lambda w_j(x/N).
$$

All terms with the same pivot share a parity walk. Toggle the symmetric
difference of successive masks and undo the last mask before switching
pivots. All controls in a group remain unchanged. This proves both
data restoration and the desired phase for either flag, including
superpositions. For $j=0$ apply $P(-\tau a_0)$ to the flag itself.
Omitting it destroys the entire success branch for a nonzero constant
with $0<|\tau a_0|<2\pi$, as discussed in the comment, Fig. 2 and II.3.

The full forward operation $U$ starts with Hadamards on data and flag,
then the controlled phase, then H and $S^\dagger$ on the flag. Starting
from zero, the two sectors at $x$ have amplitudes

$$
\frac{1+e^{-iz}}{2\sqrt N},
\qquad \frac{-i(1-e^{-iz})}{2\sqrt N}
=\frac{e^{-iz/2}\sin(z/2)}{\sqrt N},
\qquad z=\tau g(x/N).
$$

This specializes `interference_branches` and `uniform_accepted_mass`
to the uniform input. Success means flag one. Its ideal probability is the
mean of $\sin^2(z/2)$. It vanishes exactly when each $z$ is a multiple
of $2\pi$. At finite time the complex phase affects the accepted direction.

## Conditional accuracy at finite time

Write $\|\cdot\|_r$ for the RMS norm on these $N$ points. Identify a
profile with its amplitude vector divided by $\sqrt N$, an isometry
into Euclidean norm. For retained $g\ne0$ define

$$
E=\|g\|_r^2=\sum_j a_j^2,\qquad A=\sum_j|a_j|,\qquad
d\ge\frac{\|f-g\|_r}{\sqrt E}.
$$

The energy identity is Parseval. Given `reference` on the same grid,
`certify` computes its squared discrepancy from $g$ by subtracting
coefficients, with absent terms set to zero. Add `extra_rms` to the
square root for any independently bounded discrepancy between the
reference and $f$, then divide by $\sqrt E$. Without a reference,
$g$ itself supplies the baseline. For exact left samples of a function
with Lipschitz constant $D$, one may use `extra_rms=D/M`. With a full
reference, `top(s)` minimizes squared discrepancy among profiles on at
most $s$ modes by dropping the smallest squared magnitudes, breaking
ties in favor of smaller indices.

For $\tau>0$, multiply the accepted vector by $2/\tau$ and denote its
profile by $h$. Integrating the second derivative gives
$|e^{-iz}-1+iz|\le z^2/2$, hence
$\|h-g\|_r\le(\tau/2)\|g^2\|_r\le(\tau A/2)\sqrt E$.

Round each angle once to the nearest multiple of $2^{-b}$ radians
with ties to even, using the opposite sign exactly for its paired gate.
The two gates jointly implement the rounded controlled character. Its
operator discrepancy is bounded by a **single** absolute angle error
since $|e^{it}-e^{is}|\le|t-s|$. Allow the actual implementation of each
of the $G$ rounded forward primitives to differ from its ideal unitary
by at most $e$ in operator norm on the same registers. Telescoping unitary
products and projecting onto flag one give

$$
\eta=\sum_j |\tau a_j-\lambda_j^{\rm rounded}|+Ge,\quad
v\ge\frac{2\eta}{\tau\sqrt E},\quad u=\tau A/2+v,\quad
\|\widetilde h-g\|_r\le u\sqrt E .
$$

Take $d<1$ and $u<1$ to ensure both directions exist. The reverse triangle
inequality gives the lower bound below. For the upper bound, use
$|\sin(z/2)|\le |z|/2$ before adding the implementation error.

$$
p_- = \frac{\tau^2 E}{4}(1-u)^2 \le p \le
p_+=\min\left(1,\frac{\tau^2 E}{4}(1+v)^2\right),
\qquad 1-F\le\min(1,(d+u)^2).
$$

Here $F$ is squared overlap with the normalized target upon acceptance.
For any nonzero $y$, the operator distance between the rank-one
orthogonal projectors onto $g$ and $y$ equals
$\mathrm{dist}(g,\mathrm{span}(y))/\|g\|_r$ by diagonalizing their
difference on the two-vector span. This is at most
$\|g-y\|_r/\|g\|_r$. Apply the projector triangle inequality through
$g$ to get $\sqrt{1-F}\le d+u$. For literal normalized vectors the
corresponding bound is $2(d+u)$ by normalization and the reverse triangle
inequality. No phase quotient enters the gate construction.

`design` computes a positive margin $q$ by subtracting the upper bound
$d$ from a lower dyadic approximation to $\sqrt\epsilon$. It sets
$\tau=q/A$, reserving $q/2$ for implementation. A sufficient operator
budget is $q\tau\sqrt E/4$. Deduct the gate allowance, then choose $b$
so $s2^{-b-1}$ fits the remainder for $s$ nonzero terms. Integer square
roots with outward rounding and a final exact rational comparison check
the result. Inconclusive budgets raise an exception. `angle_bits=None`
in `certify` models ideal coefficient angles. A nonzero `gate_error`
must come from an independent implementation guarantee.

**Scale check.** Theorem 3 after (B85) of the primary paper states an
existence bound. The estimate following (B101) is asymptotic. To see why
one should calibrate the interference time, take $g=3w_1$ and
$\tau=\epsilon_0=1/2\le\pi/3$. The opposite phases above give
$1-F=\sin^2(3/4)>1/4$, using $\sin t\ge t-t^3/6$ here. This tests the
literal unscaled time only. It is compatible with a retuned existence
claim and quadratic scaling. Scaling the coefficients by 32 and dividing
$\tau$ by 32 leaves the angles unchanged.

## Work and retries

For $s'$ nonconstant terms with Hamming weights $h_j$, the walk uses
at most $2\sum_j(h_j-1)$ data toggles by the triangle inequality via
the zero mask. There are two more CX and two phase gates per nonconstant
term, plus at most one constant phase, $n+2$ Hadamards and one
$S^\dagger$. Forward size is $O(1+n+s'k)$ for maximum weight $k$,
and depth is $O(1+s'k)$ with parallel initial Hadamards and all-to-all
connectivity. With every mode below $M$ present, the lower $i$ bits of
group $i$ visit a cyclic reflected Gray code. For $i\ge1$ this costs
$2^i$ toggles including restoration. Group zero needs none. Total CX
is $2(M-1)+\max(0,M-2)$. Skipping modes cannot increase this count.

The dense transform needs $M$ samples, $M\log_2 M$ additions or
subtractions and $M$ scalings. Sparse input can bypass it if the
coefficients are supplied. Charge their acquisition separately. The
implementation stores the coefficients, sorts indices and Gray keys
($O(s\log s)$ comparisons plus up to $O(n)$ shifts and XORs on integers of up to $n$ bits per Gray key), and
materializes the forward gate list. Exact rational operations also depend
on numerator and denominator lengths. These are arithmetic and logical
counts. They exclude hardware routing, reset, measurement and synthesis
into a finite gate set.

`costs` counts each listed logical gate once, including CCX. In addition
to direct restart, it uses the largest positive odd $L=2r+1$ with
$L^2p_+\le1$. Start with $U$, then repeat the following $r$ times in order.

1. Apply Z to the flag, negating good amplitudes.
2. Apply the actual $U^\dagger$.
3. Reflect by $2|0\rangle\langle0|-I$ on data and flag.
4. Apply the same actual $U$.

For $n\ge1$ the zero reflection flips data and flag, computes the AND
of the data with $n-1$ extra clean wires, applies CZ to that AND and
the flag, uncomputes and undoes the flips. Two ZX products supply
the overall minus sign, giving $4n+7$ gates. For $n=0$ just apply Z.
This workspace choice differs from Appendix C of the primary paper.
Reflections must be exact, all auxiliary wires clean, and each forward
call coherent and identical with the actual adjoint available.

In the normalized good/bad plane, the initial vector has coordinates
$(\sin\theta,\cos\theta)$ with $\theta=\arcsin\sqrt p$.
Reflection about that vector after negating the first coordinate advances
the angle by $2\theta$. The good direction stays fixed. Since
$\theta\le(\pi/2)\sqrt p$, $L\theta\le\pi/2$. The chord bound on sine
and $\pi^2<10$ now give

$$
p_{\rm amp}=\sin^2(L\theta)\ge\max(p_-,(2/5)L^2p_-).
$$

At $p=1$ the schedule has $L=1$. For either policy and per-attempt lower
bound $P$, expected fresh independent trials are at most $1/P$.
For failure target $\delta$, take $k=\lceil\log_2(1/\delta)\rceil$
and cap trials at $\lceil k/P\rceil$, since failure is at most
$e^{-k}\le2^{-k}$, or just one trial at $P=1$. Gate counts include
every inverse and reflection. The depth bound adds the scheduled depths
of successive components. `amplify` expands the list only for small tests.

For a fixed nonzero profile and $q=\Theta(\sqrt\epsilon)$, success
scales as $\Theta(\epsilon E/A^2)$. For a fixed nonzero Lipschitz
function with exact left samples, $E$ tends to a positive limit. Also
$A$ stays bounded. Indeed block $2^i\le j<2^{i+1}$ is the difference
of two nested cell averages of the same sampled vector. Its RMS is at most $D2^{-i}$ by variation
within the coarser cell. Cauchy–Schwarz bounds its coefficient sum by
$D2^{-i/2}$, a summable sequence. With sufficiently large
$M=\Theta(\epsilon^{-1/2})\le N$ and adequate precision, forward depth
is $O(M)$, expected restart depth is $O(M/\epsilon)$, and the present
amplified depth bound is $O((M+n)/\sqrt\epsilon)$ including reflections.
These estimates depend on the function, grid and implementation budget.

## Reproducible examples

For the three-term example above, the direct circuit uses 15 logical
gates. The second profile is $f(x)=(4x(1-x))^{16}$ at 256 points.
Compare left sampling at 128 points and retaining the largest 32
fine-grid coefficients against the same full reference. The latter
requires the fine-grid transform. All examples set $e=0$ after angle
rounding. Decimals below are rounded for display. Counts are ceilings
of expected gate upper bounds from [examples.py](examples.py).

| Profile | Target infidelity | Fractional bits | Infidelity bound | Amplification rounds | Restart gates | Amplified gates |
| --- | --- | --- | --- | --- | --- | --- |
| Three terms | 0.01 | 10 | 0.00369909 | 13 | 13,048 | 1,984 |
| Three terms | 0.0001 | 17 | 0.000045977 | 137 | 1,166,667 | 17,652 |
| Left 128 | 0.01 | 17 | 0.00598561 | 37 | 4,270,285 | 146,691 |
| Top 32 | 0.01 | 15 | 0.00612944 | 33 | 1,078,468 | 44,167 |

The tests compare both complex sectors against direct sums, check cleanup
and inverses, exercise exact resource formulas and verify probability and
error bounds on finite examples. These checks give no device measurements
or independent certification of physical gate errors.
