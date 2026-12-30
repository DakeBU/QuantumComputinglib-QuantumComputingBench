# Reconstruction of the six statements

I served as the source-blind AI reviewer. I read only `INTERFACES.md` and reconstructed the claims from their signatures. This review does not verify the proofs.

The matrices are complex and square. Dimensions may be zero, although a trace-one input requires positive dimension. A test is an effect $0 \le E \le I$. Write $g(A,B)=\operatorname{Re}\operatorname{tr}(AB)$ and $m(H)=\operatorname{Re}\operatorname{tr}|H|$ for the gain and trace norm. The gap is $m(\rho-\sigma)/2$. For positive semidefinite matrices, a zero product means their ranges are orthogonal.

1. **Zero gain** (`gain_zero_iff`). For positive semidefinite $A,B$, the gain $g(A,B)$ vanishes exactly when $AB=0$. Neither matrix needs to be a test.

2. **Saturation by a given test** (`saturate_iff`). For positive semidefinite $P,N$, a test $E$ attains $g(E,P-N)=\operatorname{tr}P$ exactly when $EP=P$ and $EN=0$. This criterion neither assumes $PN=0$ nor promises a saturating test for every pair.

3. **Trace norm of a difference** (`mass_add_iff`). For positive semidefinite $P,N$, the trace norm of $P-N$ equals the sum of their traces exactly when $PN=0$. No normalization is required.

4. **Perfect discrimination** (`perfect_iff`). Let $\rho,\sigma$ be positive semidefinite with trace one and let $0\le p\le1$. Some test has success $p g(E,\rho)+(1-p)g(I-E,\sigma)=1$ exactly when $p=0$, $p=1$, or $\rho\sigma=0$. At either endpoint one can always guess the certain state, so perfect success implies orthogonality only for an interior prior.

5. **Equality under a positive map** (`positive_equality`). Let $\Phi$ be positive, complex-linear and trace-preserving. For positive semidefinite $P,N$ with $PN=0$, $\Phi$ preserves the trace norm of $P-N$ exactly when $\Phi(P)\Phi(N)=0$. Complete positivity is unnecessary here. Input orthogonality is a hypothesis.

6. **Equality under a channel** (`channel_equality`). For a completely positive, trace-preserving complex-linear map $\Phi$ and Hermitian $\rho,\sigma$, there exist positive semidefinite $P,N$ with $PN=0$ and $\rho-\sigma=P-N$ for which the gap is preserved exactly when $\Phi(P)\Phi(N)=0$. The inputs need no positivity or trace normalization. The product concerns the images of the two parts of the difference. It need not vanish for the original outputs $\Phi(\rho),\Phi(\sigma)$.

The last statement quantifies existentially over the decomposition. It does not assert uniqueness. Both map criteria concern a single difference and give no general guarantee of reversibility.
