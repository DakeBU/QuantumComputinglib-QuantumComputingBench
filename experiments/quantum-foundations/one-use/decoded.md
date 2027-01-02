# One use of a process with a fixed reference

Independent AI decoder `/root/decode37`. The SHA-256 digest of `INTERFACES.md` is `31ca65db7defdfa1d796ede3399aa5f24b6736e630f4ee20517684dbc2a73987`.

## Setting and scores

Let \(d,f,r\) be natural numbers, allowing zero unless restricted below. Write \(F_n=\{0,\ldots,n-1\}\) and \(M_n\) for complex square matrices indexed by \(F_n\). The processes \(\Phi,\Psi\) are complex-linear maps from \(M_d\) to \(M_f\). The input has dimension \(d\), the output has dimension \(f\), and the reference has fixed dimension \(r\). The declared variable \(s\) plays no role.

For a finite index type \(R\), a joint matrix \(X\) has both indices in \(F_d\times R\). Amplifying a process \(T\) leaves the reference alone. Its output entries are
\[
 [A_T(X)]_{(a,\alpha),(b,\beta)}
 = \left[T\!\left((X_{(i,\alpha),(j,\beta)})_{i,j\in F_d}\right)\right]_{a,b},
 \qquad a,b\in F_f,\quad \alpha,\beta\in R.
\]
Complete positivity means \(A_T(X)\succeq0\) for every such \(R\) and every \(X\succeq0\). Trace preservation means \(\operatorname{tr}T(Y)=\operatorname{tr}Y\) for all \(Y\in M_d\).

Take \(R=F_r\) for all strategies. Write \(\rho_T(X)\in M_{fr}\) for the amplified output with both indices flattened by `finProdFinEquiv` from \(F_f\times F_r\) to \(F_{fr}\). An admissible input is any joint \(X\succeq0\) with \(\operatorname{tr}X=1\). A test is any \(E\in M_{fr}\) with \(E\succeq0\) and \(I-E\succeq0\). For real \(p\) define
\[
 S_p(X,E)=p\,\operatorname{Re}\operatorname{tr}(E\rho_\Phi(X))
 +(1-p)\,\operatorname{Re}\operatorname{tr}((I-E)\rho_\Psi(X)).
\]
Thus \(E\) selects \(\Phi\) and its complement selects \(\Psi\). The outcome set \(\mathcal O_r(\Phi,\Psi,p)\subseteq\mathbb R\) consists of exactly these scores over all admissible inputs and tests, using the same input for both processes.

For a complex vector \(v\) indexed by \(F_d\times F_r\), set \(P_v=vv^\dagger\), with entries \(v_x\overline{v_y}\). Write \(m(H)=\operatorname{Re}\operatorname{tr}|H|\), where the matrix absolute value is \((H^\dagger H)^{1/2}\). Define
\[
 Q_p(v)=\frac{1+m\!\left(p\,\rho_\Phi(P_v)-(1-p)\,\rho_\Psi(P_v)\right)}{2}.
\]
This uses the full trace norm inside the numerator. The definition accepts any \(v\). A unit vector satisfies \(v^\dagger v=\sum_x|v_x|^2=1\).

## Three statements

1. **Upper bounds** (`pure_ceiling`). Suppose both processes are completely positive and trace preserving and \(0\le p\le1\), including either endpoint. For every real \(b\),
   \[
   (\forall u\in\mathcal O_r(\Phi,\Psi,p),\ u\le b)
   \quad\Longleftrightarrow\quad
   (\forall v\in\mathbb C^{F_d\times F_r},\ v^\dagger v=1\ \Rightarrow\ Q_p(v)\le b).
   \]
   No positive dimension hypothesis is imposed. If \(d=0\) or \(r=0\), there are neither admissible inputs nor unit vectors, so both conditions hold for every \(b\).

2. **Attained optimum** (`one_use_optimum`). Under the same channel and prior assumptions, additionally assume \(d>0\) and \(r>0\). There is no separate assumption \(f>0\). There exist a unit \(v\) and a test \(E\in M_{fr}\) with \(E^2=E\) such that
   \[
   S_p(P_v,E)=Q_p(v),\qquad
   Q_p(v)\in\mathcal O_r(\Phi,\Psi,p),\qquad
   \forall u\in\mathcal O_r(\Phi,\Psi,p),\ u\le Q_p(v).
   \]
   The same pure input and projective test attain the greatest score. This is an existence statement for a pair at the specified \(r\).

3. **Equality for a finite ensemble** (`ensemble_equality`). Take any processes as defined above, any real \(p,b\), and any single test \(E\in M_{fr}\). Assume \(b\) bounds every score in \(\mathcal O_r(\Phi,\Psi,p)\) from above. For every finite index type \(J\), take real weights \(w_i\ge0\) with \(\sum_{i\in J}w_i=1\) and unit vectors \(v_i\in\mathbb C^{F_d\times F_r}\) for every \(i\in J\), including indices of weight zero. Put \(P_i=v_iv_i^\dagger\) and \(X=\sum_{i\in J}w_iP_i\). Then
   \[
   S_p(X,E)=b
   \quad\Longleftrightarrow\quad
   \forall i\in J,\ w_i>0\ \Rightarrow\ S_p(P_i,E)=b.
   \]
   The test stays fixed throughout. Zero-weight components need not reach \(b\). No orthogonality, idempotence of the test, complete positivity, trace preservation, interval restriction on \(p\), or prior attainment of \(b\) is required.

## Scope of the evidence

This reconstruction uses only the packet and its three linked definition files. They specify the claims and the indexing and normalization conventions. The packet supplies no proof bodies or verification results. It makes no assertion of uniqueness, an algorithm for finding the witnesses, or optimization over reference dimensions. The linked definitions resolve the choice of test outcome and the factor of two in the score. I found no remaining ambiguity in the statements.
