# Finite quantum channels and the size of the environment

How many Kraus matrices are necessary to implement a given map? In a
dilation, how small can the discarded space be? Both answers are the
rank of the **unnormalized Choi matrix** when the map is a channel.

The experiment starts with an arbitrary complex-linear map
$\Phi:M_d(\mathbb C)\to M_f(\mathbb C)$. No decomposition is supplied.
The [layout](ChannelLayout.lean) puts the output before the reference.
For matrix units $E_{ij}$ and an arbitrary joint input $X$ the entries are

$$
 J_{(u,i),(v,j)}=\Phi(E_{ij})_{uv},
 \qquad [(\Phi\otimes\mathrm{id})(X)]_{(u,p),(v,q)}
   =\Phi\big((X_{(i,p),(j,q)})_{ij}\big)_{uv}.
$$

The second formula fixes the reference coordinates and applies $\Phi$ to
the entire input slice. It agrees with tensoring on products, but the
positivity test includes entangled inputs as well.

## From a single test to all reference spaces

Write $n=\operatorname{rank}J$. The [basis tests](ChannelUnits.lean)
use $\Omega=\sum_i e_i\otimes e_i$. Its outer product maps to $J$, so
positivity with a reference of size $d$ implies $J\succeq 0$.

Suppose $J\succeq0$ and choose any $r\ge n$.
[ChannelFactor.lean](ChannelFactor.lean) constructs $C$ with $r$
columns and $J=CC^\dagger$. If the trace vanishes, positivity forces
$J=0$. Otherwise normalize by the trace, apply the existing
[finite purification criterion](../purification/Purification.lean)
and multiply the columns by the square root of the trace.

Set $(K_a)_{ui}=C_{(u,i),a}$. Then

$$
 \Phi(E_{ij})_{uv}=\sum_a(K_a)_{ui}\overline{(K_a)_{vj}}.
$$

Expanding any input in matrix units proves
$\Phi(X)=\sum_a K_a X K_a^\dagger$. Conversely this representation
forces $J=CC^\dagger$ and hence $n\le r$. For any finite reference, the
slice formula is exactly the [extended instrument](../measurement-instrument/ExtendedInstrument.lean)
with a single outcome and alternatives $K_a\otimes I$. Positivity follows
on the entire joint cone. [ChannelKraus.lean](ChannelKraus.lean)
proves the two directions without assuming that the trace is preserved.

## Trace preservation and the dilation

Stack the matrices as $V_{(u,a),i}=(K_a)_{ui}$. Tracing out the second
factor of $VXV^\dagger$ gives the Kraus sum. Conversely, slicing any
such $V$ recovers a family of exactly that size. The input test for trace
preservation is the output marginal of $J$,

$$
 T_{ij}=\operatorname{Tr}\Phi(E_{ij})
       =\sum_{a,u}(K_a)_{ui}\overline{(K_a)_{uj}}
       =(V^\dagger V)_{ji}.
$$

In particular $T=(V^\dagger V)^{\mathsf T}$, with **ordinary transpose**.
Testing $T=I_d$ removes the transpose and says that $V$ is an isometry.
The basis argument $T=I_d$ iff $\Phi$ preserves trace holds even for
maps that fail positivity.

[ChannelLift.lean](ChannelLift.lean) gives the prescribed-size test

$$
 \exists\,V:\mathbb C^d\to\mathbb C^f\otimes\mathbb C^r,\quad
 V^\dagger V=I_d,\quad \forall X,\quad
 \Phi(X)=\operatorname{Tr}_{\rm env}(VXV^\dagger)
 \quad\Longleftrightarrow\quad
 J\succeq0,\quad T=I_d,\quad n\le r.
$$

[ChannelEquivalences.lean](ChannelEquivalences.lean) also states the
existential and rank-sized versions. [ChannelReference.lean](ChannelReference.lean)
tests a fixed dilation and proves that preserving the other marginal on
all joint matrices is equivalent to trace preservation. For this last
test alone, positivity is unnecessary.

## Three checks on the hypotheses

* Transposition on two-dimensional matrices is positive and trace
  preserving. The Choi quadratic form at $e_0\otimes e_1-e_1\otimes e_0$
  is $-2$. Ordinary positivity cannot replace complete positivity.
* Preparing $I_2/2$ from a scalar input gives Choi rank two. An isometric
  realization exists exactly for $r\ge2$.
* The empty Kraus family represents precisely the zero map. A zero map
  preserves trace only on a zero-dimensional input space.

These [checks](ChannelChecks.lean) concern finite matrices. No circuit
synthesis, complexity or statistical claims follow.

## Scope and reproduction

The [contract](CONTRACT.md) maps the statements to Watrous,
[Chapter 2](https://cs.uwaterloo.ca/~watrous/TQI/TQI.2.pdf), Theorems
2.22 and 2.26 and Corollary 2.27. The zero map, empty spaces and arbitrary
prescribed widths are explicit local extensions. One agent independently
[reconstructed](decoded.md) the [four central interfaces](INTERFACES.md)
without the source. Another [compared](comparison.md) them with the
chapter. A separate static review checked the main proofs and examples.
This is experimental evidence pending admission. It changes neither
production declarations nor benchmark scores.

From the repository root, build the trusted dependencies. Then the
[replay](replay.py) checks the [bindings](binding.json) and signatures,
recompiles five upstream and nine local modules with warnings as errors
in a fresh directory, and verifies the [compiled references](ChannelGraph.lean).
Nine roots reach 51 local declarations including definitions, generated
helpers and 28 public theorems. References in a type alone do not count
as proof dependencies.

~~~sh
lake build Mathlib.Analysis.Matrix.PosDef Mathlib.LinearAlgebra.Matrix.Trace \
  Mathlib.LinearAlgebra.Matrix.Kronecker Mathlib.Analysis.InnerProductSpace.PiL2
lake env python3 -B experiments/quantum-foundations/channels/replay.py
~~~
