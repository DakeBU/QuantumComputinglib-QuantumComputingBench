# A product boundary layer with a coherent parity perturbation

This is a worked specialization of [the envelope calculation](README.md)
for the [State Preparation Wiki](../../website/research/state-preparation-wiki.json)
steps `spw-envelope/construct-envelope` and `spw-envelope/compose-cost`.
It includes an exact-angle construction and a floating-point gate emitter.
For rational inputs, [the dyadic compiler](PRECISION.md) gives a finite
angle budget from a joint state tolerance. The formal and physical
implementation obligations remain open.

## Class and input

Coordinate $i$ has $m_i\ge 1$ bits and $0\le x_i<2^{m_i}$. Let
$n=\sum_i m_i$ and write all label bits $y_\ell$ in increasing order of
significance, starting with the low bit of the first coordinate. Use the
label as the low $n$ wires and keep the success flag at wire $n$.
For $0<q_i\le 1$ the unnormalized envelope is

$$
g(x)=\prod_i q_i^{x_i}=\prod_{\ell=0}^{n-1}t_\ell^{y_\ell},
\qquad t_\ell=q_i^{2^j}
$$

where $\ell$ is the wire at position $j$ in coordinate $i$.
Choose $k\ge 1$ distinct
wires $K$, $0\le\lambda\le1$, and real $\phi$. Define

$$
h(x)=\bigoplus_{\ell\in K} y_\ell,\qquad
f(x)=g(x)\begin{cases}1 & h(x)=0,\\
\lambda e^{i\phi} & h(x)=1.\end{cases}
$$

The input is the list of widths, ratios, wire indices, attenuation and
phase. A model instance is an anisotropic exponential layer on a grid with
$q_i=e^{-a_i\Delta_i}$, $a_i\ge0$, $\Delta_i>0$. The parity mask can
attenuate and phase-shift alternate stripes or joint bit patterns. This
class fixes the ratio on two parity sectors. No supplier for arbitrary
perturbations is assumed. We have $f(0)=g(0)=1$, full reference support
and a global tight domination certificate $C=1$.

## From parameters to gates

Use column vectors and $P(\phi)=\operatorname{diag}(1,e^{i\phi})$.
On the ordered flag basis $(0,1)$ take
$R_y(2a)=\left(\begin{smallmatrix}\cos a&-\sin a\\\sin a&\cos a\end{smallmatrix}\right)$.

1. Apply $R_y(2\arctan t_\ell)$ on each initially zero label bit.
   Each bit is $(|0\rangle+t_\ell|1\rangle)/\sqrt{1+t_\ell^2}$,
   so the product is $g/G$ with $G^2=\prod_\ell(1+t_\ell^2)$.
2. XOR the other $k-1$ selected wires into a selected pivot. Set
   $a=\arccos\lambda$. On the flag apply, in time order, $R_y(a)$,
   a pivot-controlled X, $R_y(-a)$, and the same controlled X.
   On even parity the two rotations cancel. On odd parity the action
   is $X R_y(-a) X R_y(a)=R_y(2a)$.
3. Apply $P(\phi)$ to the pivot and undo the XORs in reverse order.
   Even labels see identity. Odd labels see $e^{i\phi}R_y(2a)$,
   including the phase on the **rejected** component. This differs
   from the general completion in the companion note while giving the
   same clean entry. Use the adjoint of the emitted circuit for inversion.

Call this full attempt $W$. Its flag-zero output is exactly $f/G$.
For the product distribution $|g|^2/G^2$, independence gives

$$
D=\mathbb E[(-1)^{h(x)}]=\prod_{\ell\in K}\frac{1-t_\ell^2}{1+t_\ell^2}\ge0,
\qquad
p=\frac{1+D}{2}+\lambda^2\frac{1-D}{2}\ge\frac12 .
$$

