# Mixed measurement outcomes and disturbance

This is a finite-dimensional experiment following the
[coherent branch map](../measurement-coherent/README.md). It addresses
the mixed-state update and the channel obtained by discarding the record.
The calculations below use ordinary complex matrices.
The [staged Lean interface](LeanInstrument.md) proves the update rules
and recovers the pure branch of a unitary signal measurement. The
disturbance results below are separate. There is no formal admission,
graph update or benchmark change.

**Two implementations can agree on every outcome probability and have
different optimality certificates.** For the four effects below, changing
only the states returned on two outcomes improves the worst entanglement
fidelity from $8/19$ to $3/7$. The half diamond distance to the identity
decreases by exactly $1/133$.

## From a coherent tuple to a state update

Work on $H=\mathbb C^d$, $1\le d<\infty$. Use column action, the
conjugate transpose $^\dagger$, and ordinary unnormalized trace. A
density matrix is positive semidefinite with trace one. Take a finite
list of outcomes $i$, each with finitely many alternatives $a$ and
maps $K_{ia}:H\to H$. The complete input-side test is

$$
E_i=\sum_a K_{ia}^\dagger K_{ia},\qquad \sum_i E_i=I.
$$

Allow zero effects. A given positive operator valued measure (POVM)
specifies only the $E_i$. One implementation is the Lüders choice
$K_i=\sqrt{E_i}$, defined by the positive matrix square root.
Different implementations of the same effects form the feasible set
in the [disturbance calculation](disturbance.md).

Regroup the predecessor's finite tuple by its pair index. In the
record-first order the coordinate identification sends $(x_{ia})$
to $\sum_{ia}|i,a\rangle\otimes x_{ia}$. It preserves inner products
by orthonormality of the record basis. If a pair list has unequal
lengths, pad the alternatives with zero maps to a common positive
length. Thus the isometry has action

$$
Vx=\sum_{ia}|i,a\rangle\otimes K_{ia}x,\qquad V^\dagger V=I.
$$

On the matrix unit $|x\rangle\langle y|$, the $(i,a),(j,b)$ block of
the lifted state is $K_{ia}|x\rangle\langle y|K_{jb}^\dagger$.
Linearity gives the same formula with $\rho$ in the middle. Read $i$
in the record basis, dephase between distinct outcomes and trace out
$a$. The result is

$$
\sum_i|i\rangle\langle i|\otimes Y_i,\qquad
Y_i=\sum_a K_{ia}\rho K_{ia}^\dagger .
$$

Each map remains positive after tensoring by any identity since the
extended expression is still a sum of conjugations. The outcome weight
$p_i=\operatorname{Tr}Y_i=\operatorname{Tr}(E_i\rho)$ lies in $[0,1]$,
and the weights sum to one. Return $Y_i/p_i$ only when $p_i>0$. At zero
weight all eigenvalues of $Y_i$ vanish, so conditioning is undefined.
This can happen for a nonzero effect. Tracing the entire record returns
the trace-preserving channel $\Phi(\rho)=\sum_i Y_i$.

There is also a finite existence proof for a unitary dilation. Identify
the clean record subspace with $H$. The images of its orthonormal basis
under $V$ are orthonormal in the same record-system space. Complete
them to a basis to specify the other columns. This argument leaves
the completion, basis routing, finite precision and gate costs open.

## A three-dimensional comparison

For real $t$, in basis order $0,1,2$, take the four Kraus matrices

$$
K_0=\operatorname{diag}(3,0,2)/\sqrt{12},\qquad
K_2=\sqrt{2/3}\operatorname{diag}(0,0,1),\qquad
K_\pm(t)=\frac{(1,\pm t,0)^\top(1,\pm2,0)}
                      {\sqrt{8(1+t^2)}} .
$$

Writing $v_\pm=(1,\pm2,0)^\top$, the last two effects are
$v_\pm v_\pm^\dagger/8$, independent of $t$. Their sum is
$\operatorname{diag}(1/4,1,0)$, completing the other two. At $t=2$
all four operators are positive square roots. On input $|0\rangle$
both implementations put probability $1/8$ on the plus outcome, but
the conditional vector is proportional to $(1,t,0)^\top$.

For a diagonal input with entries $p,q,r$ the entanglement fidelity is

$$
f_t=\tfrac34p^2+pr+r^2+\frac{(p+2tq)^2}{4(1+t^2)} .
$$

For general inputs the two signed traces contribute an additional
$|t\rho_{01}+2\rho_{10}|^2/[4(1+t^2)]$. It is nonnegative and
vanishes on diagonal inputs. The following witnesses therefore need
no reality restriction on competing states.

| $t$ | Minimizing state, diagonal | Minimum fidelity | Half diamond distance |
| ---: | --- | ---: | ---: |
| 2 | $(4,9,6)/19$ | $8/19$ | $11/19$ |
| 3 | $(2,3,2)/7$ | $3/7$ | $4/7$ |

At each witness, let $c_i=\operatorname{Tr}(\rho K_i)$ and
$f=\sum_i|c_i|^2$. Direct substitution gives
$\sum_i\overline{c_i}K_i=fI$. The operators $K_i-c_iI$ represent
$\Phi-f\,\mathrm{id}$ by expansion. Their effects sum to $(1-f)I$.
For either row, this certifies a channel containing an identity
component of weight $f$. The witness purification attains the
corresponding fidelity lower bound and distance upper bound.

Why can no compatible implementation improve on the second row?
At $\rho_*=\operatorname{diag}(2,3,2)/7$, the first two operators
commute with the state and $\rho_*v_\pm$ is proportional to
$(1,\pm3,0)^\top$. Thus $K_i(3)\rho_*$ is positive for every outcome.
All four attain the pointwise trace-norm bound proved in
[the optimization argument](disturbance.md). This rules out even
improvements using multiple hidden alternatives per outcome.

## Exact replay

Run with a recent Node.js runtime. There are no external dependencies.

~~~sh
cd experiments/quantum-foundations/measurement-instrument
node test_instrument.cjs
~~~

[instrument.cjs](instrument.cjs) accepts `analyze(outcomes, D, R)`.
Each outcome is an array of pairs `[w, M]`, representing
$K=\sqrt{w/D}\,M$. Both $w$ and $D$ are positive BigInts. Matrix
entries are BigInts or pairs `[real, imaginary]` of BigInts. Supply
a nonzero positive semidefinite numerator $R$ for the state
$R/\operatorname{Tr}R$. Use an empty list for a zero outcome.

~~~js
const analyze = require("./instrument.cjs");
const P = [[1n, 0n], [0n, 0n]];
const Q = [[0n, 0n], [0n, 1n]];
const I = [[1n, 0n], [0n, 1n]];
const result = analyze([[[1n, P]], [[1n, Q]]], 1n, I);
console.log(result.minimumFidelity, result.halfDiamond); // 1/2 1/2
~~~

Output matrices use a Gaussian integer numerator and a common positive
denominator. Probabilities and certified metrics are reduced fractions.
A null conditional state means zero probability. A null certificate
means the sufficient check did not certify that quantity at this input.
The program checks supplied witnesses. It does not search for them.
Integer sizes can grow rapidly in elimination, so use small matrices.

[The tests](test_instrument.cjs) include singular inputs, zero branches,
complex phases, coarse graining, a nonunital reset, a six-effect qubit
measurement and the two qutrit implementations. The final three loops
compare against independent scalar criteria on 2,025 Hermitian inputs,
255 two-effect measurements and 1,998 qutrit cases. See
[the verification boundary](disturbance.md#verification-boundary) for
the distinction between these finite tests and formal verification.
