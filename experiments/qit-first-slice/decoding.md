# Independent reconstruction

Actor `/root/decode25`

Input `FORMAL_PACKET.md` (Lean 4.33.0)

Input SHA-256 `71f054a3d0454923333ae4714288bc766d9018c8442421043d2fc1615df4f4c3`

I read only the supplied formal context. This run interprets the statements mathematically. It did not inspect proofs or run Lean.

## Common hypotheses and conventions

Both statements quantify over every natural number \(d\) and every function \(\psi:\mathrm{Fin}(d)\to\mathbb C\) satisfying
\[
\sum_{i=0}^{d-1}\overline{\psi_i}\psi_i=1.
\]
The vector type itself imposes no normalization. The dot product is bilinear, so the explicit pointwise star conjugates the first argument exactly once. Writing vectors as columns, the common matrix is \(P=\psi\psi^*\), with \(P_{ij}=\psi_i\overline{\psi_j}\). Here the superscript on a column denotes its conjugate transpose.

## Conclusions

**`pureState_density`** asserts both positive semidefiniteness and unit trace. Indeed \(P_{ij}=\overline{P_{ji}}\), and for every \(x\in\mathbb C^d\),
\[
x^*Px=|\psi^*x|^2\in[0,\infty)\subset\mathbb C.
\]
This is the nonnegative real axis under `ComplexOrder`. Also \(\operatorname{tr}P=\sum_i |\psi_i|^2=1\). Hermiticity and positivity hold even without normalization.

**`pureState_projector`** asserts idempotence under ordinary matrix multiplication. Contracting the inner factors gives \(P^2=\psi(\psi^*\psi)\psi^*=P\). Its displayed conclusion is just this equality. The formula \(Px=\psi(\psi^*x)\) also shows that the image lies in the span of \(\psi\), and \(P\psi=\psi\). Thus the matrix is the rank-one orthogonal projection onto that line. This interpretation uses the construction and normalization beyond abstract idempotence.

## Boundaries

For \(d=0\) the empty sum is zero, so both implications are vacuous. For \(d=1\) every unit vector yields \([1]\). For \(d>1\) the orthogonal complement of \(\psi\) is a nonzero kernel, so positivity need not be strict. Neither interface asserts a converse or uniqueness of the vector. Multiplication by any unit complex phase leaves \(P\) unchanged. The supplied conventions resolve the conjugation, index order and meaning of positivity.
