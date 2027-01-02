# Decoding the five declarations in `ChannelTesting`

The SHA-256 digest of [INTERFACES.md](INTERFACES.md) is `f27aca6d99694fd4c26566501b269a29cea3aaaaf9b322ec28d69ecffe92bf00`. This reading uses the packet and its five linked definition files. It interprets the statements without assuming proofs.

## Matrix and channel conventions

All dimension and family-size parameters are natural numbers, including zero unless restricted below. Write \([n]=\{0,\ldots,n-1\}\) for `Fin n`, \(M_n\) for complex square matrices indexed by \([n]\), \(I_n\) for the identity matrix and \(A^\dagger\) for conjugate transpose. The trace is unnormalized. Positive semidefinite matrices are Hermitian with nonnegative quadratic form.

A `Process d f` is a complex-linear map \(\Phi\colon M_d\to M_f\). A `Family d f m` is a list \((K_a)_{a\in[m]}\) of \(f\times d\) complex matrices. A branch with recorded outcome \(t\) acts by \(X\mapsto\sum_a K_{t,a}XK_{t,a}^\dagger\). A single recorded outcome leaves only the sum over alternatives.

For an arbitrary finite reference index type \(R\), amplification applies \(\Phi\) to the system and leaves the reference alone. Explicitly,

\[
  [\operatorname{amplify}(\Phi,X)]_{(u,s),(v,t)}
  = \big[\Phi((X_{(i,s),(j,t)})_{i,j\in[d]})\big]_{u,v},
  \qquad u,v\in[f],\quad s,t\in R.
\]

`CP` requires this output to be positive semidefinite for every such \(R\) and every positive semidefinite \(X\). `TP` means \(\operatorname{Tr}(\Phi(X))=\operatorname{Tr}(X)\) for every \(X\in M_d\). A channel satisfies both conditions.

## The specified disturbance

Let \(E_{ij}\) be the matrix unit with a single 1 at row \(i\), column \(j\). The index set `ErrorIndex d` consists of all ordered triples \((i,j,b)\in[d]^2\times\{\mathrm{false},\mathrm{true}\}\). Define

\[
 D_{ijb}=\begin{cases}
 E_{ii}-E_{jj} & b=\mathrm{true},\\
 E_{ij} & b=\mathrm{false},\ i\ne j,\\
 0 & b=\mathrm{false},\ i=j.
 \end{cases}
 \qquad
 c_d=\big(\sqrt{3(d-1)}\big)^{-1},
 \qquad L_{ijb}=c_dD_{ijb}.
\]

These are `displacement`, `scaleError` and the members of `errors`, respectively. The subtraction inside the square root is real, and the real inverse is embedded into \(\mathbb C\). With Lean's real square root and zero inverse conventions, \(c_0=c_1=0\). Every claim specific to this disturbance assumes \(d\ge2\).

The family has \(2d^2\) entries indexed via the inverse of `Fintype.equivFin`. Both flags give zero for \(i=j\). Both orders of a distinct pair occur even when their diagonal differences differ only by sign. The process `disturbance d` is

\[
 \Delta_d(X)=\sum_{i,j\in[d]}\sum_b L_{ijb}X L_{ijb}^\dagger .
\]

For families \(K,L\) of the same input and output dimensions, `Vanishes K L ρ` means \(\operatorname{Tr}(\rho K_a^\dagger L_b)=0\) for every pair of indices \(a,b\). These are complex equalities.

## The experiment and its attainable scores

`Joint d r` indexes both axes by \([d]\times[r]\). An admissible input \(X\) is any positive semidefinite joint matrix of trace one. The reference has dimension \(r\). The output \(Y_\Phi(X)\) called `readout` is the amplification for \(R=[r]\), with both axes relabeled by `finProdFinEquiv` from \([f]\times[r]\) to \([fr]\). The reference remains available to the measurement.

