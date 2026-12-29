# From a Hermite grid to one oscillator

The [CV–DV route](../../website/research/state-preparation-wiki.json)
asks what a qubit preparation buys in a continuous-variable model. This
experiment gives a finite-energy isometry, an explicit hybrid conversion
in a stated gate alphabet and outward rational bounds on the output error.
The ideal conversion can reproduce a constant between two equal samples
without introducing a jump. It pays for this with signed lobes and increased
kinetic energy. Its non-Gaussian resource count grows linearly in the
**number of points**.

Run from the repository root with Python 3.11+ and NumPy.

~~~sh
python -B experiments/spw-cvdv/examples.py
python -B -m unittest discover -s experiments/spw-cvdv -v
~~~

For example, from this directory,

~~~python
from fractions import Fraction as F
from bridge import Axis, Faults, bound, emitted

a = Axis(10, 1, F(5, 2))
gates, report = emitted(a, levels=2**24)
print(len(gates), float(report.dv_column), float(report.total))
print(report.resources)
success_floor, conditional_error = report.project()
~~~

The example replayed 19,272 RY/CX gates here. The DV column error was
bounded by $6.2\cdot10^{-14}$ and the unprojected state error by $0.01243$
with ideal conversion. [examples.py](examples.py) also shows nonzero
**assumed** component tolerances. No actual pulse calibration, experimental
result, Fock projection device or new Lean certification is available.

## Contract and isometry

