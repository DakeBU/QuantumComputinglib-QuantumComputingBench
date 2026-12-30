# Independent mathematical decoding

**Actor** `/root/qitdecode26`

**Sole input** `INTERFACES.md` (Formal context v1, Lean 4.33.0)

**Input SHA-256** `49789a109dce6b6f02df8ec6d15c4700d2093b54065ac6ef2ab93339bcb0673a`

**Scope** I read only the supplied interface. This report recovers the meanings of the definition and three declarations in `QITMarginal`. It does not verify proofs, compilation or mathematical provenance.

## Coordinates and conventions

Write \([n]=\{0,\ldots,n-1\}\) for `Fin n`, allowing \(n=0\). Matrices are complex and act on columns. An index \((i,k)\) places the retained factor first and the factor to be traced out second. Trace is the sum of the diagonal entries, without division by the dimension. Rank is the natural number dimension of the complex linear range.

For any index types \(D,R\) with \(R\) equipped with a finite enumeration, and every matrix \(X\) with row and column set \(D\times R\), the definition gives a matrix on \(D\) by
\[
  (\operatorname{Tr}_R X)_{ij}=\sum_{k\in R}X_{(i,k),(j,k)}.
\]
The definition alone requires neither finiteness of \(D\) nor an explicit decidable equality instance for either index type.

For an amplitude function \(\psi:[d]\times[r]\to\mathbb C\), put \(\psi_i=(\psi(i,k))_{k\in[r]}\) and write \(G_\psi=\operatorname{Tr}_{[r]}(\psi\psi^*)\). Pointwise star conjugates the function. The outer product has entries \(\psi(i,k)\overline{\psi(j,\ell)}\), so
\[
  (G_\psi)_{ij}=\sum_{k\in[r]}\psi(i,k)\overline{\psi(j,k)}.
\]
The dot product in the interface is bilinear. With star on the first argument its value is \(\sum_{i,k}|\psi(i,k)|^2\). In particular, this equals \(\operatorname{tr}G_\psi\).

## 1. Characterization by trace tests

For all finite index types \(D,R\), each equipped with decidable equality, for every matrix \(X\) on \(D\times R\) and every matrix \(Y\) on \(D\),
\[
 Y=\operatorname{Tr}_R X
 \quad\Longleftrightarrow\quad
 \forall M\in\mathbb C^{D\times D},\qquad
 \operatorname{tr}\!\left(X(M\otimes I_R)\right)=\operatorname{tr}(YM).
\]
Here \((M\otimes I_R)_{(i,k),(j,\ell)}=M_{ij}\delta_{k\ell}\). The pairing on the right is \(\sum_{i,j}Y_{ij}M_{ji}\), with no adjoint on \(M\). All complex test matrices are allowed. Taking the matrix unit \(M=E_{ji}\) recovers the \(ij\) entry, hence these tests determine \(Y\) uniquely. There are no positivity, Hermiticity or trace restrictions on \(X,Y,M\).

If \(R\) is empty, the partial trace is zero and the tests force \(Y=0\). If \(D\) is empty, the matrix on \(D\) is unique and both traces vanish.

## 2. Existence of a normalized purification

For every \(d,r\in\mathbb N\) and every complex matrix \(\rho\) on \([d]\), assume \(\rho=\rho^*\), \(z^*\rho z\) is real and nonnegative for every complex column \(z\), and \(\operatorname{tr}\rho=1\). The first two conditions express positive semidefiniteness in the specified complex order. Then
\[
 \left(\exists\psi:[d]\times[r]\to\mathbb C,\quad
    \sum_{i,k}|\psi(i,k)|^2=1\ \land\ G_\psi=\rho\right)
 \quad\Longleftrightarrow\quad
 \operatorname{rank}_{\mathbb C}\rho\le r .
\]
The ancilla has the prescribed dimension \(r\). Thus the least dimension admitting such a purification is the rank. The normalization is explicit even though it follows from the marginal and trace hypotheses.

For \(d=0\), no matrix satisfies the trace hypothesis. For \(r=0\) and any admissible \(\rho\), the amplitude has squared norm zero and the nonzero matrix \(\rho\) has positive rank, so both sides are false.

## 3. One ancilla isometry for equal marginals

For every \(d,r,s\in\mathbb N\), every \(\psi:[d]\times[r]\to\mathbb C\) and every \(\phi:[d]\times[s]\to\mathbb C\), assume \(r\le s\) and \(G_\psi=G_\phi\), where the respective sums run over \([r]\) and \([s]\). Then there exists a single complex-linear Euclidean isometry
\[
 V:\mathbb C^r\longrightarrow\mathbb C^s,\qquad
 V\psi_i=\phi_i\quad\text{for every }i\in[d].
\]
The coordinate functions are viewed as Euclidean vectors without changing their entries. Equivalently, \(V^*V=I_r\) and \(\phi(i,\ell)=\sum_k V_{\ell k}\psi(i,k)\). The isometry acts on the entire second space and is common to all first indices. Neither amplitude needs to be normalized or nonzero. No uniqueness or surjectivity is asserted. When \(r=s\), surjectivity follows from finite dimensionality. When \(r<s\), the isometry cannot be onto. The implication gives no conclusion for \(r>s\).

If \(d=0\), the row requirements are vacuous but an isometry must still exist under \(r\le s\). If \(r=0\), equality of the marginal diagonals forces every \(\phi_i\) to vanish, and the unique map from the zero space suffices. If \(s=0\), the dimension inequality also forces \(r=0\). For positive dimensions, a zero marginal likewise forces both amplitudes to vanish.

## Interpretation limits

The supplied conventions resolve the order of the factors, the conjugation in the outer product, the trace pairing and the direction of the isometry. I found no remaining ambiguity in the mathematical statements. The interface supplies neither a choice of witnesses nor an algorithm for constructing them.