`IsTest E` requires \(E\) and \(I_{fr}-E\) to be positive semidefinite. The test declares \(\Phi\) on effect \(E\) and \(\Psi\) on the complementary effect. The gain of an effect on a matrix is the real part of the trace of their product. The score `success` at prior \(p\) for \(\Phi\) is

\[
 S_p(X,E)=p\,\operatorname{Re}\operatorname{Tr}(E Y_\Phi(X))
 +(1-p)\,\operatorname{Re}\operatorname{Tr}((I_{fr}-E)Y_\Psi(X)).
\]

- `Perfect Φ Ψ X` means that some test achieves \(S_{1/2}(X,E)=1\).
- `Feasible Φ Ψ r` means that some admissible \(X\) has this property.
- `outcomes Φ Ψ p r` is the set \(\mathcal O_p(\Phi,\Psi,r)\) of all real scores \(S_p(X,E)\) over admissible inputs and tests. Each experiment uses the same input under both hypotheses and one application of the unknown channel.
- `IsGreatest A a` requires \(a\in A\) and \(u\le a\) for every \(u\in A\). Write \(G(A,a)\) for this attained maximum condition.

## The five claims

1. **`disturbance_channel`.** For every \(d\ge2\), \(\Delta_d\colon M_d\to M_d\) is completely positive and trace preserving.

2. **`disturbance_marginal`.** For every \(d\ge2\) and every \(\rho\in M_d\),
   \[
    \left(\operatorname{Tr}\rho=1\ \land      \forall i,j,b,\ \operatorname{Tr}(\rho L_{ijb})=0\right)
      \quad\Longleftrightarrow\quad \rho=I_d/d.
   \]
   The first family in `Vanishes` contains only \(I_d\). The nonzero displacements test the entries \(\rho_{ji}\) for \(i\ne j\) and the differences \(\rho_{ii}-\rho_{jj}\), up to the common scale. The quantifier covers arbitrary complex matrices with no prior positivity, Hermiticity or marginal assumption.

3. **`disturbance_threshold`.** For every \(d\ge2\) and every \(r\ge0\), the identity process \(\mathrm{id}_{M_d}\) and \(\Delta_d\) admit an admissible joint input and test with equal-prior score one if and only if \(r\ge d\). At \(r=0\) the joint space has no trace-one matrix.

4. **`perfect_value`.** For every \(d>0\), natural \(f\), \(r>0\), pair of channels \(\Phi,\Psi\colon M_d\to M_f\) and real \(0\le p\le1\),
   \[
   G(\mathcal O_p(\Phi,\Psi,r),1)
   \quad\Longleftrightarrow\quad
   p=0\ \lor\ p=1\ \lor\ \operatorname{Feasible}(\Phi,\Psi,r).
   \]
   There is no separate positivity hypothesis on \(f\). At either endpoint one may always guess the certain hypothesis. For interior priors the condition on the right uses the equal-prior experiment. This statement alone gives no existence assertion for a maximum below one.

5. **`sharp_reference`.** For every \(d\ge2\), real \(0\le p\le1\) and \(r>0\), there exists a real \(a\) satisfying all three conditions
   \[
   \begin{aligned}
   &G(\mathcal O_p(\mathrm{id}_{M_d},\Delta_d,r),a),\\
   &a=1\quad\Longleftrightarrow\quad p=0\ \lor\ p=1\ \lor\ d\le r,\\
   &a<1\quad\Longleftrightarrow\quad 0<p<1\ \land\ r<d.
   \end{aligned}
   \]
   Thus the same attained optimum obeys both classifications. The claim gives no formula or uniform deficit for the subunit optimum.

## Scope and possible ambiguities

The definitions fix the prior orientation, system order, and meaning of perfection. The particular numbering of the errors does not affect the sums or universal tests. Reference size counts Hilbert-space dimension. The statements impose no purity, Schmidt-rank equality, or projective-measurement requirement. They concern a single use with a joint measurement and make no assertion about repeated or adaptive uses. No further ambiguity affects the five logical statements.
