# Conditional states from approximate blocks

This experiment follows the [exact consumer](../qasc-ch9/result.md).
It gives the accepted probability bound, the joint conditional error
region, and a test for whether one prescribed output extends to a
globally valid approximate block. See the [contract](contract.md).
The [staged Lean proofs](LeanContract.md) cover the forward probability
and conditional error bounds. The [fresh retry proofs](RetryContract.md)
give capped and uncapped attempt costs. The inverse completion test is separate.

**Why check the extension?** Let $A=\operatorname{diag}(3,0)$,
$\alpha=2$, $\epsilon=1$, $b=(3,4)^\top/5$. A proposed scaled output
$y=(1,0)^\top$ has norm below two and lies within one of $Ab$.
Yet it is impossible. The inequalities $\|C\|\le2$ and
$\|A-C\|\le1$ force equality in the triangle inequality on $e_1$.
Thus $Ce_1=2e_1$, and the saturated row forces $C_{12}=0$.
Consequently the first coordinate of $Cb$ must be $6/5$.

In fact $C=\operatorname{diag}(2,c)$ for $|c|\le1$ describes all
possibilities. The exact success interval is $[9/25,13/25]$ and
the fidelity floor is $9/13$. If only $\|Ab\|$ is retained, the
universal success interval is $[4/25,1]$. The
[fixed-target test](extension.md) detects this distinction even
without an evident saturating basis vector.

## Accepted and rejected probabilities

Let $B=J^\dagger UJ$, $P=JJ^\dagger$, $R=(I-P)UJ$, and $C=\alpha B$.
Since $J^\dagger J=I$ and $U$ is unitary,

$$
UJ=JB+R,\qquad J^\dagger R=0,\qquad B^\dagger B+R^\dagger R=I.
$$

In particular $B$ is a contraction. For unit $b$, success has probability
$p=\|Bb\|^2\in[0,1]$ and failure has probability $\|Rb\|^2=1-p$.
Set $x=Ab$, $y=Cb$, $r=\|x\|$, $s=\|y\|=\alpha\sqrt p$.
From $\|A-C\|\le\epsilon$ one gets $\|x-y\|\le\epsilon$, hence

$$
(r-\epsilon)_+\le s\le\min(\alpha,r+\epsilon),\qquad
|p-r^2/\alpha^2|\le\epsilon(2r+\epsilon)/\alpha^2 .
$$

The second inequality factors the difference of squares. The nominal
$r^2/\alpha^2$ may exceed one, for example with $A=(\alpha+\epsilon)I$
and $U=I$. For $s>0$ the conditional system vector is $y/s$ because
$\alpha>0$. Fresh independent trials have tail $(1-p)^k$ after $k$
attempts. For $p>0$ the mean count is $1/p$ each for preparations,
unitary calls and projective tests. Under a strict margin $r>\epsilon$
this mean is at most $\alpha^2/(r-\epsilon)^2$. At $p=0$ no trial succeeds.
No statement about optimality of independent retries follows.

## Joint constraints at an observed success probability

For $rs>0$ put $z=\langle x,y\rangle/(rs)$ and
$h=(r^2+s^2-\epsilon^2)/(2rs)$. Squaring the error gives the exact
scalar constraints $|z|\le1$ and $\operatorname{Re}z\ge h$. For
representative distance $D=\|x/r-y/s\|$ and pure-state fidelity $F$,

$$
0\le D^2\le\min(4,2-2h),\qquad (1-D^2/2)^2\le F\le1.
$$

Indeed $D^2=2-2\operatorname{Re}z$ and $F=|z|^2$.
Thus $F\ge\max(0,h)^2$. For $h<0$ a pair saturating the distance
bound cannot attain this zero fidelity floor. A sign flip has distance
two and fidelity one.

**Sharpness when only the scalar data are fixed.** With at least two
system dimensions and one available ancilla qubit, take $b=e_1$,
$x=r e_1$, $y=s(ze_1+\sqrt{1-|z|^2}e_2)$, $A=xb^\dagger$ and
$C=yb^\dagger$. The operator error is exactly $\|x-y\|$. The contraction
$C/\alpha$ can be realized as the clean block by sending the first clean
column to $Jy/\alpha+\sqrt{1-s^2/\alpha^2}|1,e_1\rangle$, and the
remaining clean columns to $|1,e_j\rangle$ for $j>1$. Complete this
orthonormal family to a unitary. Every pair of allowed $D^2,F$ arises
by choosing the real part and then the imaginary part of $z$.
One system dimension forces $|z|=1$. Without ancillas $s=\alpha$ is
mandatory. In that case choose a unitary $B$ with $Bb=y/\alpha$ and
take $A=\alpha B+(x-y)b^\dagger$ for the analogous scalar realization.

