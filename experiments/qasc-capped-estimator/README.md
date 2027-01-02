# Estimating one outcome with a finite retry cap

Suppose the [clean block](../qasc-amplified-output/README.md) $B$ of a
unitary satisfies $\|A-\alpha B\|_{\mathrm{op}}\le\varepsilon$, where
$\alpha>0$. For a unit vector $b$, suppose we know $r$ with
$\varepsilon<r\le\|Ab\|_2$. We want the probability $p$ of one binary
effect after a fixed channel on the normalized target $Ab$.

The [conditional bound](../qasc-amplified-readout/README.md) controls an
observed hit. Here we also count the runs that do not hit.

## Protocol

Set $M=\lceil\alpha/(r-\varepsilon)\rceil$. Choose a natural cap $N$,
a positive sample count $n$ and $\eta>0$.

1. In each attempt choose $k$ uniformly from $0,\dots,M-1$ and start
   with a fresh input. Apply the coherent amplification procedure for
   $k$ rounds and check the selected signal.
2. On the first hit, apply the given channel and measure the effect.
   Record the resulting bit and stop this run even if the bit is zero.
   After $N$ misses, record zero. At $N=0$ the run immediately records zero.
3. Repeat independently and report the fraction of ones across **all**
   $n$ runs. Keep the same channel and effect throughout.

With $\widehat p$ this fraction, the [estimator theorem](CappedEstimate.lean)
gives
$$
\Pr\left\{|\widehat p-p|\ge
\frac{\varepsilon}{r}+\left(\frac34\right)^N+\eta\right\}
\le\frac{1}{4n\eta^2},
\qquad
\mathbb E[\text{calls to }U\text{ or }U^\dagger]\le4nM.
$$
The terms in the radius account for block error, exhausted retries and
sampling, respectively. The statement uses the finite recursions below.
Independence and the physical sampling procedure are modeling assumptions.

## First-hit calculation

Write $h_k$ for the selected branch's squared norm and $P$ for its
uniform mean. The certified window gives $1/4\le P\le1$. Every nonzero
hit is a scalar multiple of $Bb$, so its normalized density is the same.
Write $q$ for the probability of measuring one on this state. At round
$k$ the joint probability of a hit and a one is $h_k q$, including when
$h_k=0$. The [weighted identity](FirstReport.lean) avoids conditioning
on an impossible event.

Let $\theta_N$ be the probability of recording one. The recursion starts
at $\theta_0=0$ and gives
$$
\theta_{N+1}=Pq+(1-P)\theta_N,\qquad
\theta_N=(1-(1-P)^N)q.
$$
Since $0\le q\le1$, the added bias is at most $(1-P)^N$.
The zero-round clean output is nonzero by the strict margin. Applying
the conditional bound there gives $|p-q|\le\varepsilon/r$. Each run
costs at most $4M$ oracle calls in expectation by the existing stopped
cost theorem. The cost model excludes preparation, reflections, the
margin certificate, random number generation, channel and measurement.

## Finite sampling calculation

The [count recurrence](EstimatorLayout.lean) takes expectations by
adding a bit with probabilities $1-\theta$ and $\theta$, where
$\theta=\theta_N$. In particular, if $K$ is the sum of $n$ bits,
$$
\mathbb E[(K-n\theta+a)^2]=n\theta(1-\theta)+a^2.
$$
Induct on $n$ with shifts $a-\theta$ and $a+1-\theta$.
The [moment argument](BernoulliCount.lean) proves normalization and this
identity algebraically. Nonnegative weights require $\theta\in[0,1]$.
The event in the theorem forces $|K-n\theta|\ge n\eta$. Multiply
its indicator by $(n\eta)^2$, bound pointwise by the squared deviation,
then use $\theta(1-\theta)\le1/4$.

For example, to keep the additional radius below or equal to $2t$
with $0<t<1$ and tail probability at most $\delta\in(0,1)$, take
$\eta=t$, $N=\lceil\log(1/t)/\log(4/3)\rceil$ and
$n=\lceil1/(4\delta t^2)\rceil$. These substitutions illustrate the
bound. The block error remains even as the two budgets grow.

## Replay

See the [contract](CONTRACT.md), [interfaces](INTERFACES.md), [blind
reading](decoded.md), [comparison and clarifications](comparison.md),
[proof map](topology.md) and [boundary checks](EstimatorBoundary.lean).
From a trusted LF checkout with the pinned Lean toolchain, run

~~~sh
lake build && lake build Tests
lake env python3 -B experiments/qasc-capped-estimator/replay.py
~~~

The [checker](replay.py) verifies [digests](binding.json), literal
statements and [compiled references](EstimatorGraph.lean), and rebuilds
the experimental chain in an empty directory. These checks assume trusted
prebuilt production imports. The experiment changes no production registry.
