# Can a successful amplified branch change a measurement?

Take a normalized input $b$ and let $x=Ab$. Suppose a unitary gives
a clean block $B$ at the designated signal label, with $\alpha>0$ and
$$
\|A-\alpha B\|_{\mathrm{op}}\le\varepsilon<\|Ab\|_2.
$$
Let $z$ be the **nonzero accepted component** after any number of
the coherent iterations in the [amplification contract](../qasc-amplified-output/CONTRACT.md).
For each nonzero vector use $\rho_x=xx^\dagger/\|x\|_2^2$.
For any common completely positive trace-preserving map $\Phi$ and
output effect $0\le E\le I$, the [readout theorem](MeasuredOutput.lean)
gives
$$
\left|\operatorname{tr}\!\left(E\Phi(\rho_x)\right)
-\operatorname{tr}\!\left(E\Phi(\rho_z)\right)\right|
\le \frac{\varepsilon}{\|Ab\|_2}.
$$
The output dimension can differ from the input dimension. The
[testing convention](../quantum-foundations/trace-distance/README.md)
takes the real part of each trace. These traces are real for states
and effects.

## From geometry to a probability bound

For nonzero $x,z$ put
$$
F=\frac{|\langle x,z\rangle|^2}{\|x\|_2^2\|z\|_2^2},
\qquad P=\rho_x,\quad Q=\rho_z,\quad H=P-Q.
$$

1. The [normalized dyads](RayState.lean) are positive, idempotent and
   trace one. Multiplying them gives $\operatorname{tr}(PQ)=F$ and
   $PQP=FP$. Interchanging the rays gives $QPQ=FQ$.
2. Expanding the difference of these projections gives
   $H^3=(1-F)H$ and $\operatorname{tr}(H^2)=2(1-F)$.
   The [cubic calculation](CubicMass.lean) below yields
   [the pure-state identity](PureGap.lean)
   $D(P,Q)^2=1-F$, with $D(P,Q)=\operatorname{tr}|P-Q|/2$.
3. The binary testing bound and channel contraction give
   $|\Delta p|\le D(\Phi(P),\Phi(Q))\le D(P,Q)$. The existing
   [conditional output estimate](../qasc-amplified-output/OutputQuality.lean)
   gives $1-F\le \varepsilon^2/\|x\|_2^2$. The norm error hypothesis
   implies $\varepsilon\ge0$, so taking square roots gives the claim.

## Why the cubic suffices

For Hermitian $H$ write $c=1-F$. Positivity of $H^2$ forces $c\ge0$
from its trace. At $c=0$, trace zero forces $H^2=0$ and hence $H=0$.
For $c>0$ both $\sqrt c\,|H|$ and $H^2$ are positive semidefinite.
Their squares agree because $H^4=cH^2$. Uniqueness of the positive
square root identifies them. Taking traces yields
$\operatorname{tr}|H|=2\sqrt c$.

The [boundary checks](RayExamples.lean) cover nonzero rescaling,
including arbitrary phase, and orthogonal rays. Their trace distances
are zero and one respectively.

## Scope and replay

The bound concerns normalized states conditional on success. It provides
no bound on the probability of that branch, the cost of obtaining
samples or noise during the coherent iterations. No external reference
is attached to the input. This experimental bridge adds no production
theorem card.

See the [contract](CONTRACT.md), [interfaces](INTERFACES.md),
[blind reading](decoded.md), [comparison](comparison.md) and
[proof map](topology.md). From a trusted LF checkout with the pinned
toolchain and production imports built, run

~~~sh
lake build && lake build Tests
lake env python3 -B experiments/qasc-amplified-readout/replay.py
~~~

The [checker](replay.py) verifies the [digests](binding.json) and
literal statements, recompiles the experimental sources in a fresh
directory and checks the [compiled references](ReadoutGraph.lean).
Local digests alone cannot certify the origin of a checkout or its
prebuilt imports.
