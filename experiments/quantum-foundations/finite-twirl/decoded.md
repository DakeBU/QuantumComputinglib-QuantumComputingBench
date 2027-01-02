# Blind reading of the finite twirl statements

Decoded by AI `/root/decode42` from `INTERFACES.md` and the linked definitions.

Packet SHA-256 `7293bb5514e027f5b3d783958a53cb8a3d56b77feb838594a2fd70432f198049`

## Conventions

Let $d$ be a natural number and $M_d$ the complex $d$ by $d$ matrices. A process is a complex-linear map $M_d \to M_d$. Every matrix identity below holds for all $X \in M_d$, including inputs that are neither positive nor normalized. A Kraus family of length $r$ represents $\Phi$ if

$$
\Phi(X)=\sum_{a=0}^{r-1} K_a X K_a^\dagger, \qquad K_a \in M_d.
$$

Here $\dagger$ denotes conjugate transpose. The family may contain zero or repeated matrices. An empty family gives the zero map.

For a finite group $G$ and a homomorphism $U$ with $U(e)=I_d$ and $U(gh)=U(g)U(h)$, define

$$
T(X)=\frac{1}{|G|}\sum_{g\in G} U(g) X U(g)^\dagger.
$$

Every result about $T$ assumes $U(g)^\dagger U(g)=I_d$ for all $g$. The orbit condition means that **every** nonzero $v \in \mathbb C^d$ satisfies $\operatorname{span}_{\mathbb C}\{U(g)v \mid g\in G\}=\mathbb C^d$. A process is uniform if $\Phi(X)=(\operatorname{tr}(X)/d)I_d$.

## Conclusions

1. **Channel.** $T$ is completely positive and trace preserving. For every finite index set $R$, applying $T$ to the matrix indices while leaving the $R$ indices unchanged preserves positive semidefiniteness. Also $\operatorname{tr}(T(X))=\operatorname{tr}(X)$. There exists a Kraus family of length exactly $|G|$ representing $T$.
2. **Projection.** $T(T(X))=T(X)$. Moreover, $T(X)=X$ if and only if $U(g)X=XU(g)$ for every $g\in G$.
3. **Orbit criterion.** For $d>0$, $T$ is uniform if and only if the orbit condition holds.
4. **Kraus lengths.** For $d>0$, any uniform process $\Phi$ and any natural number $r$, a representing family of length exactly $r$ exists if and only if $r\ge d^2$. This statement requires no group representation.
5. **Group order.** For $d>0$, the orbit condition implies $|G|\ge d^2$.

The channel and projection statements include $d=0$, where the orbit condition is vacuous. The last three statements require positive dimension. In particular, at $d=1$ the minimum Kraus length for a uniform process is one.
