# Compiling the mode sampler

Use the [XX path and bath conventions](README.md). The compiler accepts
integers or exact fractions. Assume adjacent two-qubit rotations specified
by rational matrix entries, single-qubit Z gates, discard and reset to
a bit, and independent fair random bits with classical comparison and
feed-forward. The bounds below use the full trace norm, including when
the input is entangled with a reference.

## Obtaining the exact angles

[normal_modes.py](normal_modes.py) uses the weighted Vandermonde
$Y_{ij}=\sqrt{\binom Ni}\, i^j$. The degree-$j$ coefficient polynomial
from the path diagonalizer has leading coefficient $(-2)^j/j!$,
as seen by writing its generating function as
$(1+z)^N(1-2z/(1+z))^i$. Thus $O=Y D$ for upper triangular $D$
with diagonal signs $(-1)^j$. In the positive-diagonal QR of $Y$,
$Q^\top O$ is orthogonal upper triangular with those signs. It equals
$\mathrm{diag}((-1)^j)$.

Eliminate column $j$ from bottom to top on adjacent rows. With active
rows $\sqrt a\,v,\sqrt b\,w$ and initial entries $x,y$ of $v,w$
normalized to signs, let $d=a+b$. The rotation with rows $(c,s)$,
$(-s,c)$ has $c=x\sqrt{a/d}$ and $s=y\sqrt{b/d}$. It gives rows

$$
\sqrt d\, (a x v+b y w)/d,\qquad \sqrt{ab/d}\,(xw-yv).
$$

Drop the zero pivot in the lower row and absorb the square of its
next leading magnitude into the weight. All stored data are rational.
The last pivot is positive by the Vandermonde determinant. Apply the
odd-wire Z signs first, then inverse rotations in reverse elimination
order. On qubits the singly occupied basis is ordered by occupied wire,
lower first. Each rotation fixes vacuum and double occupation exactly,
since its determinant is one. A Z multiplies all states containing that
wire by $-1$. Adjacent wires imply no intervening parity sign. These
are precisely the exterior lifts, including the determinant on the fully
occupied sector. Omitting signs can change the unitary even if a
particular diagonal input is unaffected.

### Why normalization is safe

Let $H_{i,j}$ be the minimum squared norm of a monic degree-$j$ polynomial
on $i,\dots,N$ with weights $\binom Nx$. It is zero for a suffix of
length $j$. For longer suffixes $H_{i,j}>H_{i+1,j}$.
Equality would require the minimizing polynomial $p$ on the larger
suffix to vanish at $i$. For $j>0$, orthogonality against
$q=p/(x-i)$ would give a zero weighted sum of $(x-i)q(x)^2$, impossible
on the remaining $j$ or more points. Degree zero is immediate.

The suffix QR pivot square at degree $j$ is $H_{i,j}$ by least squares.
This QR is embedded in the global sweep. In each earlier column $l$,
keep just the rotations with upper row at least $i+l$. The omitted
rotations only change rows with indices at most $i+l$, leaving the
rows needed for the next column unchanged. In column $j$ the operation at rows $i+j,i+j+1$ finishes
the suffix pivot. Its lower input is the completed next-suffix pivot.
The same argument applies when the suffix pivot is already the last
row. The upper input therefore has positive square
$H_{i,j}-H_{i+1,j}$. This proves the nonzero next-pivot assertion
inductively, starting with the positive first column.

For a bit bound, products of pivot and later entries in the completed
suffix pivot row are entries of a Schur complement of $Y_i^\top Y_i$
for the suffix matrix $Y_i$. They are ratios of integer minors by the
bordered determinant formula. The corresponding upper input products
are differences of these products for successive suffixes, by invariance
of two-row inner products under the rotation. Divide by the pivot
square to bound all normalized row ratios. The moment entries have
$O(n\log(n+1))$ bits, so the minors and all these reduced ratios have
$O(n^2\log(n+1))$ bits by the determinant bound. Each row update uses
a constant number of rational operations per entry followed by reduction.
There are $O(n^3)$ such operations and $O(n^2)$ stored numbers.

## From angles and energies to finite words

