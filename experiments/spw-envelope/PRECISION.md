# From a state error budget to dyadic rotation angles

[The boundary circuit](BOUNDARY.md) uses real rotations. Here the classical
compiler takes exact rational data and emits a finite description of each
rotation, including the two matched phases. All angles are in radians.

For the same axis and parity promises, let the phase be rational in $[-4,4]$
and require a positive integer $b$. Write $m=\max_i m_i$ and $n=\sum_i m_i$.
Set

$$
B=b+m+\lceil\log_2 n\rceil+6,\qquad u=2^{-B}.
$$

The amplified output on the all-zero input has Euclidean distance less than
$2^{-b}$ from the ideal joint output, including its specified global phase,
zero flag and clean work bits. This uses logical gates acting exactly at
the emitted dyadic angles. The proof below bounds the classical rounding
error. Additional gate synthesis or device errors need separate budgets.

## Usage

From this directory, run the following Python snippet.

~~~python
from fractions import Fraction as F
from precision import compile_dyadic

plan = compile_dyadic([(3, F(2, 3)), (2, F(9, 10))], [4, 0], F(1, 3), F(-2, 7), bits=20)
gates = plan.circuit.amplified()
assert len(gates) == 62
assert plan.joint_error_bound < F(1, 2**20)
~~~

The ratios, attenuation and phase must be integers or fractions. Create
fractions from the intended rational data before converting anything to a
float. The design probability stored in the plan uses the rounded weights
and exact attenuation. It is an intermediate quantity for computing the
matched angle. It does not measure the success of the emitted circuit.

## Rounding the weights

Round each $q_i$ down to the grid $u\mathbb Z$. Within each axis,
square the previous rounded value and round down again. At bit $j$,
let $e_j$ be the absolute error in $t_j=q_i^{2^j}$. Both arguments of
each squaring belong to $[0,1]$, so $e_0<u$ and $e_{j+1}\le 2e_j+u$.
Hence $e_j < 2^{j+1}u$. Summing across all axes gives
$E=\sum_\ell e_\ell < n2^m u$ with $\ell$ indexing physical wires.

A rounded weight can become zero. We continue to apply the specified
parity circuit without dividing by that weight. The product formulas
for the design probability still apply. Each factor
$d(t)=(1-t^2)/(1+t^2)$ lies in $[0,1]$ and
$|d'(t)|=4t/(1+t^2)^2\le 2$. Telescoping the product of these factors
and using $(1-\lambda^2)/2\le 1/2$ gives

$$
\widehat p \in [1/2,1], \qquad
|\widehat p-p|\le\sum_{\ell\in K} e_\ell\le E.
$$

Compute $\widehat p$ exactly as a rational. Its ideal matched angle
differs by at most $2E$ from the original one by the derivative bound in
[the robustness calculation](BOUNDARY.md#robustness).

## Computing angles without binary floating point

To approximate $2\arctan x$ for rational $0\le x\le 1$, reduce $x>1/2$ via

$$
\arctan x=\arctan(1/2)+\arctan\big((2x-1)/(2+x)\big).
$$

This is the tangent addition identity on the principal branch. The
second argument is between zero and $2/5$. For each argument $s\le1/2$
use $N=\lfloor B/2\rfloor+1$ exact rational terms of the alternating
series $\sum_{j\ge0}(-1)^j s^{2j+1}/(2j+1)$. Its remainder has magnitude
at most $2^{-(2N+1)}\le u/4$. Double the sum of at most two such series
and round down to the angle grid. The resulting error is at most $2u$.

For $c=\lambda$ or $c=1-1/(2\widehat p)$ use

$$
\arccos c=2\arctan\sqrt{(1-c)/(1+c)}.
$$

For $r=(1-c)/(1+c)$ the integer square root of $\lfloor 2^{2B}r\rfloor$
times $u$ differs from $\sqrt r$ by less than $u$. The derivative of
$2\arctan$ is bounded by two. Including the series error gives at most
$4u$ in each arccos angle, even at $c=1$. Round the given phase directly
with error below $u$. Form inverses by reversing the list and negating
the stored angles exactly.

## Joint error and cost

First compare the two ideal circuits before angle rounding. The three
reference rotations on wire $\ell$ across the two attempts and one
inverse each change by at most $2 e_\ell$ in angle, hence at most
$e_\ell$ in operator norm. The two matched phases add at most $4E$ in
total. The difference in the two circuits therefore has norm at most
$7E$. Now charge angle errors of at most $4u$ each for $3n+6$ rotations
and five phase gates. Telescoping again gives the reported bound

$$
\delta = (7n2^m+6n+32)u < 2^{-b}.
$$

Indeed $7n2^m+6n+32\le45n2^m$ and $2^{B-b}\ge64n2^m$.
The probability of a nonzero flag is at most $\delta^2$. The normalized
accepted state has error at most $2\delta$ by projection and normalization.
Use one additional accuracy bit if that conditional error is the target.

The [gate counts](BOUNDARY.md#exact-matched-phase-and-resource-count)
are unchanged. With total input rational bit length $L$, each rounded
weight uses $O(B)$ bits and the exact probability uses $O(kB+L)$ bits.
Only this probability and the attenuation require the square-root step.
Each root supplies an $O(B)$-bit input to the arctangent. A series argument
with denominator $D$ permits a common denominator dividing
$D^{2N-1}\prod_{j<N}(2j+1)$. Thus series intermediates have
$O(B^2+B\log B)$ bits. The compiler takes $O(nB+k)$ rational arithmetic
steps plus two integer square roots and uses polynomial bit time in
$n,B,L$. The emitted list uses $O(n(B+\log n))$ bits including wire
indices. The calculation does not enumerate grid points. Writing all
wires already costs at least linear time in $n$.

Run the test command in [the overview](README.md#replay-and-scope).
Independent rational cosine enclosures check angles at and near the
endpoints. Floating-point statevector checks compare small joint outputs
to the original grid formula. An 80-bit axis checks a near-one ratio
without allocating its statevector. These checks do not establish a
Lean theorem or a fault-tolerant gate count.
