# A high-confidence estimate of a binary outcome

Keep the [capped estimator](../qasc-capped-estimator/README.md). We
estimate the probability $p$ of one fixed binary effect after a fixed
trace-preserving completely positive map on the normalized state $Ab$.
The input $b$ is a unit vector. For the selected block $B$ of $U$, assume
$\alpha>0$ and $\|A-\alpha B\|_{\mathrm{op}}\le\varepsilon<r\le\|Ab\|_2$.

## Protocol and guarantee

Set $M=\lceil\alpha/(r-\varepsilon)\rceil$. Each attempt uses a fresh
input and a uniform choice of $k$ from $0,\ldots,M-1$ for the coherent
amplification rounds. Stop the run on its first signal hit and record
the outcome of the channel and effect. Record zero after $N$ misses,
including when $N=0$. Keep all runs.

Form $2j+1$ independent groups of $n>0$ independent runs each. Sort
their counts of ones, take the entry at zero-based index $j$ and divide
by $n$. Call the result $\widehat p$. For $\eta>0$ and $n\eta^2\ge 1$,
the [Lean theorem](ReliableEstimate.lean) gives
$$
\Pr\left\{|\widehat p-p|\ge
   \frac{\varepsilon}{r}+\left(\frac34\right)^N+\eta\right\}
   \le \frac12\left(\frac34\right)^j,\qquad
\mathbb E[\text{oracle calls}]\le4(2j+1)nM.
$$
Only queries to $U$ and $U^\dagger$ count. State preparation, reflections,
certifying the margin, random draws, the channel, measurement and classical
sorting are excluded. Independence and the physical interpretation of the
finite recurrences are assumptions.

## Why the confidence improves

Let $u$ be the tail probability for one group at the displayed radius.
The preceding estimator gives $u\le 1/(4n\eta^2)\le 1/4$. Its bias
allowance includes the block error and exhaustion. Repetition keeps both
terms. Let $D$ count groups outside the open interval of acceptable
estimates. If the median fails, its lower or upper side contains at least
$j+1$ failing entries, counting ties. Each group contributes a factor
$3$ on failure and $1$ otherwise. The [finite moment](GroupMoment.lean)
over $t$ groups is therefore $\mathbb E[3^D]=(1+2u)^t$.

The failure indicator is at most $3^D/3^{j+1}$ for $t=2j+1$. Taking
expectations gives $(3/2)^{2j+1}/3^{j+1}=(3/4)^j/2$ as an upper
bound. The [tail proof](MedianTail.lean) works directly with the
sorted list and nonnegative product weights. It also covers $j=0$,
where the original one-group bound is tighter.

## Choosing parameters

As a consequence on paper, for $0<t<1$ and $0<\delta\le 1/2$, take
$$
\eta=t,\quad n=\lceil t^{-2}\rceil,\quad
N=\left\lceil\frac{\log(1/t)}{\log(4/3)}\right\rceil,\quad
j=\left\lceil\frac{\log(1/(2\delta))}{\log(4/3)}\right\rceil.
$$
Then $(3/4)^N\le t$ and $(3/4)^j/2\le\delta$, so failure at radius
$\varepsilon/r+2t$ has probability at most $\delta$. The expected
query bound grows as $O(Mt^{-2}(1+\log(1/\delta)))$. This substitution
can cost more than the one-group prescription at moderate confidence.

## Replay

From a trusted LF checkout with the pinned toolchain, run

~~~sh
lake build && lake build Tests
lake env python3 -B experiments/qasc-reliable-readout/replay.py
~~~

The [checker](replay.py) verifies the [bindings](binding.json) and
literal [interfaces](INTERFACES.md), rebuilds the experimental chain
in a fresh directory against trusted production imports, and checks
[compiled dependencies](RepetitionGraph.lean). See the
[contract](CONTRACT.md), [blind reading](decoded.md), [comparison](comparison.md),
[proof map](topology.md) and [boundary examples](RepetitionChecks.lean).
This experiment is outside the production registry.
