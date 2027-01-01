# Independent check of the qubit example

Reviewer `/root/verify35` (AI). Both inputs are identified by SHA-256.

| Input | SHA-256 |
| --- | --- |
| `EXAMPLE.md` | `427e3ec8520ac600cae4521d8b22e9beed00e362639bc3fe5c23f3a66d270e52` |
| `INTERFACES.md` | `f3019f9b32281abef71b47f4f4018873a30a0cd4204e5bf4411927426fb260b8` |

**Verdict.** All three example claims hold. For joint states, `Perfect` asks
whether an effect $0\le E\le I$ identifies the first channel on acceptance
and the second on rejection with average success one at equal priors.
`Feasible` allows any positive trace-one probe, including a mixed one.
Amplification acts on the system alone. Flattening the pair of indices
just relabels both outputs and the test together.

Write $N$ for the stated noise and $Z=\operatorname{diag}(1,-1)$.
The Kraus operators are $3Z/5,4|0\rangle\langle1|/5,4|1\rangle\langle0|/5$.
Both $\sum K_j^*K_j$ and $\sum K_jK_j^*$ equal $(9I+16I)/25=I$.
Hence $N$ preserves trace by cyclicity and fixes $I$. Each amplified
summand is conjugation by $K_j\otimes I$, proving complete positivity.
The identity has the same properties with sole Kraus operator $I$.

**Threshold and separation.** At $r=0$ the empty matrix has trace zero.
At $r=1$ direct multiplication for any qubit state gives
$N(\rho)=(16I-8\rho+Z\rho Z)/25\ge 8I/25\ge 8\rho/25$
since $0\le\rho\le I$. Thus every effect has success
$[1+\operatorname{tr}(E(\rho-N(\rho)))]/2\le(1+17/25)/2=21/25$.

For every $r\ge2$ use the first two reference coordinates and set
$\psi_\pm=(|00\rangle\pm|11\rangle)/\sqrt2$, with projectors $P_\pm$.
The identity returns $P_+$ on probe $P_+$. The noise returns

$$
\frac9{25}P_-+\frac8{25}
\bigl(|01\rangle\langle01|+|10\rangle\langle10|\bigr).
$$

Every term is orthogonal to $P_+$, so $E=P_+$ succeeds with certainty.
This proves the threshold and supplies the two channels for the existential separation.

**Same marginal.** At $r=2$ take $\psi=\psi_+$ and $X=I_4/4$.
Both probes are positive of trace one and tracing out the reference gives
$I_2/2$ for each. All three scalar overlaps vanish since each $K_j$ is
traceless. Both channels return $X$ on the mixed probe, so every test
has success exactly $1/2$.

I checked the two Kraus sums, the noise formula on all four matrix units
(with $16\operatorname{tr}(X)I$ as the first numerator term), and the
probe calculations at $r=2,3$ using exact rational arithmetic. The argument
above covers every natural $r$ directly. This check uses the definitions
only and does not verify Lean proofs or the general interface theorems.
