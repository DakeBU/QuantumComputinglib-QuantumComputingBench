## Computing the signed clean amplitude

Write $T_k$ for addition by $k$ modulo $2^m$ on the little-endian gradient
register $Y$, acting trivially on every padding register. Let $P$ be the
actual preparation, $|g\rangle=P|0\rangle$, and
$C(k)=\langle g|T_k|g\rangle$. Applying $P^\dagger$ and projecting all
gradient, padding and scratch wires onto zero gives this overlap. Starting
the signal at zero, apply $H$, then $T_{-k}$ for signal zero or $T_k$ for
signal one, then $H,S^\dagger,X$ in that order. The signal-zero component
is the old difference component times $-i$. Since $T_{-k}=T_k^\dagger$,
the clean amplitude is

$$
 -i\frac{C(-k)-C(k)}{2}=-\operatorname{Im}C(k).
$$

For an ideal positive-frequency gradient this gives $+\sin(2\pi k/2^m)$.
The actual gradient can leave nonzero failure components after the inverse.

### A two-carry calculation

Set $h=\min(3,m)$, $r=m-h$, $p=\mathtt{bits}$ and $D=2^{2p}$. Reduce
$k$ modulo $2^m$. For $0\le j<r$ the Gaussian integers $v_j$ from
`digits(m-j, bits)` have local index $2u+y$, where $u$ is padding and
$y$ the old $Y_j$ bit. A zero-to-one flip contributes the numerator

$$
 z_j=\sum_u v_j[2u]\,\overline{v_j[2u+1]} .
$$

A one-to-zero flip gives $\overline{z_j}$. The denominator in each case
is $D$. The same padding label must occur in the bra and ket because
addition fixes the padding. In particular, at $m=4,p=3$ the numerator
is $5(5-2i)+1+4=30-10i$. Both nonzero padding terms matter.

After processing $j$ low positions, let $W_c/D^j$ be the overlap sum
restricted to inputs that send carry $c$ into position $j$. Initially
$(W_0,W_1)=(1,0)$. For increment bit $d$ and incoming carry $d$,
the sum adds $2d$ to the old bit. The bit stays unchanged and the carry
remains $d$. The sum over both bit values and all padding equals one
by normalization. For incoming carry $1-d$ the bit flips and its old
value is the outgoing carry. The two disjoint cases yield

$$
 (W'_0,W'_1)=W_{1-d}(z_j,\overline{z_j})+D W_d e_d ,
$$

where $e_d$ is the coordinate vector at $d$. This recurrence uses the
product structure across factors, including their separate padding.

For fixed final carry $c$ the exact high word undergoes addition by
$\lfloor k/2^r\rfloor+c$ modulo $2^h$. Its Fourier phase yields

$$
 C(k)=D^{-r}\sum_{c=0}^1 W_c
  \exp\!\left(-2\pi i\frac{\lfloor k/2^r\rfloor+c}{2^h}\right).
$$

For $W_c=x+iy$ the negative imaginary parts at successive quarter turns
are $-y,x,y,-x$. At an intermediate eighth turn take the adjacent sum
times $\sqrt{2}/2$. This returns an exact pair of fractions for
$a+b\sqrt{2}$. In the example above $k=1$ gives $(5/32,5/32)$.

Each factor has $O(p)$ labels. The contraction after digit generation uses
$O(rp)$ integer arithmetic operations. Each transition has absolute column
sums at most $D$ because $2|z_j|\le D$ by Cauchy–Schwarz. Thus each carry
numerator has $O(1+rp)$ bits. Digit generation adds $O(m^2)$ integer square
roots on $O(1+p)$-bit numbers, plus the list work. This is a polynomial
classical diagnostic for one increment. An exhaustive scan of arbitrary
input labels still costs one evaluation per label.

### Optional projection error estimate

Let $|f\rangle$ be the ideal gradient with zero padding and
$|g\rangle=\alpha|f\rangle+|e\rangle$, with $e\perp f$.
The ideal vector is an eigenvector of both $T_k$ and its adjoint, so
both cross terms vanish. With $\lambda=e^{-2\pi i k/2^m}$,

$$
 |C(k)-\lambda|
 =|\langle e|T_k|e\rangle-\lambda\|e\|^2|
 \le 2\|e\|^2 \le 2\|g-f\|^2 \le 12r/2^p.
$$

The final inequality uses the preparation estimate from
`phase-gradient/README.md`. The same bound, capped at two, applies to the
signed amplitude. This estimate controls the projected block only.
The full output including failure components requires its own estimate.

The tests use a separate exact simulation of the logical preparation and
explicit modular shifts of the physical basis amplitudes for small words.
These are experimental finite checks. A general gate-level Lean correctness
theorem remains open.
