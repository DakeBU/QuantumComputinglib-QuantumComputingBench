# Comparison of the four fixed statements

Agent **compare29** compared the packet and independent decoding with
`CONTRACT.md` and John Watrous, [The Theory of Quantum Information, chapter 2](https://cs.uwaterloo.ca/~watrous/TQI/TQI.2.pdf),
printed pp. 82–84 and 87–89. The decoding matches all four declarations.
Their scope agrees with the corresponding parts of the contract.

| Input | SHA-256 |
| --- | --- |
| `INTERFACES.md` | `ac3f5127ba80990f3ffc3455ed920474ac57defe41c522d45da037546e87dd29` |
| `decoded.md` | `dc6c3bf912023aeffdee82f0a977d93d19b85f5fbc959392d491c1a332248ad9` |

## Equations and quantifiers

* **cp_iff** matches Theorem 2.22(1,3). The complex-linear map acts on
  all matrices. Fixing reference indices \(s,t\) gives the slice
  \(X_{(i,s),(j,t)}\), so a product \(A\otimes B\) gives
  \(\Phi(A)\otimes B\). CP tests arbitrary joint positive inputs for every
  finite reference. Applying this action to the outer product of
  \(\sum_i e_i\otimes e_i\) gives \(J_{(u,i),(v,j)}=\Phi(E_{ij})_{uv}\)
  as in (2.89)–(2.90), without normalization or index reversal.
* **kraus_iff** refines Theorem 2.22(4,5). All alternatives contribute
  to one sum. With \(C_{(u,i),a}=(K_a)_{ui}\), evaluation on matrix
  units gives \(J=CC^\dagger\), hence \(\operatorname{rank}J\le r\).
  Conversely, reshape the rank-many columns from (2.91)–(2.93) and
  append zero operators to reach the prescribed \(r\). Equality on
  matrix units extends by complex linearity. No TP hypothesis is needed.
* **tp_iff** matches Theorem 2.26(1,3), (2.126)–(2.128). Swapping both
  index pairs before tracing the right factor sums over the output.
  Thus \(T_{ij}=\operatorname{Tr}\Phi(E_{ij})\), which must equal
  \(\delta_{ij}\) for TP and suffices by linearity, even without CP.
* **channel_iff** refines Corollary 2.27(2,5,6). Stacking
  \(V_{(u,a),i}=(K_a)_{ui}\) makes the environment trace equal the Kraus
  sum. Then \(T_{ij}=\sum_{a,u}(K_a)_{ui}\overline{(K_a)_{uj}}
  =(V^\dagger V)_{ji}\). The ordinary transpose of
  \(V^\dagger V=\sum_a K_a^\dagger K_a\) matters before testing against
  \(I_d\). Zero padding preserves this Gram matrix.

## Scope limits

Theorem 2.22 assumes a nonzero map. The zero map has Choi rank zero
and admits a zero family at every width. At \(r=0\) only this map is
possible. It is TP and admits an isometry exactly when \(d=0\).
If \(f=0<d\), no channel exists. These are local extensions.

Taking \(r=\operatorname{rank}J\) or quantifying over \(r\) recovers the
corresponding exact-size or existential alternatives. Combining CP and
TP gives the channel test. The four statements do not separately state
the input-size positivity test, general CP dilations, normalized Kraus
equivalences, or all seven and six alternatives together. Tensor and
instrument compatibility, auxiliary results and example tests remain
separate contract items. Adjoint-map, two-family and uniqueness results
are excluded. This is a statement comparison only. I did not inspect
implementation files, Lean proofs or build results. This comparison
carries no human approval.
