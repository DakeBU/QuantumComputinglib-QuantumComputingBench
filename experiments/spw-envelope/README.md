# Exact success of coherent envelope reweighting

This experiment addresses `spw-envelope/success-identity` in the
[State Preparation Wiki](../../website/research/state-preparation-wiki.json)
and [`family:envelope-reweight`](../../website/research/atlas.json) at
`287dfb7ad50da38142e210d125cadb88cbd2f65f`. It gives a mathematical derivation
and finite, exact regression checks. The Lean obligation remains open.

For a circuit construction on a restricted family, see
[Product boundary layers](BOUNDARY.md). It supplies the reference from
per-axis decay ratios, counts both forward and inverse gates, and checks
the amplified output against direct grid evaluation.

## Contract

Take nonzero column vectors $f,g\in\mathbb C^M$, $M\ge 1$. Write
$F=\|f\|_2$ and $G=\|g\|_2$. Assume $\mathrm{supp}(f)\subseteq\mathrm{supp}(g)$
and a certified real $C>0$ with $|f_j|\le C|g_j|$ at every label.
A clean preparation produces $g/G$, including its phases. Use one flag
followed by the label register, with basis index $bM+j$ for $|b,j\rangle$.
The flag starts at zero. Keep the label fixed and accept flag zero. Any
scratch used to supply the ratio must be returned to zero.

## Construct the accepted branch

For $g_j\ne 0$ set $r_j=f_j/(Cg_j)$ and otherwise set $r_j=0$.
Pointwise domination gives $|r_j|\le 1$. Let $s_j=\sqrt{1-|r_j|^2}$
and apply the following matrix on the ordered pair $|0,j\rangle,|1,j\rangle$.

$$
V_j=\begin{pmatrix}r_j&-s_j\\s_j&\overline{r_j}\end{pmatrix}.
$$

Both columns have norm one and their inner product is
$-\overline{r_j}s_j+s_j\overline{r_j}=0$. The mutually orthogonal
label subspaces span the whole space, so the joint operation is unitary.
The output is

$$
\frac{1}{G}\sum_j g_j\big(r_j|0,j\rangle+s_j|1,j\rangle\big).
$$

On the support of $g$ we have $g_j r_j=f_j/C$. At every other label
both sides vanish by the support condition. Consequently the accepted
vector, its probability, and its normalized state are

$$
w=\frac{f}{CG},\qquad
p=\|w\|_2^2=\frac{F^2}{C^2G^2}=\kappa_{\mathrm{env}}^{-2},\qquad
\frac{w}{\sqrt p}=\frac{f}{F}.
$$

Here $\kappa_{\mathrm{env}}=CG/F$. Since $F>0$ and $F^2\le C^2G^2$,
$0<p\le1$. Equality $p=1$ requires and suffices for saturation
$|f_j|=C|g_j|$ on every occupied reference label.

For $M=2^n$ this supplies the mathematical inputs to the staged
[Chapter 9 consumer](../qasc-ch9/ExactConsumer.lean) `exactConsumer` with
one signal qubit, $b=g/G$, $\alpha=C$ and $A=\mathrm{diag}(C r_j)$.
Its clean block is $A/C$. The explicit unitary and the support calculation
above are the extra steps needed for this specialization. No Lean replay
or formal link to that consumer is claimed here.

## A sharp limitation of fixed-label filters

For any single label-preserving unitary on a clean flag and work registers
followed by a fixed success projection on those registers, the accepted
mass at label $j$ cannot exceed $|g_j|^2/G^2$. An exact conditional target
requires that mass to be $p|f_j|^2/F^2$. Hence

$$
p\le \min_{j:f_j\ne 0}\frac{|g_j|^2 F^2}{|f_j|^2 G^2}.
$$

If a target label is missing from the reference, the bound is zero. With
support inclusion the displayed construction attains the bound at
$C_* = \max_{g_j\ne0}|f_j/g_j|$. For a uniform reference and a target
concentrated on one label this gives $p_{\max}=1/M$, even though that target
can be prepared directly by a basis permutation. The bound applies only to
this fixed-label filtering step. Operations mixing labels, including general
amplification procedures, lie outside the comparison.

## A phase error invisible to probability checks

Take $g=(1,1-i,i,0)$, $f=(1,i,0,0)$, $C=1$. The ratios are
$(1,(-1+i)/2,0,0)$. They give $w=(1,i,0,0)/2$ and $p=1/2$.
Negating the second ratio leaves every computational-basis probability
unchanged but produces $(1,-i,0,0)/\sqrt2$, orthogonal to the desired
state. The tests compare complex amplitudes as well as weights.

## Replay and scope

From the repository root, run

```sh
python3 -B -m unittest discover -s experiments/spw-envelope -v
```

The checker uses rational real and imaginary parts, retaining the common
normalization $G$ symbolically. It checks the accepted amplitudes times $G$
and the rejected weights using $s_j^2$, so irrational square roots need no
rounding. It never divides by a zero reference entry.

Fresh independent restarts cost $1/p$ attempts in expectation, each with
one reference preparation, one coherent filter including workspace cleanup,
and a flag measurement. Constructing a cheap reference, implementing the
complex ratio at finite precision, and charging any inverses and reflections
for amplification remain separate obligations. The routine scans explicit
tables and gives no gate bound. The [source registry](../../website/research/sources.json)
credits Ozols, Roetteler and Roland (`quantum-rejection-2013`) for prior work
on coherent reweighting. No query lower bound is transferred here.