**Before observing success.** For $r>\epsilon$, minimize
$h=(s+(r^2-\epsilon^2)/s)/(2r)$ on the allowed interval. Its minimum
occurs at $s_*=\min(\alpha,\sqrt{r^2-\epsilon^2})$.
Thus $D^2\le2-2h(s_*)$ and $F\ge h(s_*)^2$.
If the contraction cap is inactive this gives
$1-F\le\epsilon^2/r^2$. For $r=5,\epsilon=3,\alpha=4$ the example
$x=(5,0)$ and $y=(16/5,12/5)$ attains $F=16/25$ and $D^2=2/5$.
Lowering $\alpha$ to three improves the universal fidelity floor to
$25/36$. This depends on enforcing unitarity.

At $r=\epsilon>0$, positive $s$ implies $h=s/(2r)>0$, approaching
zero as $s$ decreases. Zero success is also feasible by flipping the
ancilla and choosing $A=\epsilon I$. For $0<r<\epsilon$ sufficiently
small positive $s$ permits the full disk. At $r=0$ the target ray is
undefined. At $\epsilon=0$ the positive branch reproduces the exact
consumer. In this exact case $r=0$ implies $x=y=0$ and $p=0$.

## Keeping a particular target matrix fixed

The preceding construction varies $A$. With the extra hypothesis
$\|A\|\le\alpha$ there is a stronger result. **Every inward image**
$\|y\|\le\|Ab\|$ at distance $\delta=\|Ab-y\|\le\epsilon$ can be realized
with this fixed $A$ and an ancilla. The formula below gives the block.

When $\delta=0$ take $C=A$. Otherwise use the input split along $b$ and
the output split along $v=(Ab-y)/\delta$. Write

$$
A=\begin{pmatrix}a&f\\g&T\end{pmatrix},
\qquad k=\alpha^2-|a|^2,\qquad
C=\begin{pmatrix}a-\delta&f\\g&T+(\delta/k)gf\end{pmatrix}.
$$

The contraction implies $\|f\|,\|g\|\le\sqrt{k}$. If $k=0$ omit the
correction because both vanish. The inward condition gives
$|a-\delta|\le|a|$. Now $Cb=y$ and $\|C-A\|=\delta$ by the diagonal
block structure of the difference. For $k>0$ put $w=fz$ and
$t'=t+\delta w/k$. The lower outputs of $A(t',z)$ and $C(t,z)$ agree.
Expanding their upper components gives

$$
|at'+w|^2-\alpha^2|t'|^2
-\big(|(a-\delta)t+w|^2-\alpha^2|t|^2\big)
=(|a|^2-|a-\delta|^2)(|t|^2+|w|^2/k)\ge0.
$$

It follows that $\|C\|\le\alpha$. Stack $C/\alpha$ over
$\sqrt{I-C^\dagger C/\alpha^2}$ and complete the resulting isometry.
This proves attainability of the worst strict-margin
conditional bounds for a fixed target satisfying the norm cap in dimension at
least two, since $s_*\le r$.

The lower-right correction can be necessary. Let $\alpha=\epsilon=6$,
$b=e_1$ and

$$
A=\begin{pmatrix}3-2i&-3-2i\\1+4i&-1+i\end{pmatrix},\qquad
y=(-3-2i,1+4i)^\top.
$$

Replacing only the first column violates the norm cap. The correction
sets the bottom-right entry to $(7-61i)/23$ and satisfies both global
bounds. For the naive update, the first diagonal entry of the slack
$36I-C^\dagger C$ is six. The determinant changes from $73$ on the
original matrix to $-155$ on the naive update.

## Checking a supplied unitary

Run the finite checks with Python 3.11+ from the repository root.

~~~sh
python -B -m unittest discover -s experiments/qasc-block-error -v
~~~

Run the example below from this directory. Its rejected outcome has
positive probability even though the projected action is exact.

~~~python
from fractions import Fraction as F
from consumer import certify
from exact import Q

c, s = F(3, 5), F(4, 5)
u = ((0, c, 0, -s), (c, 0, -s, 0), (0, s, 0, c), (s, 0, c, 0))
out = certify(u, ((0, 1), (1, 0)), (c, Q(0, s)), F(5, 3), 0)
print(out.probability, out.rejection_probability, out.expected_trials, out.fidelity)
# 9/25 16/25 25/9 1
~~~

