# Independent reconstruction of the three matrix propositions

- Actor — `/root/densitydecode25`
- Sole input — `INTERFACES.md` (Formal context v1, Lean 4.33.0)
- SHA-256 of the input bytes — `e51375f9e8811a68fce1ae43857676f8e8da51faef1ded152bd9991f2749baf8`
- Run scope — I interpreted the three displayed signatures using only the definitions and conventions in that file. I did not inspect imported modules, run Lean, or check proofs.

## Objects and predicates

Let \(d\) be any natural number, including zero. Index coordinates by \(I_d=\{0,\ldots,d-1\}\), with \(I_0=\varnothing\). Let \(\rho\) be any complex \(d\times d\) matrix. Matrices act on column vectors in \(\mathbb C^{I_d}\). Define the set of density matrices by

\[
D_d=\left\{A\in\mathbb C^{d\times d}\ \middle|\
 A=A^\dagger,\quad
 (\forall v\in\mathbb C^{I_d})\ v^\dagger A v\in\mathbb R_{\ge 0},
 \quad\sum_{i\in I_d}A_{ii}=1
\right\}.
\]

Here \(\dagger\) denotes conjugate transpose. The quadratic form must take nonnegative real values in \(\mathbb C\). The trace equality is equality in \(\mathbb C\).

Write \(E_d(\rho)\) for the assertion that \(\rho\in D_d\) and that for every \(X,Y\in D_d\) and every \(a,b\in\mathbb R\) with \(a>0,\ b>0,\ a+b=1\),

\[
\rho=aX+bY\quad\Longrightarrow\quad X=\rho .
\]

This is extremality with respect to real convex combinations. The stated conclusion singles out \(X\). Substituting \(X=\rho\) and using \(b>0\) also gives \(Y=\rho\). The endpoints may coincide.

Write \(V_d(\rho)\) for the existence of a column vector \(\psi\in\mathbb C^{I_d}\) such that both

\[
\sum_{i\in I_d}\overline{\psi_i}\psi_i=1
\qquad\text{and}\qquad
(\forall i,j\in I_d)\ \rho_{ij}=\psi_i\overline{\psi_j}.
\]

Thus \(\psi\) has unit norm and \(\rho=\psi\psi^\dagger\) is the orthogonal projection onto its complex span. The dot product is bilinear, so the explicit vector star supplies the conjugation in the norm equation. The outer product conjugates the second factor through that same explicit star. The witness need only exist. Multiplying it by any complex scalar of modulus one leaves the matrix unchanged.

Finally, \(r_d(\rho)=\dim_{\mathbb C}\{\rho v:v\in\mathbb C^{I_d}\}\) is a natural number.

## Reconstructed statements

1. **`extreme_iff_vector`**. For every \(d\in\mathbb N\) and every \(\rho\in\mathbb C^{d\times d}\), \(E_d(\rho)\) holds if and only if \(V_d(\rho)\) holds. There is no hypothesis on \(\rho\). In particular, the implication from a unit vector representation to extremality includes membership in \(D_d\).

2. **`rank_one_iff_vector`**. For every \(d\in\mathbb N\) and every \(\rho\in\mathbb C^{d\times d}\) that is positive semidefinite and has trace one, \(r_d(\rho)=1\) if and only if \(V_d(\rho)\) holds.

3. **`extreme_iff_rank_one`**. For every \(d\in\mathbb N\) and every \(\rho\in\mathbb C^{d\times d}\) that is positive semidefinite and has trace one, \(E_d(\rho)\) holds if and only if \(r_d(\rho)=1\).

## Interpretation and boundary cases

Within \(D_d\), the three statements identify the extreme points with precisely the rank-one density matrices, equivalently the projections obtained from unit vectors. The two statements involving rank take both matrix hypotheses as premises for the entire equivalence. For example, in dimension one the matrix \([2]\) has rank one and trace two. It lies outside \(D_1\) and has no unit vector representation.

- **Dimension zero.** The unique empty matrix is positive semidefinite, has rank zero, and has trace zero. Hence \(D_0\) is empty. The empty vector has squared norm zero. Both sides of the first equivalence are false, and the premises of the other two statements cannot be met.
- **Dimension one.** The set \(D_1\) consists solely of \([1]\). This point is extreme, has complex rank one, and is represented by every scalar vector of modulus one.

All three statements concern finite dimensions. They make no assertion about infinite-dimensional operators or about a unique choice of representing vector.
