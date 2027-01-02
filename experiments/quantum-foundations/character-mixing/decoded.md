# Character and mixing

Let \(d\) be a nonnegative integer and \(M_d=M_d(\mathbb C)\). A process
\(\Phi\colon M_d\to M_d\) is complex linear. Its unnormalized Choi matrix
\(J_\Phi\in M_{d^2}\) has entries
\[
(J_\Phi)_{(a,i),(b,j)}=\bigl(\Phi(E_{ij})\bigr)_{ab},
\]
where \(E_{ij}\) is a matrix unit. Write
\(R_\Phi=J_\Phi-d^{-1}I_{d^2}\) and
\(\|A\|_{\mathrm{HS}}^2=\operatorname{tr}(A^*A)\), with \(A^*\) the
conjugate transpose. All traces are ordinary matrix traces. The trace
identities in statements 1, 2, and 4 are equalities in \(\mathbb C\),
with real quantities embedded in \(\mathbb C\).

In statements involving \(U\), let \(G\) be a finite group of order \(n\)
and let \(U\colon G\to M_d\) preserve multiplication and the identity.
Assume \(U(g)^*U(g)=I_d\) for every \(g\). Define the group average and
the real character mass by
\[
T_U(X)=\frac1n\sum_{g\in G}U(g)XU(g)^*,
\qquad
m(U)=\sum_{g\in G}|\operatorname{tr}U(g)|^2.
\]
The orbit condition means that for **every** nonzero \(v\in\mathbb C^d\),
\(\operatorname{span}_{\mathbb C}\{U(g)v\mid g\in G\}=\mathbb C^d\).

1. **Average purity** (`average_purity`). For every \(d\),
   \(\|J_{T_U}\|_{\mathrm{HS}}^2=m(U)/n\).

2. **Centered trace** (`centered_trace`). For \(d>0\), if
   \(\operatorname{tr}\Phi(X)=\operatorname{tr}X\) for every \(X\in M_d\),
   then \(\|R_\Phi\|_{\mathrm{HS}}^2=\|J_\Phi\|_{\mathrm{HS}}^2-1\).
   Complete positivity is unnecessary.

3. **Zero residual** (`zero_residual`). For every \(d\) and every process
   \(\Phi\), \(R_\Phi=0\) if and only if
   \(\Phi(X)=(\operatorname{tr}X/d)I_d\) for all \(X\in M_d\).

4. **Mixing defect** (`mixing_defect`). For \(d>0\),
   \(\|R_{T_U}\|_{\mathrm{HS}}^2=m(U)/n-1\).

5. **Character criterion** (`character_criterion`). For \(d>0\), the
   orbit condition holds if and only if \(m(U)=n\) in \(\mathbb R\).

6. **Strict group bound** (`strict_group_bound`). For \(d>1\), the
   orbit condition implies \(d^2<n\).

At \(d=0\), use Lean's convention \(0^{-1}=0\). The matrices are empty,
both sides of statement 1 vanish, and both conditions in statement 3 hold.
The orbit condition is vacuous in this dimension. At \(d=1\), statements
1–5 apply even to the trivial group, for which \(d^2=n=1\).

## Blind decoding record

An AI assistant reconstructed these statements from `INTERFACES.md`
and the definitions in `TwirlLayout.lean` and `ChannelLayout.lean`.
It did not inspect theorem implementations, Git history, or external sources.

SHA-256 of `INTERFACES.md`

`623d6407f6944d3ab4cf0c48c1eae51856982cb20f5acfb6cc7215e6afaa65f7`