Use `Q(real, imaginary)` for a Gaussian rational, or a real integer or
`Fraction`. Results for the branch vectors use their original magnitudes.
An undefined conditional comparison is `None`. For zero success the expected
waiting time is infinite, represented by `expected_trials=None`.
The rejected vector omits the leading zero sector. The scaled overlap
is $\langle Ab, Cb\rangle$. The [forward checker](consumer.py) tests
the entire supplied unitary and the norm promise before reporting
either branch. Its `inward` function also returns the scaled block
constructed above. It verifies both norm bounds on the returned matrix.

[exact.py](exact.py) provides the Gram matrix routines and checks
positive semidefiniteness of
$M=\epsilon^2 I-(A-C)^\dagger(A-C)$ with rational arithmetic.
A negative diagonal entry is a witness. A zero pivot with nonzero off-diagonal
entry $q$ gives a negative direction supported on two coordinates by
choosing the first coordinate $-(|M_{jj}|+1)q/(2|q|^2)$ and the other
one. A decoupled zero pivot can be skipped. For a positive pivot $p_0$
and remaining first row $w$, minimize the quadratic form in the leading
coordinate at $-wz/p_0$ and recurse on the Schur complement. Lifting
a negative direction back gives a `NormViolation` whose `witness` and
`excess` certify the original inequality failure. For example identical
error columns $(1/2,0)^\top$ have individual norm $1/2$ but joint norm
$1/\sqrt2$. This catches a violation even when the supplied input passes.

The dense check takes cubic arithmetic work and quadratic storage in
the joint dimension, exponential in the qubit count. Rational bit costs
depend on the entries and elimination intermediates. The computed
fidelity, overlap and probabilities are exact. Integer square roots recover rational
roots exactly and enclose irrational ones on a dyadic grid.
Squared distances are enclosed to width
at most $2^{1-\mathrm{bits}}$.

For success bounds retain the exact value of $2r\epsilon/\alpha^2$
when rational. Otherwise round up to a multiple of $2^{-\mathrm{bits}}$.
Adding this to
$(r^2+\epsilon^2)/\alpha^2$ gives an upper estimate $U_+$ of
$(r+\epsilon)^2/\alpha^2$. Clip at one for the reported upper bound.
When $r>\epsilon$, use the **unclipped** $U_+$ to compute the lower bound

$$
\frac{((r^2-\epsilon^2)/\alpha^2)^2}{U_+}.
$$

This remains positive even for a tiny strict margin. The upper and lower
bounds each differ from the sharp scalar endpoint by at most
$2^{-\mathrm{bits}}$, since the lower endpoint never exceeds the
unclipped upper one. Both are invariant under a common change of units,
and the probability interval is exact when $\epsilon=0$. For example,
$r=10^{-100}$, $\alpha=2r$, $\epsilon=0$ gives $[1/4,1/4]$ at any
positive bit precision.

## Testing a proposed image

From this directory, using a recent Node.js runtime, run

~~~sh
node test_completion.cjs
~~~

The [decision procedure](completion.cjs) takes a square matrix, a unit
input expressed as an integer vector over a positive denominator, a
candidate image, a positive scale and a nonnegative tolerance. Each
matrix or vector entry is a real BigInt or a pair of BigInts giving
real and imaginary parts. Multiply $A,y,\alpha,\epsilon$ by one common
positive integer to clear their denominators. The input has its own
denominator. For the opening example the common multiplier is five.

~~~js
const completion = require("./completion.cjs");
const data = {
    A: [[15n, 0n], [0n, 0n]], input: [3n, 4n], bDen: 5n,
    alpha: 10n, epsilon: 5n
};
console.log(completion({...data, y: [5n, 0n]}).reason);   // pencil
console.log(completion({...data, y: [6n, 4n]}).feasible); // true
~~~

Malformed data throw. A well-formed failure identifies a violated
image cap, input error, global target cap or matrix pencil test. The
last test returns the primitive integer polynomial in ascending degree,
its sign immediately right of zero, and its number of distinct positive
roots of odd multiplicity. The empty polynomial represents zero.
A positive decision certifies existence. The routine neither constructs
a circuit nor validates a supplied unitary.

The [tests](test_completion.cjs) include an identically zero determinant,
a repeated singularity, a complex correction, a narrow failure missed by
all interpolation samples and a comparison to 715 analytic disk tests
in two bases. The matrix criterion works for arbitrary positive finite
dimension. In qubit use the system dimension is a power of two.
The inverse test and synthesis remain outside the staged Lean
proofs. Production admission and reader review are pending.
