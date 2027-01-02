# Right partial transpose

AI-only independent reading of the four interfaces below. I read no proofs or contract.

Let $d$ be a natural number. Statements 1–6 allow $d=0,1$. All matrices are complex. Local matrices $A,B$ have size $d$ and joint matrices $X,Y$ have size $d^2$. Use the standard product basis flattened by `finProdFinEquiv`. The right partial transpose $R$ exchanges only the second indices, without conjugation,

$$R(X)_{(i,j),(k,l)}=X_{(i,l),(k,j)}.$$

Let $F$ swap the two factors. The unnormalized vector $v=\sum_i |i,i\rangle$ has squared norm $d$. Write PPT for positive semidefiniteness of $R(X)$.

1. For arbitrary local matrices, $R(A\otimes B)=A\otimes B^{\mathsf T}$, with ordinary transpose.
2. Every finite mixture $X=\sum_i w_i A_i\otimes B_i$ is PPT when real weights are nonnegative and sum to one and each local factor is positive semidefinite with trace one.
3. $R(F)=vv^\dagger$, with trace $d$.
4. For arbitrary $X,Y$, the bilinear trace pairing satisfies $\operatorname{tr}(R(X)Y)=\operatorname{tr}(XR(Y))$.
5. For arbitrary $X$, $v^\dagger R(X)v=\operatorname{tr}(FX)$ as complex numbers.
6. If $\operatorname{Re}\operatorname{tr}(FX)<0$, then $R(X)$ fails positive semidefiniteness and $X$ admits no mixture as in 2. This requires no state assumptions on $X$.
7. For $d>1$ and real $-1\le s\le1$, the trace-one Werner matrix
   $$W=\frac{(d-s)I+(ds-1)F}{d(d^2-1)}$$
   has swap trace $s$ and is PPT exactly when $s\ge0$.

These statements require no group or moment hypotheses. They give no general converse to 2 or 6. The imported Werner separability equivalence assumes a finite group with a unitary representation of fourth moment two.

## SHA-256

- INTERFACES.md `69f7879b166a79b67b31174961d26422466c6af134c0964bf43e7a55d24af6ec`
- werner-average/INTERFACES.md `885291dfbd4aff647c39f73df9ccbcf2b009eeca5eb05c3d283301986b3d9ba1`
- two-copy-twirl/INTERFACES.md `f8ac84be3a121e4852f2afb4b030079eb16a4571f1123a76fcfba9d0a0f80bcc`
- werner-separability/INTERFACES.md `2ee3546b2c2f668116c07ff5d874e7baef382b45d0cb29b01530ac11bffb9e62`
