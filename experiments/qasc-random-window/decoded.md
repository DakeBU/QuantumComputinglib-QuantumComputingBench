# Independent reading of the random window

AI decoder `/root/decode44`

Packet `INTERFACES.md`

SHA-256 `20ba06865430900b02959ad8ce5276c078d58f1b0f4b34f4ea1cb2c8d8930c62`

## Setup

For a finite complex column, the weight on a coordinate set is the sum of squared moduli there. Start with the column \(Ux\) at round zero. Each further round negates the coordinates in \(S\), applies \(U^*\), reflects about \(x\) by sending \(v\) to \(2\langle x,v\rangle x-v\), then applies \(U\).

For a natural window length \(M\), `mean` sums real values over integers \(0\le k<M\) and divides by \(M\). The quantity \(C_M\) called `chance` is the mean weight on \(S\) after those round counts. When \(M>0\), this amounts to choosing the round count uniformly. The budget for real \(L\) is the natural ceiling of \(1/\sqrt L\).

## Claims

For `window_identity`, `guaranteed` and `repeated`, take any finite square complex unitary \(U\), any column \(x\) of total weight one and any subset \(S\) of the coordinates. Write \(p\) for the weight of \(Ux\) on \(S\) and \(\theta=\arcsin\sqrt p\).

- **Window identity.** Every positive natural \(M\) satisfies
  \[
  4M\sin(2\theta)(C_M-1/2)=-\sin(4M\theta).
  \]
- **Window cost.** For every positive natural \(M\), the real mean of \(2k+1\) is exactly \(M\). For each natural \(k<M\), the integer cost \(2k+1\) is at most \(2M-1\), attained at the last index. This arithmetic claim has no hypotheses about the column or matrix.
- **Guarantee.** Given any real lower bound \(0<L\le p\), the budget \(M=\lceil 1/\sqrt L\rceil\) is positive, satisfies \(M<1/\sqrt L+1\), and gives \(1/4\le C_M\le 1\). The lower bound concerns the average over the window.
- **Repetition.** Under the same lower bound and budget, \((1-C_M)^t\le(3/4)^t\) for every natural \(t\). For independent trials with that same success probability, the left side gives the probability that all trials fail. The statement itself is a power inequality.
- **Clean input.** Take a unitary of dimension \(sd\), a fixed auxiliary index \(a\) among \(s\) choices, and a complex system column \(b\) of length \(d\) with squared moduli summing to one. Prepare the clean input at \(a\) with system column \(b\). Mark all product coordinates pairing \(a\) with a system index. If \(L>0\) is at most the sum of squared moduli of the clean output, the budget computed from \(L\) gives mean marked weight at least \(1/4\).

## Boundaries

The identity uses no division by \(\sin(2\theta)\). At \(p=0\) and \(p=1\) it reduces to \(0=0\), while the coherent action gives \(C_M=0\) and \(C_M=1\), respectively, for positive windows. These cases include empty and full marked sets. A positive lower bound excludes zero initial weight and permits unit weight. In particular \(L=1\) forces \(p=1\) and budget one. Any one-term window uses round zero alone and costs one. At \(t=0\) both powers equal one.

Under Lean's total arithmetic, a zero-length mean is zero and a nonpositive \(L\) yields budget zero. The identity and cost require positive length, and both guarantees and the repetition bound require positive \(L\). Normalization excludes a zero-dimensional input, and choosing \(a\) requires a nonempty auxiliary index set.
