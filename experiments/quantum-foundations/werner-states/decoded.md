# Swap and density matrices

This AI-only review translates the five displayed statements using the definitions in the three layouts below. I did not consult contracts, proofs or other reviews, or run Lean. This reading does not certify the proofs or establish agreement with an intended specification.

Work on $\mathbb C^d\otimes\mathbb C^d$. Matrices have complex entries, with each pair of basis indices flattened by `finProdFinEquiv` on both rows and columns. Write $F(e_i\otimes e_j)=e_j\otimes e_i$ for the swap, $I$ for the identity and $A^*$ for conjugate transpose. Traces are unnormalized.

For every natural number $d$, $F^*=F$. For every positive semidefinite $d^2\times d^2$ matrix $X$ of trace one, $\operatorname{tr}(FX)$ equals the complex embedding of some real number in $[-1,1]$. Neither statement assumes $d>1$. In dimension zero the trace-one hypothesis cannot hold.

For the remaining statements assume $d>1$. For arbitrary complex $t,s$, put

$$
W_d(t,s)=\frac{(dt-s)I+(ds-t)F}{d(d^2-1)}.
$$

Then $\operatorname{tr}W_d(t,s)=t$ and $\operatorname{tr}(F W_d(t,s))=s$. The matrix $W_d(1,s)$ is positive semidefinite exactly when $s$ is real and lies in the closed interval $[-1,1]$.

Let $G$ be any finite group and $U$ any identity-preserving multiplicative map into complex $d\times d$ matrices satisfying $U(g)^*U(g)=I_d$ for every $g$. Suppose

$$
\frac{1}{|G|}\sum_{g\in G}|\operatorname{tr} U(g)|^4=2.
$$

For every complex $d^2\times d^2$ matrix $X$, the following conditions are equivalent.

- $X$ is positive semidefinite, has trace one and commutes with $U(g)\otimes U(g)$ for every $g\in G$.
- There is exactly one real $r\in[-1,1]$ with $X=W_d(1,r)$.

The moment hypothesis applies only to this equivalence. The statements make no claim about separability.

## Inputs and SHA-256 digests

```text
f0804cc6662ff31327a63407bfd2194ba87cd47f6bd75020f4aaa95b22b20e37  INTERFACES.md
94c1fbb003b400d56766f9ddd17c1859951934e160def8990d9bd0b3df4df406  ../werner-average/WernerLayout.lean
abc008acccdd72e90541cfbf805aac4c2bd52a76c6a9faa7fba108908f37a9fe  ../two-copy-twirl/DoubleLayout.lean
4d1ba9c3e0ed22483225915f91f28f9bab2e972ee7692b7d0b08b84b39cf3802  ../channels/ChannelLayout.lean
```
