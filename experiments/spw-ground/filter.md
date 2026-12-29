# From the trial to an accepted state

Use the [spectral certificate](README.md) for the same mode as the gate
lists. This document distinguishes the **implemented power filter** from
a comparison to a published spectral projector.

## What one block does

In each mode $A=\sum_i c_i D_i$ is a sum of projectors with positive
weights after deleting zero terms. Take $\alpha=\sum_i c_i$ and $d$
terms. For the unshifted Hamiltonian these are the sites, pairs and
fields. The shifted block uses the rotated sites of weight $r_j$ and
the original pairs. In particular $0\le A\le\alpha I$.

[selector.py](selector.py) uses data wires $0,\ldots,n-1$, then $d$
one-hot label wires, a flag and one scratch bit if there is any pair.
All ancillary wires start at zero. Set the first label bit. Given the
remaining weight $L$ at bit $i$, rotate the next zero bit controlled
on $i$ by $2\arcsin\sqrt{(L-c_i)/L}$ about $Y$, then XOR the new
bit back into $i$. This leaves $\sqrt{c_i/\alpha}$ at the old
excitation and passes the positive residual amplitude on to the next.
Each split takes two opposite half rotations interleaved with two CX
gates for the controlled rotation, then the final CX. A word
`("ry", p, sign, target)` encodes $R_y(\text{sign}\arcsin\sqrt p)$,
including for the rotated trial and rotated sites.

For each label toggle the flag on its selected projector's range.
An original site uses CZ on the incident edges then Hadamard on
the center to read $K_j$ as $Z_j$. A rotated site replaces Hadamard
by $R_y(-\theta_j)$. A pair uses the original site basis and also
requires the right neighbor to be zero. That extra test commutes
with the site basis change. A field just tests the data bit. Undo
the basis change after the toggle. Each single predicate uses a
Toffoli controlled by label and data. Each pair computes their
conjunction, uses a negative neighbor control and uncomputes the
conjunction, costing three Toffolis and two X gates.

Undo label preparation. On the selected path the flag-zero block is
$I-D_i$. Projecting **all** ancillas onto zero contracts both label
amplitudes and gives $F=I-A/\alpha$. With a final flag X it gives
$A/\alpha$ instead. The single-site example $w=g=1$ on data zero
has success $3/4$ if checking just the flag, versus $5/8$ for the
true filter. The full unitary need not equal its inverse on unused
multi-excitation labels. `adjoint` reverses the actual list and
negates rotation angles.

## Power filter with finite attempts

Prepare the trial once per attempt. Apply the $F$ circuit, measure
all ancillas and continue only on all zeros, reusing the ancillas.
A failed round discards the system and ends that attempt. After $s$
successful rounds the unnormalized state is $F^s\phi$.
Define $a=1-t/\alpha$ and $c=1-b/\alpha$ with $0\le c<a\le1$.
For $s\ge1$, Jensen's inequality for $(1-x/\alpha)^{2s}$ in the
trial spectral distribution bounds the accepted norm from below
by $a^s$. The excited part has norm at most $\sqrt{1-\beta}\,c^s$.
Use both bounds also at zero rounds with zeroth powers equal to one.

Allow a normalized prepared trial within distance $\tau$ and each
successful map within operator norm $\nu$ of $F$, acting as a single
contraction on the same system with clean ancillary input. For instance,
a sum of per-gate operator errors suffices by telescoping and compression.
This model assumes exact postselection and excludes unchecked hidden
outputs. The unnormalized error is at most $e=\tau+s\nu$ by telescoping
contractions. For $s>0$ use $L_s=a^s-e>0$, or stop if this lower
bound is lost. At $s=0$ use $L_0=1$. Then

$$
p_{\rm success}\ge L_s^2,\qquad
1-|\langle\psi_0|\psi_{\rm accepted}\rangle|^2
\le\left(\frac{\sqrt{1-\beta}\,c^s+e}{L_s}\right)^2 .
$$

[plan](filter_plan.py) rounds the excited norm up at initialization
and each step, and the total norm down at each step, on a
$2^{-\texttt{bits}}$ grid. It returns the first sufficient count up
to `max_steps`. Inconclusive precision or noise budgets receive no
certificate. All weights and tolerances are rational. No dense
Hamiltonian is needed. Computing moments and building one gate list
take $O(n)$ rational operations plus integer square roots. Scanning
$s$ steps takes $O(s)$ further operations. Charge arithmetic on the
actual numerator and denominator lengths, which can grow with the
combined input size and precision.

