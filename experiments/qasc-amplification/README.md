# Amplifying one selected signal sector

The [measured consumer](../qasc-block-error/RetryContract.md) starts a
fresh trial after a failure. Here we keep the state coherent and measure
only at the end. This is an experimental Part IV result in the amplitude
amplification section of the [roadmap](../../docs/quantum-domain-roadmap.md).

Take a known unit input $x$, a unitary $U$ and a chosen subset $S$ of
output coordinates. Let $P$ select those coordinates and put $v=Ux$,
$p=\|Pv\|^2$, $\theta=\arcsin\sqrt p$. A round is

$$
Q=U(2xx^\dagger-I)U^\dagger(I-2P).
$$

The rightmost factor flips the sign of every accepted coordinate.
The rank-one reflection uses the entire input, including the system
vector. A reflection about the subspace of all clean signal inputs
implements a different operation when the system dimension exceeds one.

## Exact evolution, including signs

At round $k$ let $\phi_k=(2k+1)\theta$. The exact success probability
is $\sin^2\phi_k$. The signed identities are

$$
\sin\theta\,P Q^k v = \sin\phi_k\, P v,\qquad
\cos\theta\,(I-P) Q^k v = \cos\phi_k\, (I-P) v .
$$

When the accepted part has positive initial and final weight,
its normalized direction changes only by the sign of $\sin\phi_k$.
The identities use no reciprocals of branch amplitudes. At $p=0$
the accepted part stays zero, and at $p=1$ each round negates the
state. The weight proof treats even the sector where the corresponding
signed identity reduces to $0=0$.

For example, $p=1/4$ gives $\theta=\pi/6$. One round achieves certainty.
Two rounds drop back to $1/4$ with the rejected component now carrying
the opposite sign from the initial one. Extra rounds can reduce success.

## Where the angle comes from

[Conjugation](CoherentStep.lean) moves the reflection from $x$ to $v$.
Write the state as $aPv+b(I-P)v$, initially with $a=b=1$. The overlap
of the sign-flipped state with $v$ is $-pa+(1-p)b$. Reflection about
$v$ therefore sends

$$
(a,b)\longmapsto\big((1-2p)a+2(1-p)b,\ (1-2p)b-2pa\big).
$$

The pair $(a\sin\theta,b\cos\theta)$ has the [angle addition law](RotationAA.lean)
for a step of $2\theta$. Combining this with the [two squared weights](SignalWeight.lean)
proves the exact probabilities and normalization.

## Choosing the number of calls

For **known** $p>0$, choose $k=\lceil\pi/(4\theta)\rceil-1$. This gives

$$
\sin^2\phi_k\ge 1-p,\qquad
2k+1\le 1+\frac{\pi}{2\sqrt p}.
$$

Indeed $4k\theta<\pi\le4(k+1)\theta$, so the last angle is at most
$\theta$ away from $\pi/2$. Also $\sqrt p=\sin\theta\le\theta$.
The [ceiling rule](AngleBudget.lean) gives zero rounds for $p\ge1/2$.
The number of forward calls is $k+1$, and there are $k$ inverse calls,
$k$ selected-sector flips and $k$ line reflections. These counts follow
from the recursion. The Lean inequality bounds the expression $2k+1$.
Elementary gate costs and estimating an unknown angle are outside
this bound. For a unitary preparation $W$ with $W|0\rangle=x$, each
line reflection can use
$W(2|0\rangle\langle0|-I)W^\dagger$, in addition to initial preparation.

## Connection to a clean block

Choose signal label $a$ and unit system input $b$. The existing
[clean sector convention](../qasc-ch9/ExactConsumer.lean) embeds $b$
at indices indexed by $(a,i)$. Use those same indices for $S$.
[CleanAmplification.lean](CleanAmplification.lean) identifies the
initial weight with $\sum_i|\mathrm{cleanOutput}(U,a,b)_i|^2$.
For an approximate encoding this is the actual selected output.
An estimate for an ideal target alone does not supply its exact angle.

## Replay

See the [question](CONTRACT.md), [formal packet](INTERFACES.md),
[blind reconstruction](decoded.md), [comparison](comparison.md) and
[proof map](topology.md). From an LF checkout with the pinned Lean
toolchain and Mathlib imports available, run

~~~sh
lake build QuantumBlockEncoding.ConcreteSemantics
lake env python3 -B experiments/qasc-amplification/replay.py
~~~

The [checker](replay.py) verifies the [bound inputs](binding.json) and
statement text, recompiles the experimental modules in an empty directory
with warnings as errors and checks [compiled references](SignalGraphAA.lean)
and transitive axioms. It relies on the production import built above.
It detects drift in this checkout and provides no external authentication
or course admission.
