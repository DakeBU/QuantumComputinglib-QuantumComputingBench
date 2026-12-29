# Preparing the ground state of a perturbed cluster chain

The [ground-state preparation route](../../website/research/state-preparation-wiki.json)
needs a trial circuit, an overlap certificate, energy information and a
filter in the same model. This experiment provides all four on an open
qubit chain. Local fields can make a path graph state a costly starting
point. We also rotate the trial spins to absorb those fields and shift the
Hamiltonian before filtering. Both methods target **the same eigenvector**.
There is no variational optimization or free state oracle.

Run from the repository root with Python 3.11+. Tests also require NumPy.

~~~sh
python -B experiments/spw-ground/examples.py
python -B -m unittest discover -s experiments/spw-ground -v
~~~

From this directory, the following gives the literal gate lists for one
attempt and certified resource caps for the whole schedule.

~~~python
from fractions import Fraction as F
from examples import sample
from filter_plan import plan, projector_inputs

chain = sample(8)
schedule = plan(chain, F(1, 100), F(1, 100), tilted=True)
trial = chain.trial(tilted=True)
step = chain.block(tilted=True)
print(schedule.steps, schedule.attempts, schedule.gate_cap)
print(projector_inputs(chain, F(1, 100), tilted=True))
~~~

Here $w_j=15/16$, $g_j=\lambda_j=1/2$. With exact rotations, the
sufficient power-filter schedules for 1% conditional infidelity and at
most 1% probability of exhausting all attempts are as follows.

| Trial and block | Rounds per attempt | Lower bound on success per attempt | Attempt cap | Logical gate cap |
| --- | ---: | ---: | ---: | ---: |
| Path, original | 64 | $1.10\,10^{-8}$ | 631,001,082 | 14,426,577,737,766 |
| Rotated, shifted | 14 | 0.7008 | 7 | 26,467 |

These are conservative upper budgets, with success floors rounded down.
Their ratio does not measure a speedup. The shifted mean is much smaller
relative to the block scale, so there is much less attenuation to pay
for in our bound. The corresponding 16-site example fails the path
separation test. At 64 sites both tests are inconclusive. No numerical
eigenvalue or measured hardware result is used to select the schedule.

## Model and two trial states

Use little-endian wires $j=0,\ldots,n-1$ with $n\ge1$. Write $C$
for CZ on every path edge and $K_j=C X_j C=Z_{j-1}X_j Z_{j+1}$,
omitting absent neighbors. Set
$P_j=(I-K_j)/2$, $R_j=(I-Z_j)/2$, $Q_j=I-R_j$ and

$$
H=\sum_j (w_jP_j+g_jR_j)+\sum_{j=0}^{n-2}\lambda_j P_j Q_{j+1}.
$$

Give [Chain](selector.py) explicit rational lists `weights, pairs, fields`
of lengths $n,n-1,n$, with $w_j>0$ and $\lambda_j,g_j\ge0$.
Each pair is a projector because its factors commute. The local terms
need not commute with *other* terms, for instance $P_j$ and $R_j$.
The interactions have support on at most three consecutive sites.
Both trials have bond dimension at most two across each path cut:
start with a product, commute gates on either side past the unique
crossing CZ and expand that CZ into two controlled product terms.

Use $r_j=\sqrt{w_j^2+g_j^2}$ and
$E_*=\sum_j(w_j+g_j-r_j)/2$. Dropping the positive pair terms
and conjugating by $C$ gives independent spins with local Hamiltonians
$((w_j+g_j)I-w_j X-g_j Z)/2$. Their lowest total energy is
$E_*$ and their first excitation costs $\min_j r_j$. By the min–max
principle these are lower bounds on the original ground energy and
the excitation cost measured **from $E_*$**, respectively.

We use $A=H-\texttt{shift}\,I$. In each mode, the following inputs to
[the planner](filter_plan.py) satisfy
$0\le \ell\le E_0(A)\le t$ and $E_1(A)\ge b$ with $t$ the trial mean.

### Path trial

Apply Hadamards everywhere and then $C$. The state is annihilated by
all the site and pair projectors. The field terms have the independent
fair-bit law in the computational basis. With zero shift this gives

$$
t=\tfrac12\sum_j g_j,\quad \sigma^2=\tfrac14\sum_j g_j^2,\quad
\ell=\max(0,t-\sum_j g_j^2/(4 w_j)),\quad b=\ell+\min_j w_j.
$$

Indeed $(r_j-w_j)/2=g_j^2/[2(r_j+w_j)]\le g_j^2/(4w_j)$.
Thus the bounds need no irrational arithmetic.

### Rotated trial and shifted block

Set the shift to $E_*$. For these logical rotation words the implementation
requires every $r_j$ to be rational, checked by exact integer square roots.
Set $s_j=w_j/r_j$, $z_j=g_j/r_j$. Rotate each zero about $Y$ with
$\sin\theta_j=s_j,\ \cos\theta_j=z_j$, $0<\theta_j\le\pi/2$,
then apply $C$. The shifted one-body part is
$\sum_j r_j(I-s_jK_j-z_j Z_j)/2$ and kills this trial. Only the
original pair projectors contribute to the mean or to the norm
of $A$ acting on the trial. In the product frame write
$p_j=(1-s_j)/2$, $q_j=(1+z_j)/2$, $a_j=p_jq_{j+1}$. Then

$$
\ell=0,\quad b=\min_j r_j,\quad t=\sum_j\lambda_j a_j,
$$

$$
\sigma^2=\sum_j\lambda_j^2 a_j(1-a_j)
+\frac12\sum_{j=1}^{n-2}\lambda_{j-1}\lambda_j
p_{j-1}q_{j+1}s_j z_j.
$$

Disjoint pairs factor. For consecutive pairs the shared site sees
$Q=(I+Z)/2$ and $P=(I-X)/2$. The symmetrized expectation
$\langle QP+PQ\rangle/2=(1+z_j-s_j)/4$ exceeds $q_jp_j$ by
$s_jz_j/4$. Both orderings enter the variance. Dropping this term
can overstate the overlap.

### Common spectral certificate

Require $t<b$. Then the ground state is unique, the gap is at least
$\Delta=b-t$, and $\mu=(t+b)/2$ separates the first two eigenvalues
with margin $\Delta/2$. The trial ground **population** satisfies

$$
|\langle\psi_0|\phi\rangle|^2\ge
\beta=\max\left\{\frac{b-t}{b-\ell},
                     \frac{(b-t)^2}{(b-t)^2+\sigma^2}\right\}.
$$

The first bound uses the average of the lower spectral bounds.
For the second, let $Y$ denote measured energy minus $t$ and
$c=\sigma^2/\Delta$. On the excited event $(Y+c)^2\ge(\Delta+c)^2$,
while its unconditional expectation is $\sigma^2+c^2$. Subtract
the resulting upper bound on excited weight from one. Failure of
this separation test gives no conclusion on the actual spectral gap.

[The filter and circuit ledger](filter.md) gives the accepted action,
measurement rule, retry bound, scalable sequence and comparison with
a published projector algorithm. These are experimental derivations and
finite tests. No Lean theorem, hardware execution or general guarantee
for strongly correlated systems is claimed.
