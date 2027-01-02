# Amplifying when the initial success rate is unknown

Suppose a [coherent trial](../qasc-amplification/README.md) starts with
unknown success probability $p$. We know only $0<L\le p$. A number of
rounds tuned to $L$ can overshoot badly. For instance, if $L=1/4$,
one round would be perfect at that weight but has success zero for
$p=3/4$.

Use a fresh, uniform integer $k\in\{0,\ldots,M-1\}$ where
$M=\lceil1/\sqrt L\rceil$. Apply $U$ to the known input, then perform
$k$ coherent rounds and measure the chosen signal sector. This **one
randomized trial succeeds with probability at least $1/4$**. For
$L=1/4$ and $p=3/4$ the two choices give probabilities $3/4$ and zero.
The mean is $3/8$.

## Why the bound also holds near certainty

Let $\theta=\arcsin\sqrt p$. After $k$ rounds the accepted weight is
$\sin^2((2k+1)\theta)$. Average these probabilities, writing the result
as $P_M$. The [finite sum](WindowSums.lean) satisfies

$$
4M\sin(2\theta)(P_M-1/2)=-\sin(4M\theta).
$$

Indeed, each summand in the corresponding unnormalized sum gives the
difference $\sin(4k\theta)-\sin(4(k+1)\theta)$. The identity holds for
both endpoint weights, where it cannot be divided by $\sin(2\theta)$.

If $M\sin(2\theta)\ge1$, the sine on the right is bounded in magnitude
by one, giving the claim. This includes $\theta\le\pi/4$ because
$\sin(2\theta)\ge\sin\theta=\sqrt p\ge\sqrt L$ there.

Suppose instead $\pi/4<\theta<\pi/2$ and $M\sin(2\theta)<1$. Put
$\delta=\pi-2\theta$. Since $\sin\delta\ge 2\delta/\pi$,
$2M\delta\le\pi$. Thus

$$
\sin(4M\theta)=\sin(2M\pi-2M\delta)=-\sin(2M\delta)\le0.
$$

Here the mean is at least $1/2$. At $p=1$ each possible round count
succeeds with certainty. This separate case avoids a zero denominator.
The [angle estimate](WindowBound.lean) and [endpoint proof](WindowMean.lean)
feed the [uniform guarantee](RandomWindow.lean).

## Cost and repetition

The schedule uses $k+1$ calls to $U$ and $k$ to $U^\dagger$, so the
mean call count is exactly $M$ and the maximum is $2M-1$. This counts
neither preparation, reflection and measurement costs nor the classical
work of uniform sampling. The schedule does not use an estimate of $p$.

With fresh independent trials, the chance of no hit after $t$ attempts
is $(1-P_M)^t\le(3/4)^t$. The compiled result bounds the power. Its
probability interpretation requires independent random choices and a
fresh input each time. It does not cover reusing a measured rejection.
A bound for a clean block must refer to the actual clean output.

## Evidence and replay

This is an original Part IV experiment. See the [question](CONTRACT.md),
[formal statements](INTERFACES.md), [blind reading](decoded.md),
[comparison](comparison.md) and [proof dependencies](topology.md).

From an LF checkout with the pinned Lean toolchain and Mathlib imports
available, run these commands at the repository root.

~~~sh
lake build QuantumBlockEncoding.ConcreteSemantics
lake env python3 -B experiments/qasc-random-window/replay.py
~~~

The [checker](replay.py) verifies [digests](binding.json) and literal
statements, rebuilds the experimental chain in a fresh directory with
warnings as errors, then checks the [compiled graph](WindowGraph.lean)
and transitive axioms. Production imports rely on the build above.
A matching digest detects drift relative to this packet. It does not
authenticate the authors or grant course admission.
