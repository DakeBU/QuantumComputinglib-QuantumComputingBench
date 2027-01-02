# Independent reading of AmplifiedOutput

Decoder AI `/root/decode45`

Verified SHA-256 of `INTERFACES.md` is `3ee8a71edd3e6979599e7bd169b6f286d04cc5416f19feb19a48aa042f220ec3`.

## stopped_cost

Take any positive integer $M$ and any real function $h$ on the natural numbers.
Only its uniform mean $p$ over $k=0,\ldots,M-1$ must lie in $[1/4,1]$.
Individual values need not be probabilities. Start with $C_0=0$ and define
$C_{N+1}$ as the mean of $2k+1+(1-h(k))C_N$ over the same window.
For every natural $N$,

$$C_N=M\frac{1-(1-p)^N}{p}\le 4M.$$

For genuine success probabilities and fresh independent trials, this is the
expected number of calls through the first success or the cap of $N$ trials.
At $p=1$ it costs $M$ for every positive cap and zero for a zero cap.

## success_ray

Here and in the next two statements, take a unitary $U$ on a complex space
of dimension $sd$, a signal index $a$ among $s$ choices and a unit system
vector $b$ of dimension $d$. Write $B$ for the block of $U$ with both signal
indices fixed at $a$. Start with $U$ applied to $b$ embedded in sector $a$.
Each round negates that sector, applies $U^*$, reflects about the embedded
input and applies $U$. Let $z_k$ be the unnormalized system vector in sector
$a$ after $k$ rounds, so $z_0=Bb$.

For every natural $k$ with $z_k\ne 0$, there is a nonzero real $c$ such
that $z_k=cBb$. The sign may be negative. If $Bb=0$, no round can have a
nonzero branch.

## output_quality

Also take a complex $d$ by $d$ matrix $A$ and real $\alpha>0$ and $\varepsilon$
with $\|A-\alpha B\|_{2\to2}\le\varepsilon$. Set $x=Ab$ and $y=\alpha Bb$.
Require $\varepsilon<\|x\|_2$ and choose any $k$ with $z_k\ne0$.
For squared normalized overlap
$F(u,v)=|\langle u,v\rangle|^2/(\|u\|_2^2\|v\|_2^2)$,

$$F(x,z_k)=F(x,y),\qquad 1-F(x,z_k)\le\frac{\varepsilon^2}{\|x\|_2^2}.$$

All three vectors are nonzero under these assumptions. Exact encoding
gives fidelity one. The claim excludes a vanishing branch.

## certified_trial

Keep the unitary, input, block approximation and positive scale above.
Supply a real lower bound $r$ satisfying $\varepsilon<r\le\|Ab\|_2$.
Set $M=\lceil\alpha/(r-\varepsilon)\rceil$ and $h(k)=\|z_k\|_2^2$,
including zero branches. Then $M>0$ and its uniform mean success probability
$p$ lies in $[1/4,1]$. For every natural cap $N$ the failure power and the
same stopped cost satisfy

$$(1-p)^N\le(3/4)^N,\qquad C_N=M\frac{1-(1-p)^N}{p}\le4M.$$

At $N=0$ both powers in the inequality equal one and the cost is zero.
The guarantee concerns the mean over the window and allows individual rounds
to fail with certainty.
