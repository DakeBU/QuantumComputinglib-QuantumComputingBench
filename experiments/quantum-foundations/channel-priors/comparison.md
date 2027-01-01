# Independent semantic comparison

**Verdict — equivalent.** The reconstruction preserves the source problem
and all four claims. No change to a hypothesis, outcome or equality case
is needed.

The source and formal packet came from `/root`. The decoder was
`/root/decode36` and the comparator was `/root/compare36`. These were
separate AI agents in the same model family. This comparison used the
three inputs below and the earlier definitions linked by the packet.
It did not inspect the new implementation or verify Lean proofs.

| Input | SHA-256 |
|---|---|
| `CONTRACT.md` | `181c717d64d81c563fc1cc9bda16319f339fa1da55bcd6268dd7a2a668bd9fc9` |
| `INTERFACES.md` | `dcd9e4c805cda19f728763e943048dae6042dc1b91ebb290d98cfb2e27682178` |
| `decoded.md` | `17f592595b3e492a8394175adeb5cd1b7de8949673d9757807da70376fb1db53` |

## Domain and conventions

The three Kraus operators agree in sign, order and scale. Their squared
weights are $9/25,16/25,16/25$, with the two transitions acting on
opposite input basis states. The sum of the three $K^\dagger K$ is $I$.
Both hypotheses use the same positive semidefinite, trace-one state,
with a single application on the qubit and an untouched reference.
Flattening the qubit-first indices in both outputs merely changes
coordinates. The two effect inequalities permit every binary test.
Acceptance guesses identity with prior $p$, so the two real trace
terms have exactly the source weights $p$ and $1-p$.

The decoder distinguishes the unrestricted arguments of the score set
from the physical domain $0\le p\le 1$ and positive finite integer $r$.
Dimension zero has no trace-one state and is outside the value claim.
The direct qubit coordinates for the optimizer claim agree with the
joint coordinates at $r=1$ by dropping the sole reference index.
Neither formulation assumes purity or a projective test.

## Cross-check of the four claims

1. **All bare optimizers.** Put $q=1-p$ and $T=Z\rho Z^\dagger$.
   Expanding the Kraus sum gives $25N(\rho)=8\rho+16(I-\rho)+T$.
   Thus the score is

   $$
   q+(p-8q/25)\operatorname{tr}(E\rho)
     -\frac{q}{25}\left(16\operatorname{tr}(E(I-\rho))
                    +\operatorname{tr}(ET)\right).
   $$

   The traces are real and nonnegative, and the first is at most one.
   For positive semidefinite factors a zero trace forces their product
   to vanish, by taking the squared norm of the product of square roots.
   Below $8/33$, including $p=0$, equality requires both $E\rho=0$
   and $E(I-\rho)=0$, hence $E=0$. At $8/33$ the first coefficient
   vanishes, leaving exactly $E(I-\rho)=ET=0$. For $8/33<p<1$ one
   additionally needs $E\rho=\rho$, giving $E=\rho$, $\rho^2=\rho$
   and $\rho T=0$. At $p=1$ only $E\rho=\rho$ remains. Each row also
   suffices by substitution. The decoded table preserves all four
   branches and both directions.

2. **Attained value.** The bound above is
   $q+\max(0,p-8q/25)=\max(q,1-8q/25)$. The zero effect attains the
   first term of the latter maximum. Taking the state and effect to be
   the projector onto $(|0\rangle+|1\rangle)/\sqrt2$ attains the second.
   For every $r\ge2$, use $(|00\rangle+|11\rangle)/\sqrt2$ and its
   projector. Each Kraus image is orthogonal to that vector, so the
   score reaches the probability bound one. This confirms the source
   requirement of a greatest element for every budget.

3. **Peak advantage.** At the same prior, any two greatest scores for
   dimensions one and two give the difference $\min(p,8(1-p)/25)$.
   Its strictly increasing and strictly decreasing branches meet only
   at $p=8/33$, where the gain is $8/33$. It vanishes at both endpoints.
   Existence follows from the value claim, so the comparison is
   substantive for every prior.

4. **Balanced values.** At $p=1/2$ the bare maximum is
   $\max(1/2,1-4/25)=21/25$ and the dimension-two maximum is one.

The decoder spells out the score set and the domain of each theorem.
The source also describes scope and phase invariance. Global phase
cancels in a projector, and no extra resource or complexity claim
appears in the packet or reconstruction. These differences in
presentation do not alter the mathematical task.
