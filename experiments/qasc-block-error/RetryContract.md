# Fresh trials after a failed block measurement

This experiment formalizes the [retry cost](README.md#accepted-and-rejected-probabilities)
for an approximate block. An attempt prepares the original input and
clean signal, applies the same unitary and measures the signal. Stop on
the first acceptance. Each new attempt starts independently from the
original state. One attempt costs one preparation, one unitary call and
one projective test. No gate count or amplification protocol is assumed.

## Contract before replay

Reuse the finite column action and accepted weight of
[the measured block](LeanContract.md). For a normalized input let $p$
be the actual Born weight in the selected sector. Represent the
rejected mass by its finite sum of squared amplitudes $w_i$ outside
that sector. Expanding this sum is bookkeeping. No additional physical
measurement of the system is required.

* For $k$ rejections, sum $\prod_{j=1}^k w_{i_j}$ over **all**
  histories of rejected coordinates, including mixed histories.
  Derive the tail $(1-p)^k$ from conservation and the product rule.
* A first acceptance on trial $k+1$ appends weight $p$. For $p>0$,
  prove that this is a probability law and that its mean is $1/p$.
  For budget $N$ charge $N$ attempts on the unresolved tail and
  compute the unconditional capped mean. At $p=0$ every budget is
  exhausted with probability one. Do not divide by zero.
* Under the approximate consumer's operator error hypothesis and
  $r=\|Ab\|>\epsilon$, bound the mean by
  $\alpha^2/(r-\epsilon)^2$ and certify a tail at any budget.

The hypotheses do not describe recycling the rejected system or the
entire post-measurement state. The same unitary can have different
two-attempt statistics in those protocols. There is no optimality claim.

## What the proofs establish

[FreshRetries.lean](FreshRetries.lean) expands the finite product and
sums the stopping law with convergence evidence. For a cap $N$ the cost
counts each hit and all $N$ attempts on the remaining branch. With
$q=1-p$ this gives

$$
\sum_{k=0}^{N-1}(k+1)q^kp+Nq^N
=\sum_{k=0}^{N-1}q^k
=\frac{1-q^N}{p}\quad (p>0).
$$

The first equality also holds when $p=0$, giving $N$. For $p>0$ the
uncapped first moment follows from the convergent sums of $q^k$ and
$kq^k$. This avoids assigning a finite cost to an unsuccessful process.

[RetryConsumer.lean](RetryConsumer.lean) applies the result to the
actual rejected coordinates of the measured unitary. The lower bound
$L=((r-\epsilon)/\alpha)^2$ under the strict margin gives
$\Pr(T>N)\le (1-L)^N$ and $\mathbb E T\le 1/L$.
It checks the empty history, certain success and distinct failure
histories. With rejected weights $1/9,4/9,0$, two failures have total
weight $25/81$. Keeping only constant histories would give $17/81$.

## A failed branch carries information

[RetryRecycle.lean](RetryRecycle.lean) uses a CNOT with the system as
control and the high signal bit as target. Prepare the signal in zero
and the system in $(3,4)^\top/5$. Accept on signal zero. Failure leaves
the unnormalized system vector $(0,4)^\top/5$. Its squared norm already
includes the probability of reaching that branch.

| Second attempt after rejection | Success by attempt two |
| --- | --- |
| Prepare the original state again | $9/25+(16/25)(9/25)=369/625$ |
| Reset only the signal | $9/25$ |
| Keep both registers | $9/25+16/25=1$ |

The last row always flips the signal back on that branch. Its accepted
system can differ from the desired state. A high probability by itself
does not certify the output of a recycled protocol.

Run the [shared focused check](LeanContract.md#reproduce-the-lean-checks)
to compile all three files alongside the block results. These are
staged consequences of the local operator contract. Formal admission
and independent source review remain separate.
