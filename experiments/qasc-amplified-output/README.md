# An approximate block with a certified success margin

Let $C$ be the selected block of a unitary $U$ and let $b$ be a known
unit vector. Suppose
$$
\|A-\alpha C\|_2\le\epsilon,\qquad
\alpha>0,\qquad \epsilon<r\le\|Ab\|_2.
$$
The initial clean amplitude need not be known. Set
$$
M=\left\lceil\frac{\alpha}{r-\epsilon}\right\rceil .
$$
On each attempt choose $k$ uniformly from $0$ to $M-1$. Start from the
clean input, run [coherent amplification](../qasc-amplification/README.md)
for $k$ rounds and measure the selected signal sector. On failure,
start afresh with an independent draw unless the attempt cap $N$ has
been reached.

The [certified trial](BlockTrial.lean) and [output result](OutputQuality.lean)
give the following guarantees.

* Each attempt succeeds with probability $P\ge1/4$. With independent
  attempts the probability of exhausting the cap without success is at
  most $(3/4)^N$.
* Each possible hit has squared fidelity with the target direction
  at least $1-\epsilon^2/\|Ab\|^2$. Conditional on success at any chosen
  round count, the system lies on the ray of $Cb$.
* Counting one call for each use of $U$ or $U^\dagger$, the mean
  number spent before stopping, including unsuccessful runs, is
  $M(1-(1-P)^N)/P\le 4M$.

## Derivation

By [the approximate block bound](../qasc-block-error/ApproximateConsumer.lean),
$$
\|Cb\|^2\ge L=\left(\frac{r-\epsilon}{\alpha}\right)^2>0.
$$
The [uniform window theorem](../qasc-random-window/README.md) therefore
applies with $\lceil1/\sqrt L\rceil=M$. The probability $P$ averages
the selected-sector weights $\|z_k\|^2$. The same signal
label embeds the input and selects the final coordinates.

After any number of rounds, [the selected column](SignalRay.lean)
is a real multiple of $Cb$. Whenever the column is nonzero, the
multiplier is nonzero, but its sign may change. Squared fidelity
$$
F(x,y)=\frac{|\langle x,y\rangle|^2}{\|x\|^2\|y\|^2}
$$
is invariant under nonzero rescaling of $y$. This carries the
[conditional fidelity estimate](../qasc-block-error/ConditionalConsumer.lean)
for $x=Ab$ and $y=\alpha Cb$ to every possible hit. Amplification does
not undo a directional error already present in the block.

## Why the expected cost has this form

For a given $k$, let $h_k$ be the success probability. The attempt
cost is $2k+1$ regardless of its outcome. If $E_N$ is the expected
cost with at most $N$ attempts left, conditioning first on $k$ gives
$$
E_{N+1}=\frac1M\sum_{k=0}^{M-1}\big(2k+1+(1-h_k)E_N\big)
       = M+(1-P)E_N,\qquad E_0=0.
$$
The continuation is fresh, so its expectation does not depend on
which $k$ failed. The attempt cost and its own success indicator can
be correlated. The [recurrence proof](TrialCost.lean) needs only the
bounds on the mean $P$. It also covers $N=0$.

For example, if $M=2$ and the initial weight is $3/4$, the one-call
option has success $3/4$ while the three-call option always fails.
The mean success is $3/8$ and the two-attempt capped cost is
$2+(5/8)2=13/4$.

The cost excludes input preparation, implementing the line reflection
about the known input, sector flips, measurement, sampling and
obtaining $r$. A certified lower bound close to the error tolerance
can give a large window. No guarantee here covers a zero margin or
recycling the state of a failed measurement.

## Replay

This experimental Part IV packet includes a [contract](CONTRACT.md),
[formal statements](INTERFACES.md), [blind reading](decoded.md),
[comparison](comparison.md) and [proof map](topology.md).
Use the pinned Lean toolchain and Mathlib imports in an LF checkout.

~~~sh
lake build QuantumBlockEncoding.ConcreteSemantics
lake env python3 -B experiments/qasc-amplified-output/replay.py
~~~

The [checker](replay.py) verifies the [input digests](binding.json),
literal statements, [compiled proof references](OutputGraph.lean)
and transitive axioms. The experimental files are recompiled with
warnings as errors in a fresh directory, using the production build
above. This is a drift check, without external authentication or course
admission.
