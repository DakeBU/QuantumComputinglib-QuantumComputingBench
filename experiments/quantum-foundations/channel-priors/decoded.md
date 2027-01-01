# Independent reading of the channel-priors packet

AI decoder `/root/decode36`
SHA-256 of `INTERFACES.md` `dcd9e4c805cda19f728763e943048dae6042dc1b91ebb290d98cfb2e27682178`

All matrices are complex. A state is positive semidefinite with trace one. A test is an effect \(0\le E\le I\). Let \(Z=\operatorname{diag}(1,-1)\) and \(N(A)=\sum_k K_k A K_k^\dagger\), with Kraus operators \(3Z/5,\ 4|0\rangle\langle1|/5,\ 4|1\rangle\langle0|/5\). The success score is

\[
S_p(A,B,E)=p\,\Re\operatorname{tr}(EA)+(1-p)\,\Re\operatorname{tr}((I-E)B).
\]

Thus \(E\) selects the identity hypothesis, whose prior is \(p\). Define \(b(p)=\max\{1-p,1-(1-p)8/25\}\). For any real \(p\) and natural \(r\), `scores p r` contains exactly the scores obtained with a single joint state \(X\) on qubit and reference of dimension \(r\), and any test of size \(2r\). The two outputs are \(X\) and \((N\otimes\mathrm{id}_r)(X)\), both reindexed from qubit-first pairs by `finProdFinEquiv`. Mixed states and general effects are allowed.

## Claims

The variable prior ranges over \(0\le p\le1\).

- **bare_equality.** For every qubit state \(\rho\) and qubit test \(E\), \(S_p(\rho,N(\rho),E)=b(p)\) holds if and only if the condition in the corresponding row holds.

| Prior | Necessary and sufficient condition |
|---|---|
| \(0\le p<8/33\) | \(E=0\) |
| \(p=8/33\) | \(E(I-\rho)=0\) and \(E(Z\rho Z^\dagger)=0\) |
| \(8/33<p<1\) | \(E=\rho\), \(\rho^2=\rho\) and \(\rho(Z\rho Z^\dagger)=0\) |
| \(p=1\) | \(E\rho=\rho\) |

- **one_use_value.** For every positive natural \(r\), the greatest attainable score is \(b(p)\) for \(r=1\) and \(1\) for every \(r\ge2\). This asserts attainment and an upper bound. The definition allows \(r=0\), which the theorem excludes.
- **peak_advantage.** For any real \(u,v\) that are greatest scores at dimensions \(1,2\), respectively, for the same prior, \(v-u\le8/33\), with equality exactly at \(p=8/33\).
- **balanced_values.** At \(p=1/2\) the greatest scores at dimensions \(1,2\) are respectively \(21/25\) and \(1\).

The boundary cases are separate. At the tie the statement imposes only the two displayed zero products, and at prior one only the action of \(E\) on \(\rho\) is fixed. No ambiguity remains in the stated quantifiers or branch order.
