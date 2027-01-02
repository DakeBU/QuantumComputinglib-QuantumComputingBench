# Can a group average erase all directional information?

Let $U$ be an ordinary unitary representation of a finite group $G$
in dimension $d>0$. Average $X\mapsto U_g X U_g^\dagger$ over all $n=|G|$
group elements, with multiplicity, to obtain $T$. Compute one number
$$
S=\sum_g |\operatorname{tr}U_g|^2.
$$
Then $S=n$ exactly when every nonzero vector has spanning orbit.
Equivalently, the output depends only on the trace of the input.
Even if equality fails, the excess has an exact meaning.
For the [unnormalized Choi matrix](../channels/ChannelLayout.lean)
$J_T$ with output index first,
$$
\left\|J_T-\frac{I_{d^2}}{d}\right\|_F^2 = \frac S n - 1 .
$$
This measures a squared Frobenius error. It does not estimate an optimal
discrimination probability.

## Derivation

Let $E_{ij}$ be matrix units. Reshuffling entries yields
$\|J_T\|_F^2=\sum_{ij}\|T(E_{ij})\|_F^2$.
For any $X$, the [commutation property](../finite-twirl/AverageChannel.lean)
of $T(X)$ gives
$$
\operatorname{tr}[(U_g X U_g^\dagger)^\dagger T(X)]
=\operatorname{tr}[X^\dagger T(X)].
$$
Average the first factor and put $X=E_{ij}$. The new summand is
$T(E_{ij})_{ij}$, the average of
$(U_g)_{ii}\overline{(U_g)_{jj}}$. Summing gives
[$\|J_T\|_F^2=S/n$](CharacterPurity.lean).

Trace preservation gives $\operatorname{tr} J_T=d$. The two cross
terms in the centered square each subtract one, and the squared norm
of the center adds one. [This calculation](ChoiCenter.lean) only
requires trace preservation. Equality to the center specifies all images
of matrix units and hence $T(X)=\operatorname{tr}(X)I_d/d$ by linearity.
The [orbit theorem](../finite-twirl/OrbitSpan.lean) now gives the
[character test](CharacterTest.lean).

## Why the group size inequality is strict

If all nonzero vectors have spanning orbits, the identity alone
contributes $d^2$ to $S=n$. Equality $n=d^2$ forces every other trace
to vanish. Thus $A=\sum_g U_g$ has trace $d$. Left and right translation
give $U_h A=A=A U_h$ for each $h$. Consequently $A=T(A)=I_d$.
Then every $U_h=I_d$. For $d>1$ there is a nonidentity element, a
contradiction. Therefore [$n>d^2$](StrictBound.lean) in this case.

For $d=1$ even the trivial group has spanning orbits. In dimension two,
averaging the identity and $\mathrm{diag}(1,-1)$ leaves diagonal
entries unchanged. Here $S=4$, $n=2$ and the squared error is one.
Averaging all four Pauli conjugations erases direction, but the four
matrices do not form an ordinary representation of a group of order
four. The strict inequality concerns ordinary representations only.

## Check the proofs

This is an experimental extension of the [finite average](../finite-twirl/README.md).
See the [contract](CONTRACT.md), [statement packet](INTERFACES.md),
[blind reading](decoded.md), [semantic comparison](comparison.md) and
[proof map](topology.md). Use the pinned Lean environment with built Mathlib
imports and an LF checkout.

~~~sh
lake env python3 -B experiments/quantum-foundations/character-mixing/replay.py
~~~

The [replay](replay.py) checks [digests](binding.json) and signatures,
compiles the sources in a fresh directory with warnings as errors and
compares [compiled dependencies](CharacterGraph.lean) and transitive
axioms. These checks detect drift. They do not authenticate the checkout
or admit new production declarations.
