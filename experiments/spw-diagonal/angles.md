## A signed angle word from rational data

For $m\ge 2$ let $\delta=2\pi/2^m$ and $Q=2^{m-2}$. Given an integer or
fraction $x\in[-1,1]$, `word(x, m)` returns a signed integer $|k|\le Q$ with

$$
 |\sin(k\delta)-x| \le |k\delta-\arcsin x|
 < \tfrac58\delta < 4\cdot 2^{-m}.
$$

The first inequality uses the unit Lipschitz bound for sine. Zero and
$\pm1$ map exactly to $0$ and $\pm Q$. All other inputs use odd symmetry.
`sin_bounds(k, m)` encloses the **ideal** sine in a rational interval of width
less than $2^{-2m-4}$. Any error from gradient preparation is separate.

### Integer bounds for each midpoint

Bisect the arc $[0,\pi/2]$ with scale $B=2^{3m+6}$. At level $j$ the
cosine of half the current arc length is $C_j=\cos(\pi/2^{j+1})$.
Starting with $c_0=0$, compute

$$
 c_j=\left\lfloor\sqrt{B(B+c_{j-1})/2}\right\rfloor .
$$

Then $c_j\le BC_j\le c_j+2$. Indeed $C_j=f(C_{j-1})$ for
$f(t)=\sqrt{(1+t)/2}$. On $[0,1]$ its derivative is between $0$ and $1/2$,
so each step halves the previous allowance and flooring adds at most one.

Suppose $a,b$ underestimate the two endpoint sines scaled by $B$ by at
most $E_{j-1}$ each, initially $a=0,b=B,E_0=0$. The midpoint sine is the
sum of the endpoint sines divided by $2C_j$. Its scaled lower bound and
error allowance are

$$
 L=\left\lfloor\frac{B(a+b)}{2(c_j+2)}\right\rfloor,\qquad
 E_j=2E_{j-1}+9=9(2^j-1).
$$

Since $C_j\ge 1/2$, using the lower endpoints costs at most $2E_{j-1}$.
Replacing $C_j$ by $(c_j+2)/B$ costs at most $8$ more scaled units since
the absolute derivative of $(a+b)/(2t)$ is at most $4B$ for $t\ge1/2$.
Flooring costs one. Thus $[L,\min(B,L+E_j)]$ encloses the scaled midpoint
sine. Keeping $L$ for the new endpoint preserves the induction. Finding
an interior index $|k|$ takes at most $m-2$ bisections, giving the claimed
width since $E_{m-2}/B<2^{-2m-4}$. Negating reverses interval endpoints.

### Half-step decisions near a flat endpoint

Search the finer grid of $2Q$ intervals of length $\delta/2$. Compare
$\lfloor B|x|\rfloor$ with each scaled enclosure. Strictly outside it,
monotonicity selects the correct subarc. If the search ends with adjacent
indices $r-1,r$, the even endpoint is $2\lfloor r/2\rfloor$, so the error
is at most $\delta/2$.

Inside an enclosure at index $i$, stop and use $\lfloor i/2\rfloor$.
Set $u=\arcsin|x|$ and $v=i\delta/2$. Since $j\le m-1$,

$$
 |\sin u-\sin v|\le (E_j+1)/B < 2^{-2m-3}.
$$

For $d=|u-v|$ on this quarter circle, the smallest sine difference for
fixed $d$ occurs at the upper endpoint by concavity. It is
$1-\cos d=2\sin^2(d/2)\ge 2d^2/\pi^2$. Hence $d<\delta/8$ even near
$\pi/2$. Dropping an odd half-step costs at most $\delta/2$ more.
This proves the error bound without requiring a tie decision or promising
correctly rounded nearest integers.

The input is scaled once by integer division on $O(m+s)$-bit operands
for an $s$-bit rational entry. Each of $O(m)$ stages uses a constant
number of integer operations, including division and integer square root,
on $O(m)$-bit operands. The work is polynomial in $m+s$ per stored entry.
An arbitrary table still incurs the cost of reading and processing its entries.

`test_angles.py` checks small grids by an independent exact order test
via $1-2\sin^2 t=\sin(\pi/2-2t)$. This derivation and those finite checks
carry no Lean or gate-level certification.
