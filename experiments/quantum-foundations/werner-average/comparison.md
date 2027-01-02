# Finite Werner average — statement comparison

**No discrepancies found.** All six decoded statements match the Lean interfaces and the frozen contract.

An independent AI reviewer compared the three files below and checked the definitions in `../two-copy-twirl/DoubleLayout.lean` and `../channels/ChannelLayout.lean`. The layout hashes match those recorded in `decoded.md`. This review covers statements only. The reviewer did not inspect proof bodies or run Lean.

| Input | SHA-256 |
| --- | --- |
| `CONTRACT.md` | `0834814c88080367db4074a07ca27f8da352f3b6e9aad3260876f3da18b4eafd` |
| `INTERFACES.md` | `885291dfbd4aff647c39f73df9ccbcf2b009eeca5eb05c3d283301986b3d9ba1` |
| `decoded.md` | `3bdf9c289edbc9aa38de47241898a157d997da7e7bf3e048b134333b93327915` |

## Checks

The ordered pair indexing agrees for the input, swap and action. The finite group acts through a unital multiplicative map with $U(g)^\dagger U(g)=I_d$. Both factors of $V_g=U(g)\otimes U(g)$ use the same unconjugated matrix. The decoded $T_U$ is the contract's $P$. Both the conjugation sum and the sum of $|\operatorname{tr} U(g)|^4$ are divided by $|G|$. Traces are unnormalized.

| Declaration | Agreement with the contract |
| --- | --- |
| `exchange_laws` | $F^2=I$ and $\operatorname{tr}F=d$ for all $d$. |
| `product_readout` | Arbitrary complex $A,B$ give $\operatorname{tr}A\operatorname{tr}B$ and $\operatorname{tr}(AB)$ in that order. |
| `reconstruct` | For $d>1$, membership in the complex span of $I,F$ is equivalent to reconstruction. The coefficients of $I,F$ have numerators $dt-s,ds-t$ respectively and common denominator $d(d^2-1)$. |
| `pair_invariants` | Both traces are preserved for every $X$ and every $d$, without a moment condition. |
| `werner_test` | For $d>1$, the moment equals two if and only if the reconstruction formula holds for every $X$ on the pair. |
| `product_average` | Under $d>1$ and moment two, the two product traces enter $W_d$ in the same order as above. |

The unrestricted statements include $d=0,1$. The denominator vanishes there, and no reconstruction result is claimed in either dimension. No fixed-space, orbit or trace identities are assumed. Inputs need no positivity, Hermiticity or trace normalization. The result concerns an exact finite average and makes no claim about Haar integration, approximation or implementation.
