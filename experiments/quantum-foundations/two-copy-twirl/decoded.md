# Blind reading of the two-copy statements

This AI reading uses only `INTERFACES.md` and the definitions in `ChannelLayout.lean`, `TwirlLayout.lean` and `CharacterLayout.lean`. I did not inspect the proofs or the intended contract.

SHA-256 of `INTERFACES.md` is `f8ac84be3a121e4852f2afb4b030079eb16a4571f1123a76fcfba9d0a0f80bcc`.

## Conventions

Let $d$ be a natural number and $M_d$ the complex $d\times d$ matrices. Every statement mentioning $U$ quantifies over every finite group $G$ and every identity-preserving multiplicative map $U:G\to M_d$ satisfying $U(g)^\dagger U(g)=I_d$ for all $g$. The trace is unnormalized. Write

$$
T_U(X)=\frac{1}{|G|}\sum_{g\in G}U(g)XU(g)^\dagger,
\qquad m_k(U)=\frac{1}{|G|}\sum_{g\in G}|\operatorname{tr}U(g)|^k.
$$

Thus `characterMass` is $|G|m_2(U)$ and `fourthMoment` is $m_4(U)$. Each group element gets equal weight, even if several have the same image.

The two systems are ordered first copy, second copy. Both row and column pairs use `finProdFinEquiv` to index $M_{d^2}$. In pair coordinates $(A\otimes A)_{(i,j),(k,l)}=A_{ik}A_{jl}$ and the exchange matrix $S$ sends $e_i\otimes e_j$ to $e_j\otimes e_i$. Write $P=\operatorname{span}_{\mathbb C}\{I_{d^2},S\}$.

## Six propositions

1. **dimension_average.** For every $d$, $m_2(U)$ equals the complex dimension of the image of $T_U:M_d\to M_d$, viewed as a real number.
2. **gap_or_uniform.** For $d>0$, either $T_U(X)=(\operatorname{tr}X/d)I_d$ for every $X\in M_d$, or $m_2(U)\ge 2$. The stated disjunction is inclusive.
3. **pair_representation.** For every $d$, there exists a multiplicative, identity-preserving $V:G\to M_{d^2}$ with $V(g)=U(g)\otimes U(g)$ and $V(g)^\dagger V(g)=I_{d^2}$ for each $g$, and $m_2(V)=m_4(U)$. Both factors use the same $g$.
4. **exchange_commutes.** For every $d$ and every $A\in M_d$, $(A\otimes A)S=S(A\otimes A)$. There is no group or unitarity assumption.
5. **pair_dimension.** For $d>1$, $P$ has complex dimension exactly two, independently of any representation.
6. **fourth_moment_test.** For $d>1$, $m_4(U)\ge 2$. Equality holds if and only if, for every $X\in M_{d^2}$, $X$ commutes with $U(g)\otimes U(g)$ for all $g$ exactly when $X\in P$. If $m_4(U)\ne 2$, then $m_4(U)\ge 3$.

## Boundary cases and interpretation

At $d=0$ only statements 1, 3 and 4 apply. The matrix spaces are zero-dimensional and both moments vanish. At $d=1$, $S=I$, the twirl is uniform and both moments are one. Statements 5 and 6 exclude both dimensions. The trivial group is allowed throughout the group statements.

I found no ambiguous quantifier or normalization. In statement 6 the equality characterizes the entire commutant. The test ranges over all complex matrices, with no positivity or trace restriction.
