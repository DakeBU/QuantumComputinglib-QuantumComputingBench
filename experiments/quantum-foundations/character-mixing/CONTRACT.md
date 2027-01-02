# Testing a finite group average by its character

Experimental Part III contract frozen 2027-01-02. This original extension
uses the [uniform action](../finite-twirl/CONTRACT.md) and the unnormalized
[Choi matrix](../channels/CONTRACT.md), output index first. Use ordinary
complex representations of finite groups, with no faithfulness hypothesis.
The matrix $U_g$ is unitary. Write $T$ for its uniform conjugation average,
$J_\Phi$ for the Choi matrix of a square linear map, $D_\Phi=J_\Phi-I/d$
and $S=\sum_g|\operatorname{tr} U_g|^2$.

* Compute $\operatorname{tr}(J_T^\dagger J_T)=S/|G|$.
* For any trace-preserving map in dimension $d>0$, centering its Choi
  matrix subtracts one from its squared Frobenius norm. For any square
  linear map, $D_\Phi=0$ exactly for $\Phi(X)=\operatorname{tr}(X)I/d$.
* For $d>0$, prove $\operatorname{tr}(D_T^\dagger D_T)=S/|G|-1$ and
  show that every nonzero vector has spanning orbit exactly when $S=|G|$.
* Derive $|G|>d^2$ for such an action when $d>1$.

Zero-dimensional inverses use Lean's total division where allowed.
Neither a decomposition nor a character orthogonality result is assumed.
The scalar equalities concern squared matrix norms, without a claim about
channel discrimination distance, asymptotic rates or projective actions.