Use $\hbar=1$, $p=-i\partial_x$ and number operator $(x^2+p^2-1)/2$
in oscillator units. Set $N=2^m$, $m\ge1$, $R=\pi L\ge1$, $h=2R/N$,
$x_j=-R+jh$. The code takes a positive rational $L$ and requires an
outward lower bound of at least one on $R$. The desired normalized state
is $f/\|f\|_{L^2}$ on the **whole real line**, with $f=H_k$ the
[exponential tails and Hermite splice](../spw-structured/README.md#literal-target-and-access),
$k\ge0$. These profiles differ from oscillator number eigenfunctions.
All amplitude comparisons include phase and all work sectors.

Extend a complex unit vector $v$ on indices $0,\ldots,N-1$ by zero.
On $[x_j,x_{j+1}]$, $-1\le j<N$, put $t=(x-x_j)/h$ and set

$$
a=(3\sqrt{21}-7)/2,\quad \phi(t)=1-t+a t(1-t)(1-2t),\qquad
(Vv)(x)=\frac{v_j\phi(t)+v_{j+1}(1-\phi(t))}{\sqrt h}.
$$

Use zero elsewhere. The left exterior cell is essential even for $v=e_0$.
The cells agree at each knot. Reflection sends $\phi$ to $1-\phi$,
and $\int_0^1\phi(1-\phi)=(35-7a-a^2)/210=0$. Thus both shapes
have squared norm $1/2$. Integrating a product on each cell gives half
of each endpoint inner product, so summing preserves the full complex
inner product. The same argument defines an isometry from $\ell^2(\mathbb Z)$
on the infinite grid. For finite vectors the continuous,
compactly supported piecewise cubic has a square-integrable weak
derivative and a finite position moment. No second weak
derivative in $L^2$ is required.

## A grid error that includes both omitted tails

Take $s_j=\sqrt h f(x_j)$, with $v=s/\|s\|$ on the retained grid.
First interpolate **all** samples. In one cell the residual equals
$\phi\int_{x_j}^x f'-(1-\phi)\int_x^{x_{j+1}} f'$.
By Cauchy–Schwarz its squared modulus is at most the cell integral of
$|f'|^2$ times $h[t\phi^2+(1-t)(1-\phi)^2]$. The integral of the
bracket over $t$ is $(9-\sqrt{21})/20<2/9$. Dropping samples
$j<0$ and $j\ge N$ then costs exactly their discrete norm by isometry.
The two geometric sums give

$$
\|f-Vs\| \le h\sqrt{2D/9}
              +e^{-R}\sqrt{h\coth h}
\le h\sqrt{2D/9}+e^{-R}\sqrt{1+h}=E,
\qquad D\ge \|f'\|^2.
$$

The last inequality follows from $e^{2h}-1\ge 2h$. For $D$,
[bridge.py](bridge.py) uses the [same polynomial coefficients](../spw-structured/grid_certificate.py)
in $u=-x$. Replace $e^{-1}$ by $z$ in the polynomial $P_z$ and
evaluate $(1+z^2)/2+\int_0^1(P_z')^2$ by exact integration.
The tail term uses the actual endpoint at $z=e^{-1}$. The expression
is convex in $z$, so the larger endpoint value on $[1/3,3/8]$ suffices.
The splice is continuous also at order zero.

Since the right tail alone gives $\|f\|^2\ge1/2$, let $r^2=2E^2$.
For $r<1$, the angle to the raw interpolant is acute and its sine is
at most $r$ by orthogonal projection onto its line. Thus the normalized
distance is at most $\sqrt{2r^2/(1+\sqrt{1-r^2})}$. Use two otherwise.
The retained norm is positive since the central sample equals one.
The implementation uses [dyadic enclosures](../spw-structured/grid_certificate.md)
for $\pi L$ and exponentials, rounds radicals upwards and subtracts
one unit from the inner square root to round it down. Precision
`bits` also controls any literal DV replay. Larger grids can need
higher precision, particularly in the boundary energy term below.

## Energy and a final number cutoff

Put $K=\int_0^1|\phi'|^2=1+a^2/5<10/3$. In the ideal output,

$$
\|pVv\|^2 = K h^{-2}\sum_{j=-1}^{N-1}|v_{j+1}-v_j|^2.
$$

On the nonnegative half, a left sum of $e^{-2x}$ gives
$\|s\|^2\ge(1-e^{-2R})/2\ge3/8$. The interior sum of squared sample
differences of $f$ is at most $hD$ by Cauchy–Schwarz, and the two
outer jumps add $e^{-2R}+e^{-2(R-h)}$. This proves the first bound

$$
\|pVv\|^2 \le \tfrac{10}3\tfrac83
    [D+(e^{-2R}+e^{-2(R-h)})/h],\qquad
\|xVv\|^2\le\min\{(R+h)^2,\ 2+2h^2+\tfrac{16}3(h+2)\}.
$$

For the second, bound the cell weight by the largest squared position
there, then use the cell isometry to charge $(|x_j|+h)^2$ per sample.
Use $(|x_j|+h)^2\le 2x_j^2+2h^2$. For $|x_j|\le1$ use $x_j^2\le1$.
Outside, $x_j^2 f(x_j)^2\le e^{-|x_j|}$, whose full grid sum times
$h$ is at most $h+2$ by comparison with the integral.

For fixed $k$ and $L=m/4$ starting at $m=2$, the analytic state bound
tends to zero and the final energy stays bounded. The intermediate chip
energy grows as $h^{-2}$. Even the final energy need not tend to the
target energy. The interior first differences divided by $h$ are cell
averages of $f'$, converging to $f'$ in $L^2$ by approximation with
continuous compactly supported functions and contractivity. The boundary
contribution vanishes in this schedule. The kinetic term therefore retains
a factor $K>1$ relative to the target, while the position moment converges
by local convergence and the uniform exponential tail estimate above.
At fixed $R$, the edge contribution instead grows like $1/h$ and a
positive continuum tail is always missing.

Let $B$ be the resulting upper bound on mean number. The number
eigenstates of index at least $M$ carry probability at most $B/M$.
This is an **output** test only. A small state error need not control
energy. For example mix a real $v$ with the unit alternating vector
$w_j=(-1)^j/\sqrt N$ as $\sqrt{1-h}\,v+i\sqrt h\,w$ for $h\le1$.
Its distance vanishes, but its kinetic term is at least
$K(4-2/N)/h$. Accordingly, for an actual joint output within
$\eta$ of the ideal interpolation, `project()` uses the omitted
**norm** bound $q=\sqrt{B/M}+\eta$. If $q<1$, the success probability
of an exact final projection is at least $1-q^2$ and normalizing it
costs at most $\sqrt2 q\le99q/70$ in additional distance. The method
rejects an inconclusive cutoff. A repeat-until-success implementation
with fresh identical attempts would multiply expected costs by at most
$1/(1-q^2)$, plus the cost of one projection per attempt.

[Conversion and error ledger](conversion.md) explains the preparation
interface, non-Gaussian operation count, synchronization and $\eta$.