For success floor $p$ and miss tolerance $\delta$, let
$k=\lceil\log_2(1/\delta)\rceil$. If $1-p\le\delta$ one attempt
suffices. Otherwise for $p\ge1/2$ each failure costs at least
$\lfloor\log_2(1/(1-p))\rfloor$ bits of probability, so divide
$k$ by this number and round up. For smaller $p$ take
$\lceil k/p\rceil$ attempts using $(1-p)^l\le e^{-pl}\le 2^{-pl}$.
Fresh restarts with the same guarantees suffice. Every accepted
branch meets the accuracy target. An exhausted schedule returns no
state. Averaging over successful attempts preserves the population
bound by linearity.

With $B$ positive pairs, one block uses $d+2B$ Toffolis,
$2+2B$ X gates, $6(d-1)$ CX and $4(d-1)$ label rotations.
Add two basis rotations per site or pair (H except on rotated sites)
and twice the incident degree in CZ at each such center. The
Hamiltonian block adds one X. The trial costs $2n-1$ gates. The
schedule multiplies one trial and $s$ blocks by the attempt cap.
Expected gates are at most one full attempt divided by $p$.
`measured_bits` charges every ancilla at every allowed round.
Supply a fresh zero data register per attempt and initialize the
ancillas if needed. Failure handling can discard or reset up to
`qubits` wires per failed attempt. The logical gate cap excludes
reset, measurement, classical branching, angle synthesis and routing.
It assumes unrestricted connectivity. Serial depth in logical gates
is bounded by the gate count.

## A sequence with many interacting sites

For integers $k\ge1$ let $n=k^2$, $w_j=\lambda_j=1$ and
$g_j=4k/(4n-1)$. Then $r_j=(4n+1)/(4n-1)$, so the rotated mode
is available. Despite total field growing as $\sqrt n$, the local
negative-X probability is $1/(4n+1)$. Hence $t<1/4$,
$\Delta>3/4$, $\beta>3/4$ and $\alpha<2n$.

With ideal gates and target infidelity $\epsilon\in(0,1)$ take

$$
s=\left\lceil\frac{\alpha-t}{2\Delta}\log(1/\epsilon)\right\rceil .
$$

Since $c/a=1-\Delta/(\alpha-t)$, the excited bound is at most
$a^s\sqrt\epsilon/2$. Using $\log(1-x)\ge-x/(1-x)$ gives
$a^s\ge e^{-1/3}\epsilon^{1/6}$. Each rounded recurrence loses
at most $(s+1)2^{-\texttt{bits}}$. If this is at most
$e^{-1/3}\epsilon^{2/3}/4$ and the search cap includes $s$, the
rounded denominator is at least $3a^s/4$ and numerator at most
$3a^s\sqrt\epsilon/4$. An earlier successful stop has at least
as large a success floor. This gives
$O(n(1+\log(1/\epsilon)))$ blocks per attempt, $O(n)$ gates per
block, $O(n)$ workspace and $O(\epsilon^{-1/3}(1+\log(1/\delta)))$
attempts for this family. The certificate uses the special trial,
positive interactions and separation test throughout.

## External projector comparison

See Lin Lin and Yu Tong, [Near-optimal ground state preparation](https://doi.org/10.22331/q-2020-12-14-372),
Quantum **4**, 372 (2020), [arXiv:2002.12508v3](https://arxiv.org/abs/2002.12508v3),
Lemma 5 and Section 3, pp. 6–7, especially promises P1/P2 and Theorem 6.

Map their $H$ to $A$ with its exact `hamiltonian=True` block and
$m$ ancillas. Use the same trial and a positive downward dyadic
$\gamma\le\sqrt\beta$. The threshold obeys
$E_0\le\mu-\Delta/2<\mu+\Delta/2\le E_1$.
Their fidelity uses the **unsquared** overlap. To certify population
at least $1-\epsilon$, take overlap loss $u=\epsilon/2$.
`projector_inputs` supplies scaled margin $\Delta/(4\alpha)$ and
sign tolerance $\gamma u$. The published projector uses $m+3$
ancillas and has block error at most $\gamma u/2$. Thus for actual
trial amplitude $z\ge\gamma$, its accepted norm is at least
$z-\gamma u/2$ and the conditional overlap is at least
$(z-\gamma u/2)/(z+\gamma u/2)\ge1-u$. Before amplification,
success is at least $\gamma^2(1-u/2)^2$.

With amplification the paper gives expected query orders
$O(\alpha\log(1/(\gamma u))/(\gamma\Delta))$ for the Hamiltonian
block and $O(1/\gamma)$ for trial preparation, including inverse
access. Use the corresponding gate counts above, allowing constant-factor
overhead for controls and decomposing Toffolis into one- and two-qubit
gates. Add the paper's other gate bound of order $m$ times the Hamiltonian
query estimate. The paper uses $O(n+m)$ qubits. This comparison
instantiates the promises only. The implemented schedule uses
measured powers and fresh attempts. It provides no QSP synthesis,
amplification implementation, Lean proof of the source theorem or
claim to remove generic overlap and gap dependencies.
