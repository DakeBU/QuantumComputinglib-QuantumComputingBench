# A finite estimator that records every run

Original Part IV extension frozen 2027-01-02. Use the
[conditional readout](../qasc-amplified-readout/CONTRACT.md) and
[certified window](../qasc-amplified-output/CONTRACT.md). Fix the same
unitary, normalized input $b$, clean label and operator error bound.
Assume a certificate $\varepsilon<r\le\|Ab\|_2$. Use the same CPTP map
and binary effect for both the ideal state and every observed hit.

In each attempt choose $k$ uniformly in $0,\ldots,M-1$ with
$M=\lceil\alpha/(r-\varepsilon)\rceil$. Let $h_k$ be the squared norm
of the selected branch and let $P$ be its uniform mean. Stop at the first
hit and report its measured bit. A zero-weight branch contributes nothing.
After $N$ misses report **zero**, including when $N=0$. Use fresh
independent attempts, with no dependence on a prior measurement.

1. Prove the joint weight of hitting and reporting one at a fixed $k$
   is $h_k q$, where $q$ is the readout on the normalized unamplified
   clean output. A conditional outcome on a zero-weight branch has no
   operational meaning. Prove the first-hit recurrence gives the one-bit
   probability $\theta=(1-(1-P)^N)q$.
2. For the ideal probability $p$ on the normalized target, prove
   $0\le\theta\le1$ and $|\theta-p|\le\beta=\varepsilon/r+(3/4)^N$.
3. Repeat the entire capped protocol independently $n>0$ times. Use
   the finite Bernoulli count recurrence to show normalization and a
   shifted second moment. For every $\eta>0$, bound the probability that
   the fraction of ones differs from $p$ by **at least** $\beta+\eta$
   between zero and $1/(4n\eta^2)$. Bound the total expected number of
   calls to the unitary or its adjoint by $4nM$.

Do not assume known probabilities, a nonzero amplified output at each
round, or a supplied concentration bound. No postselection across runs.
The same exclusions on preparation and reflection costs apply as in the
window contract. No physical randomness source or circuit synthesis claim.
