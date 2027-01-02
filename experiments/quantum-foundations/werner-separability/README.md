# When does swap decide separability?

Let $F$ exchange the two copies of $\mathbb C^d$. For a density
operator $X$ use the ordinary trace and write
$s(X)=\operatorname{Re}\operatorname{tr}(FX)$. A negative value
certifies entanglement in any dimension. When does a nonnegative
value certify separability?

Suppose $d>1$ and a finite group acts by unitaries $U_g$ with
$$
\frac{1}{|G|}\sum_{g\in G}|\operatorname{tr}(U_g)|^4=2.
$$
If $X$ commutes with every $U_g\otimes U_g$, then
$$
X\text{ is separable}\quad\Longleftrightarrow\quad s(X)\ge0 .
$$
The [Lean criterion](SwapCriterion.lean) uses finite convex sums of
product densities. The factors can be mixed and weights can be zero.
The criterion is exact. It provides no sampling budget for deciding a sign
arbitrarily close to zero.

## Why a negative sign is sufficient

For a product $A\otimes B$, its swap expectation is
$\operatorname{tr}(AB)$. The real part is nonnegative by positivity of
both factors, without any commutativity assumption. The
[linear witness](SwapWitness.lean) sums this inequality with the same
nonnegative weights as the product decomposition. Neither the group nor
the symmetry condition enters this argument.

## Why symmetry gives the converse

The [invariant-state classification](../werner-states/README.md) fixes
the state from the single real parameter $s=s(X)\in[-1,1]$ as
$$
W(1,s)=\frac{(d-s)I+(ds-1)F}{d(d^2-1)}.
$$
Suppose $0\le s\le1$. Take two orthogonal coordinate projectors
$P_0,P_1$ of rank one. Set $A=P_0$ and $B=sP_0+(1-s)P_1$. Both are
densities and [their overlap](Overlap.lean) is $s$. By the
[finite average formula](../werner-average/README.md),
$$
W(1,s)=\frac1{|G|}\sum_{g\in G}
 (U_g A U_g^\dagger)\otimes(U_g B U_g^\dagger).
$$
The [orbit proof](ProductOrbit.lean) verifies normalization and positivity
of both local factors and reindexes the group by a finite interval.
The two factors in a summand use the same group element. The construction
includes $s=0$ and $s=1$. It requires the specified action and does not
establish existence of such an action in arbitrary dimension.

## A finite example in dimension two

The [integer check](binary_example.py) uses the 24 matrices
$$
U=\frac12\begin{pmatrix}a+ib&c+ie\\-c+ie&a-ib\end{pmatrix}
$$
with coordinates $(a,b,c,e)$ and one coordinate equal to $\pm2$ and the rest zero, or with all
four coordinates equal to $\pm1$ independently. The program stores
$2U$ as pairs of integers. It checks identity, unitarity, adjoints,
every product and the normalized fourth moment. It also checks the
two-copy average entry by entry on all 16 matrix units. For $E_{kl}$
the two trace inputs are $[k=l]$ and $[F(k)=l]$, using the permutation
of basis indices for $F(k)$. Clearing the denominators avoids any
rounding tolerance. This finite illustration is separate from the
conditional Lean theorem.

## Replay

Use a trusted LF checkout with the pinned toolchain. From the repository
root run

~~~sh
D=experiments/quantum-foundations/werner-separability
python3 -B "$D/binary_example.py"
lake build && lake build Tests
lake env python3 -B "$D/replay.py"
~~~

The [checker](replay.py) validates [digests](binding.json), the frozen
[interfaces](INTERFACES.md) and [compiled dependencies](SeparabilityGraph.lean).
It builds the experimental modules in a fresh directory against trusted
production imports. See the [contract](CONTRACT.md), [independent
reading](decoded.md), [comparison](comparison.md) and [proof map](topology.md).
This experiment makes no change to the production registry.
