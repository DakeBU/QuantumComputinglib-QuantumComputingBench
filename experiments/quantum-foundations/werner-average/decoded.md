# Finite Werner average

## Scope

An AI reader independently decoded the six declarations in `INTERFACES.md`, consulting only the two layout files below for definitions. This reading covers the statements. It does not verify proofs or compare against an intended contract.

| Input | SHA-256 |
| --- | --- |
| `INTERFACES.md` | `885291dfbd4aff647c39f73df9ccbcf2b009eeca5eb05c3d283301986b3d9ba1` |
| `../two-copy-twirl/DoubleLayout.lean` | `abc008acccdd72e90541cfbf805aac4c2bd52a76c6a9faa7fba108908f37a9fe` |
| `../channels/ChannelLayout.lean` | `4d1ba9c3e0ed22483225915f91f28f9bab2e972ee7692b7d0b08b84b39cf3802` |

## Conventions

Let $d$ be any natural number, including zero unless restricted below. Write $M_n$ for the complex $n\times n$ matrices, $\operatorname{tr}$ for ordinary unnormalized trace and $\dagger$ for conjugate transpose. Both indices of $A\otimes B\in M_{d^2}$ use the same product ordering (`finProdFinEquiv`), so entry $((i,j),(k,\ell))$ is $A_{ik}B_{j\ell}$. Let $I=I_{d^2}$ and let $F$ swap the two factors, sending $e_i\otimes e_j$ to $e_j\otimes e_i$.

In statements 4–6, take any finite group $G$ and any identity-preserving multiplicative map $U\colon G\to M_d$ satisfying $U(g)^\dagger U(g)=I_d$ for every $g$. Set $V_g=U(g)\otimes U(g)$ and define

$$
T_U(X)=\frac{1}{|G|}\sum_{g\in G}V_g X V_g^\dagger,\qquad
m_4(U)=\frac{1}{|G|}\sum_{g\in G}|\operatorname{tr} U(g)|^4\in\mathbb R.
$$

For $d>1$ and $t,s\in\mathbb C$, write

$$
W_d(t,s)=\frac{dt-s}{d(d^2-1)}I+\frac{ds-t}{d(d^2-1)}F.
$$

## Statements

1. **Swap laws** (`exchange_laws`). For every $d$, $F^2=I$ and $\operatorname{tr}F=d$.
2. **Product traces** (`product_readout`). For every $A,B\in M_d$, $\operatorname{tr}(A\otimes B)=\operatorname{tr}(A)\operatorname{tr}(B)$ and $\operatorname{tr}(F(A\otimes B))=\operatorname{tr}(AB)$.
3. **Reconstruction** (`reconstruct`). If $d>1$, then for every $Y\in M_{d^2}$, membership in $\operatorname{span}_{\mathbb C}\{I,F\}$ is equivalent to $Y=W_d(\operatorname{tr}Y,\operatorname{tr}(FY))$.
4. **Invariants** (`pair_invariants`). For every $d$ and every $X\in M_{d^2}$, $\operatorname{tr}(T_U(X))=\operatorname{tr}X$ and $\operatorname{tr}(F T_U(X))=\operatorname{tr}(FX)$, with no fourth moment hypothesis.
5. **Fourth moment test** (`werner_test`). If $d>1$, then $m_4(U)=2$ if and only if $T_U(X)=W_d(\operatorname{tr}X,\operatorname{tr}(FX))$ holds for **every** $X\in M_{d^2}$.
6. **Product average** (`product_average`). If $d>1$ and $m_4(U)=2$, then for every $A,B\in M_d$, $T_U(A\otimes B)=W_d(\operatorname{tr}(A)\operatorname{tr}(B),\operatorname{tr}(AB))$.

All input matrices are arbitrary. No positivity, Hermiticity or trace normalization is assumed. The formulas using $W_d$ make no claim at $d=0,1$. The test concerns an exact uniform finite group average and gives no approximation bound or comparison with a Haar integral.
