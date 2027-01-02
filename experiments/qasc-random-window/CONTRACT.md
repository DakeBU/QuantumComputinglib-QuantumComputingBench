# Amplification with only a lower bound on the initial weight

Original Part IV experiment, frozen 2027-01-02. Reuse the
[coherent round](../qasc-amplification/CONTRACT.md), including the known
unit input, the unitary and its inverse, both reflections and the
chosen coordinate sector. Write $p$ for the actual accepted weight
after the initial forward application. No exact value of $p$ is
supplied to the schedule.

Choose an integer $k$ uniformly from $0$ through $M-1$ and perform
exactly $k$ coherent rounds before measuring. Let $P_M$ be the mean
success probability over this choice. For every positive integer $M$,

1. prove the identity
   $4 M\sin(2\theta)(P_M-1/2)=-\sin(4M\theta)$ where
   $\theta=\arcsin\sqrt{p}$, including both endpoints,
2. prove that the mean of the forward and inverse call count $2k+1$
   is $M$ and each possible count is at most $2M-1$.

Now assume $0<L\le p$ and use $M=\lceil 1/\sqrt{L}\rceil$.

3. Show $0<M<1/\sqrt L+1$ and $1/4\le P_M\le1$ for this schedule alone,
   even for $p$ near or equal to one.
4. Bound the failure factor $(1-P_M)^t$ by $(3/4)^t$ for every natural
   $t$. Interpreting this product assumes fresh independent trials.
5. Apply the lower bound to an arbitrary clean input and selected
   signal label with $L$ bounded by the actual clean output norm squared.

Finite matrix types and indices are structural. The mean and integer
budget are literal definitions. The cost counts only unitary queries.
No sampling circuit, estimate of an unknown lower bound, intermediate
measurement, or separate trial at zero rounds is included.
