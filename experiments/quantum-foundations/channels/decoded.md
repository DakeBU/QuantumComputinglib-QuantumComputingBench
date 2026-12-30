# Independent reading of the declaration packet

Agent **decode29**. I read only the supplied `INTERFACES.md` and computed its SHA-256 digest
`ac3f5127ba80990f3ffc3455ed920474ac57defe41c522d45da037546e87dd29`.
This reconstructs statements from the declarations and the accompanying conventions. I did not inspect imports, proofs, or other sources, or verify compilation.

## Scope and conventions

Take arbitrary natural numbers \(d,f\) and any complex-linear map \(\Phi:M_d(\mathbb C)\to M_f(\mathbb C)\). Where present, \(r\) is any prescribed natural number. Zero sizes are allowed. All matrices act on columns. Write \(E_{ij}\) for the input matrix unit with its 1 in row \(i\), column \(j\). The Choi matrix \(J\) and its output marginal \(T\) have entries
\[
J_{(u,i),(v,j)}=[\Phi(E_{ij})]_{uv},\qquad
T_{ij}=\sum_{u=0}^{f-1}J_{(u,i),(u,j)}=\operatorname{Tr}\Phi(E_{ij}).
\]
The output index comes first. Both row and column pairs must be swapped before tracing the right factor to get \(T\). There is no transpose of the matrix unit and no normalization by dimension. All occurrences of \(1\) in matrix equalities below mean the input identity \(I_d\).

CP means that for **every** finite reference type \(R\) and every positive semidefinite \(X\) indexed by \(\mathrm{Fin}(d)\times R\), the output \(Y\) is positive semidefinite, where
\[
Y_{(u,s),(v,t)}=[\Phi(X^{st})]_{uv},\qquad X^{st}_{ij}=X_{(i,s),(j,t)}.
\]
Thus \(\Phi\) acts on the first factor and leaves the reference indices in order. TP means ordinary trace equality for every input matrix. All representation and realization equalities also hold for every input matrix, including non-Hermitian ones.

## Four equivalences

1. **cp_iff**. \(\Phi\) is CP exactly when \(J\succeq 0\).
2. **kraus_iff**. There exist \(r\) matrices \(K_a\in\mathbb C^{f\times d}\) with \(\Phi(X)=\sum_{a<r}K_a X K_a^\dagger\) for all \(X\) exactly when \(\Phi\) is CP and \(\operatorname{rank}_{\mathbb C}J\le r\). The single branch sums every alternative. No trace condition or independence is required.
3. **tp_iff**. \(\Phi\) is TP exactly when \(T=I_d\), without any positivity assumption.
4. **channel_iff**. There exists \(V:\mathbb C^d\to\mathbb C^f\otimes\mathbb C^r\) with \(V^\dagger V=I_d\) and \([\Phi(X)]_{uv}=\sum_{a<r}(VXV^\dagger)_{(u,a),(v,a)}\) for all \(X\) exactly when \(J\succeq0\), \(T=I_d\), and \(\operatorname{rank}_{\mathbb C}J\le r\) all hold. The right factor traced here is the environment. Only an isometry is required.

For the orientation check, setting \(V_{(u,a),i}=(K_a)_{ui}\) gives \(J_{(u,i),(v,j)}=\sum_a(K_a)_{ui}\overline{(K_a)_{vj}}\) and \(T=(\sum_a K_a^\dagger K_a)^{\mathsf T}\). This ordinary transpose disappears in the identity test. The rank bound allows zero padding, so \(r\) need not be minimal. At \(r=0\) the empty sum gives only the zero map, and an isometric realization then requires \(d=0\).
