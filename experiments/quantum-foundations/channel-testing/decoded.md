# Blind reading of the three statements

AI reviewer `/root/decode35`

SHA-256 of `INTERFACES.md` is `f3019f9b32281abef71b47f4f4018873a30a0cd4204e5bf4411927426fb260b8`.

All dimensions and family sizes are arbitrary natural numbers. Both processes are complex-linear maps from $d \times d$ to $f \times f$ matrices and preserve trace on every matrix.

## The experiment

For a joint matrix $X$ on the input and an $r$-dimensional reference, form $A=(\Phi\otimes\mathrm{id}_r)(X)$ and $B=(\Psi\otimes\mathrm{id}_r)(X)$. Each map acts on the input block at each fixed pair of reference indices. The readout flattens both output indices in system-first, reference-second order.

`Perfect` asks for one joint effect $0\le E\le I$ such that

$$
\tfrac12\operatorname{Re}\operatorname{tr}(EA)
+\tfrac12\operatorname{Re}\operatorname{tr}((I-E)B)=1.
$$

The first outcome guesses $\Phi$. The other guesses $\Psi$. The test need not be projective. `Perfect` alone imposes no state condition on $X$. `Feasible` asks for some positive semidefinite $X$ of trace one passing this test, allowing mixed inputs.

## The equivalences

The first two statements hold for **every** pair of representing families of $f\times d$ matrices, meaning $\Phi(Y)=\sum_{i<m} K_i Y K_i^\dagger$ and $\Psi(Y)=\sum_{j<n} L_j Y L_j^\dagger$ for all $Y$. The common condition is the complex equality

$$
\operatorname{tr}(\rho K_i^\dagger L_j)=0
\qquad\text{for every }i<m,\ j<n.
$$

- **`pure_iff`** For each joint vector $\psi$ with $\sum_{a,k}|\psi_{ak}|^2=1$, its projector $\psi\psi^\dagger$ passes exactly when its input marginal $\rho_{ab}=\sum_k\psi_{ak}\overline{\psi_{bk}}$ satisfies the condition.
- **`dimension_iff`** For each $r$, feasibility is equivalent to existence of a positive semidefinite $d\times d$ matrix $\rho$ of trace one and rank at most $r$ satisfying the condition. This is an existence statement. It does not apply the pure criterion to each mixed input or bound every successful input’s marginal rank.
- **`reference_bound`** Assume both maps are completely positive, meaning each amplification by a finite reference preserves positive semidefiniteness. No representing families are supplied. Success with some finite reference is equivalent to success with reference dimension $d$. This gives a sufficient size whenever success is possible. It neither guarantees success nor asserts that $d$ is minimal.

If $d=0$ or $r=0$, no joint unit vector or trace-one state exists, and the rank-constrained state cannot exist either. Empty families make the pairwise condition vacuous. For $d>0$, an empty representing family or $f=0$ would force a zero map, contradicting trace preservation.