[thermal.py](thermal.py) uses a common precision $b\ge1$, $M=2^b$.

* For a Givens word reduce to the first quadrant using the two signs.
  Binary search for the largest $i$ satisfying
  $(M^2-i^2)^2\ge c^2(M^2+i^2)^2$ on $0\le i\le M$.
  Replace zero by one. This approximates the tangent of the half angle
  within $1/M$, including arbitrarily small rotations. Restore the signs
  to $(M^2-i^2,2Mi)/(M^2+i^2)$. These entries give an exactly unitary
  gate. The angle error is at most $2/M$ by the derivative of arctangent.
  The operator error is at most the angle error by the rotation chord
  formula. There are $O(b)$ rational comparisons per gate, and each
  output word has $O(b+\log(n+1))$ bits including its address.
* For $x=\beta d_j$, use
  [the rational exponential routine](../spw-structured/grid_certificate.py)
  at precision $b+3$ on $|x|$. It returns $y\in[0,1]$ with
  $|y-e^{-|x|}|\le1/(8M)$. Large arguments saturate to zero before
  Taylor expansion. The remaining range is at most $b+3$. Halving,
  a linear number of Taylor terms and fixed-point squaring take
  polynomial bit cost in $b$ and the input bit length.
  Round $My/(1+y)$ to the nearest integer, at least one, and complement
  the resulting count for negative $x$. Zero energy gives exactly $M/2$.
  Without clamping, the absolute probability error is at most $5/(8M)$
  by the Lipschitz bound. If rounded to zero, the true minority
  probability lies in $[0,5/(8M)]$, so the clamped error is at most
  $1/M$. The code uses the sharper endpoint bound $e_j$ from propagating
  the clipped interval for $y$ through this monotone function.
  Full rank is retained. No relative-accuracy claim is made for rare
  events.
* For $k>0$ use $k$ fresh bits per mode to skip the reset exactly when
  the word is zero, hence $u=2^{-k}$. Otherwise use $b$ fresh bits and
  reset to one when the word is below threshold. For $k=0$ implement
  the identity without gates. For direct preparation skip decoding
  and reset every qubit, so $u=0$. At $\beta=0$ the direct output is
  maximally mixed and encoding is unnecessary. A finite-time channel
  still uses the chosen frame.

## Total error and resources

With $G$ emitted Givens words, $Z$ emitted signs and $m$ possible resets,
the full error to the ideal replacement by the physical Gibbs state is at
most

$$
2[1-(1-u)^n]+2(1-u)\sum_j e_j+4G/M+2(G+Z)\eta+m\delta.
$$

Here $\eta$ bounds operator error per implemented unitary against its
rational word and $\delta$ bounds diamond error per bit reset. Assume
exact classical control. A change of thermal probability costs twice
its absolute size for diagonal replacement, even on an entangled input.
A unitary perturbation costs at most twice its operator norm by expanding
the two conjugations. Telescope through the channels and use trace norm
contractivity. Dropping the first term bounds the deviation from the
specified finite-time channel. Bounds may always be capped at two.

Each basis pass costs $n(n-1)/2$ adjacent rotations and $\lfloor n/2\rfloor$
signs. Finite-time evolution needs two passes and direct preparation
one, subject to the shortcuts above. There are at most $n$ resets,
$n(k+b)$ random bits (set $k=0$ for direct cost) and linear classical
bit work in that many bits per draw. No quantum workspace beyond the
system is required in the reset primitive model. A discard operation
or a source of fresh qubits is essential.

For $0<\epsilon<2$, `plan` chooses the least positive $k$ with
$2^k\ge4n/\epsilon$ for finite time. Choose the least positive $b$
with $2^b\ge2(2n+4G)/\epsilon$. Direct preparation drops the factor
of two in the latter condition. These suffice before hardware errors.
Reserve a smaller planning tolerance if those errors are nonzero.
Both word lengths are $O(\log(n/\epsilon))$ uniformly in the inverse
temperature, in addition to reading and operating on the exact input.
The exponential-size matrix operations in [dense.py](dense.py)
are diagnostics only. Fault-tolerant synthesis and a site-local
implementation of the bath on a long connected chain remain separate
questions.
