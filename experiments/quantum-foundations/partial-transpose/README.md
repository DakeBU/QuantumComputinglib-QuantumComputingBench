# Right partial transpose and the swap test

Fix the product basis of two copies of $\mathbb C^d$. Write $F$ for
exchange, $\Gamma$ for transposition on the second factor alone and
$\Omega=\sum_i |i,i\rangle$. We use ordinary trace. The vector has
squared norm $d$. Put $T=\Omega\Omega^\dagger$.

For any matrix $X$, the [trace pairing](TransposePairing.lean) and
involutivity of $\Gamma$ give
$$
\operatorname{tr}(FX)
=\operatorname{tr}(\Gamma(F)\Gamma(X))
=\Omega^\dagger\Gamma(X)\Omega .
$$
In particular, a negative real part [excludes](PptWitness.lean)
positive partial transpose (PPT). A finite convex mixture of product
densities [has PPT](TransposePositive.lean), since $\Gamma(A\otimes B)
=A\otimes B^{\mathsf T}$ and transposition preserves positivity.
For a state the negative sign therefore witnesses entanglement.
A general converse would require further hypotheses.

## Sharp threshold for the Werner family

Take $d>1$, $s\in[-1,1]$ and
$W=((d-s)I+(ds-1)F)/(d(d^2-1))$.
The [trace identities](../werner-states/WernerPositive.lean) imply
$\operatorname{tr}(FW)=s$. Hence PPT requires $s\ge 0$.
For the other direction, split
$$
\Gamma(W)=\frac{d-s}{d^2(d^2-1)}(dI-T)+\frac{s}{d^2}T.
$$
Both coefficients are nonnegative when $s\ge0$. The first matrix
$M=dI-T$ satisfies $M^\dagger M=dM$ since $T^2=dT$, giving a
[Gram certificate](TwinGram.lean). The second matrix is an outer product.
This [proves the equivalence](WernerTranspose.lean) without an action or
a design. At $s=0$ the vector $\Omega$ is in the kernel. The eigenvalue
on its span is $s/d$, whereas the quadratic form used above equals $s$.

## Replay

Run in a trusted checkout with LF line endings and the pinned toolchain.

~~~sh
D=experiments/quantum-foundations/partial-transpose
python3 -B "$D/ppt_example.py"
lake build && lake build Tests
lake env python3 -B "$D/replay.py"
~~~

The [exact check](ppt_example.py) covers dimensions two through five at
quarter steps in $s$ and includes complex inputs to distinguish transpose
from adjoint. Leave Python assertions enabled. The [Lean replay](replay.py)
checks the [input digests](binding.json), [statements](INTERFACES.md) and
[compiled references](PptGraph.lean). See the [contract](CONTRACT.md),
[blind reading](decoded.md), [comparison](comparison.md) and
[proof map](topology.md). This is experimental library work outside the
production registry. Both reading and comparison are AI reviews.
