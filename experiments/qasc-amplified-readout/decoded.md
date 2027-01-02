# Amplified readout decoded

This reading covers only the five statements and definitions visible in the four inputs below. I did not inspect proofs, contracts or transitive imports. Paths are relative to `experiments/`.

| Input | SHA-256 |
| --- | --- |
| `qasc-amplified-readout/INTERFACES.md` | `7eb426947b254ab6169488b504656cf982e85ed62ee1327b156d993ffa30c3d6` |
| `qasc-amplified-output/OutputLayout.lean` | `91b0c0d702c5c1c758c536bf30be68049d62edff53aafdc32d09bea9616e22d0` |
| `quantum-foundations/trace-distance/TestLayout.lean` | `2d422aeef6aa6168a18c4c063250e971602e3b6a96a7051850303d02225ec013` |
| `quantum-foundations/channels/ChannelLayout.lean` | `4d1ba9c3e0ed22483225915f91f28f9bab2e972ee7692b7d0b08b84b39cf3802` |

## Pure inputs

For nonzero vectors $x,z\in\mathbb C^d$ with Euclidean norms, write
$$
P_x=xx^*/\|x\|^2,\qquad
F=|\langle x,z\rangle|^2/(\|x\|^2\|z\|^2).
$$
Fidelity here is the squared normalized overlap. Neither vector needs unit norm. Lean's total inverse gives $P_0=0$, outside the state guarantee.

- `ray_state` gives $P_x\succeq0$, $\operatorname{tr}P_x=1$ and $P_x^2=P_x$.
- `ray_overlap` gives $\operatorname{tr}(P_xP_z)=F$ as a complex equality and $P_xP_zP_x=F P_x$.
- `pure_gap` gives $D(P_x,P_z)^2=1-F$, where $D(\rho,\sigma)=\tfrac12\operatorname{Re}\operatorname{tr}|\rho-\sigma|$ uses the operator absolute value.

## Readout

Both bounds use the same arbitrary complex-linear map $\Phi:M_d\to M_f$ on both inputs. It preserves trace on all matrices and preserves positivity when tensored with the identity on any finite reference. Use one common effect $0\preceq E\preceq I_f$. Define $p(v)=\operatorname{Re}\operatorname{tr}(E\Phi(P_v))$. Then `readout_distance` gives $|p(x)-p(z)|^2\le 1-F$.

For `amplified_readout`, take a complex $d\times d$ matrix $A$, unitary $U$ of size $sd$, index $a\in\mathrm{Fin}\ s$, unit vector $b$, and real $\alpha>0,\varepsilon$. With $B$ the supplied signal block projection of $U$ at $a$, require
$$
\|A-\alpha B\|_{2\to2}\le\varepsilon<\|x\|_2,\qquad x=Ab.
$$
This forces $\varepsilon\ge0$ and $x\ne0$. For any natural $k$, let $S=\{\mathrm{productIndex}(a,i):i\in\mathrm{Fin}\ d\}$. Restrict `run U (cleanInput a b) S k` to those coordinates in system index order to obtain $z$. Assuming $z\ne0$, the conclusion is
$$
|p(x)-p(z)|\le\varepsilon/\|x\|_2.
$$
This compares normalized states conditional on the selected branch. It gives no lower bound on branch probability, no choice of $k$ and no cost guarantee. The internal definitions of `run`, `cleanInput` and the signal projection remain opaque here.