Thus $\kappa_{\rm env}\le\sqrt2$ and independent restarts require at most
two attempts in expectation. Neither $G$ nor a grid table is needed by the
circuit generator. Repeated squaring within each axis supplies all $t_\ell$
in $n-d$ squarings for $d$ axes. The bias takes $O(k)$ more real field
operations. Counting angle evaluations as primitive, the classical
generator uses $O(n+k)$ work and storage with indexed bit access.

## Exact matched phase and resource count

Set $\theta=\arccos(1-1/(2p))$ and $z=e^{i\theta}$. Let $S_g$ multiply
the flag-zero sector by $z$ and $S_0$ multiply the all-zero label and
flag by $z$. Each is identity on its orthogonal complement.
Write $v=W|0^{n+1}\rangle=u+w$ with good component $u$ of squared norm
$p$ and bad component $w$. Then

$$
W S_0 W^\dagger S_g v
=z u+w+(z-1)(1-p+pz)(u+w).
$$

The coefficient of $w$ is $z+p(z-1)^2=z(1-4p\sin^2(\theta/2))=0$.
The output is $(z-1)u$. Hence the flag is zero with certainty and
the normalized target has known phase $\sqrt p(z-1)$ of modulus one.
This statement includes $p=1$. The phase matters under external control.
No controlled version or compensation circuit is charged here.

The emitter uses $X,P(\theta),X$ for $S_g$. For $S_0$, flip the $n+1$
tested bits, compute their conjunction using a chain of $n$ Toffolis on
$n$ fresh work bits, phase the last work bit, invert the chain and undo
the flips. All work bits return to zero. In this logical all-to-all gate
model the emitted lists have the following exact lengths before optimization.

| Circuit | $R_y$ | CX | $P$ | X | Toffoli | Clean work beyond flag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| $W$ | $n+2$ | $2k$ | 1 | 0 | 0 | 0 |
| $W S_0 W^\dagger S_g W$ | $3n+6$ | $6k$ | 5 | $2n+4$ | $2n$ | $n$ |

The second row pays for two forward preparations and one inverse.
Keeping zero angles, serial depth is at most $7n+6k+15$. The problem
parameters supply all data. There are no table oracle calls. Measurement,
routing, gate synthesis and fault tolerance need their own cost models.

## Robustness

Suppose every emitted rotation or phase angle has absolute error at most
$\eta$, with X, CX and Toffoli exact. Telescoping the product of unitaries
and bounding the operator norm errors of $R_y$ and $P$ by $\eta/2$ and
$\eta$ respectively gives joint output error at most

$$
\delta=\big(3(n+2)/2+5\big)\eta.
$$

If the two matched phases are instead computed from $\tilde p$ clipped
to $[1/2,1]$, with angle error $\eta$ relative to that computation,
add $4|\tilde p-p|$ to $\delta$. Indeed
$\theta'(p)=-1/(p\sqrt{4p-1})$ has absolute value at most two.
The failure probability is at most $\delta^2$ by orthogonal projection.
If $\delta<1$, the normalized successful state differs from the ideal
phase-aligned target by at most $2\delta$, by contraction of the projection
and the reverse triangle inequality. This bound assumes certified angle
errors. The binary64 example does not certify transcendental rounding or
underflow of repeated squares.

## Comparison under the same target

With a uniform reference on $2^n$ labels, label zero alone forces any
single fixed-label filter to have $p_{\rm uniform}\le\|f\|^2/2^n$.
If every $q_i\le q_*<1$, then
$\|f\|^2\le G^2\le(1+q_*^2)^n$. Consequently

$$
p_{\rm uniform}\le\left(\frac{1+q_*^2}{2}\right)^n .
$$

This exponential obstruction compares single fixed-label filters with
different references. It leaves arbitrary state-preparation algorithms
unconstrained. Refining a physical grid can move $q_*$ towards one, in
which case there need not be a uniform exponential separation.

## Replay

Run `python -B -m unittest discover -s experiments/spw-envelope -v`
from the repository root. Small statevectors are replayed gate by gate
against direct grid evaluation, including both flag sectors and all work
bits. The 128-bit case checks list size only. The tests are deterministic
diagnostics. No Lean certification or hardware execution is claimed.
