# Counting invariant directions with two copies

A finite group $G$ acts by unitary matrices $U_g$ in dimension $d$.
Which matrices on **two copies** remain unchanged under simultaneous
conjugation by $U_g\otimes U_g$? The identity $I$ and the swap $F$
always survive. A single number tells us if there are more.

For $d>1$, let
$$
m_4=\frac1{|G|}\sum_{g\in G}|\operatorname{tr} U_g|^4.
$$
Then $m_4\ge2$. Equality means that the full fixed space is exactly
$\{aI+bF:a,b\in\mathbb C\}$. Otherwise $m_4\ge3$.
The result concerns all complex matrices. Positivity and trace constraints
on states are separate.

## First count the fixed space for one copy

Set $T(X)=|G|^{-1}\sum_g U_g X U_g^\dagger$.
The [finite averaging theorem](../finite-twirl/AverageChannel.lean)
makes $T$ a projection onto the space of matrices commuting with every
$U_g$. Its trace **as a linear map on the matrix space** is the dimension
of that space. For conjugation by $U_g$, the coefficient of $E_{ij}$
in the image of the same matrix unit is
$(U_g)_{ii}\overline{(U_g)_{jj}}$. Sum over both indices and then average.
This gives the [dimension formula](AverageDimension.lean)
$$
\dim_{\mathbb C}\operatorname{im} T
=\frac1{|G|}\sum_g |\operatorname{tr}U_g|^2=m_2.
$$
In positive dimension the identity contributes a positive term to $m_2$.
If this integer equals one, the [character criterion](../character-mixing/CharacterTest.lean)
and [orbit test](../finite-twirl/OrbitSpan.lean) give
$T(X)=\operatorname{tr}(X)I/d$. The other possible values are at least two.

## Apply the count to a pair

The [tensor-square representation](PairAction.lean) uses the same group
element on both factors. Its trace is $(\operatorname{tr}U_g)^2$, so its
second moment is $m_4$. In the [ordered-pair basis](DoubleLayout.lean)
the swap sends $(i,j)$ to $(j,i)$. Applying the same matrix to both factors
commutes with this exchange. When $i\ne j$, the identity and swap take
the basis vector at $(i,j)$ to distinct basis vectors. This proves
[linear independence](SwapPair.lean).

Their span therefore has dimension two and is contained in the fixed
space. The [fourth-moment test](MomentTest.lean) follows by equality
of dimensions and integrality. For $d=1$ the two matrices coincide,
and both moments are one.

## A qubit example

Use the eight unit quaternions $\{\pm1,\pm i,\pm j,\pm k\}$ acting in
the usual two-dimensional complex representation. For a unit quaternion
$a+bi+cj+dk$, the matrix is
$$
\begin{pmatrix}a+bi&c+di\\-c+di&a-bi\end{pmatrix}.
$$
Only $\pm1$ contribute to the trace sums, giving $m_2=1$ and $m_4=4$.
Extend to the binary tetrahedral group by adjoining the sixteen
quaternions with all four coefficients independently $\pm1/2$.
Each additional trace has absolute value one, so now $m_2=1$ and
$m_4=(32+16)/24=2$. The one-copy averages agree while the two-copy
averages have different image dimensions. The numerical illustrations
are separate from the general Lean proof.

## Reproduce the check

This experimental Part III extension contains a [contract](CONTRACT.md),
[formal statements](INTERFACES.md), [blind reading](decoded.md),
[comparison](comparison.md) and [proof map](topology.md).
In a trusted LF checkout with the pinned Lean and built Mathlib imports, run

~~~sh
lake env python3 -B experiments/quantum-foundations/two-copy-twirl/replay.py
~~~

The [replay](replay.py) checks [input hashes](binding.json), exact
statements and [compiled references](MomentGraph.lean) with transitive
axioms. It rebuilds experimental sources in a fresh directory. It cannot
authenticate the toolchain or admit new course or production nodes.
No Haar integration or circuit-cost statement is assumed.
