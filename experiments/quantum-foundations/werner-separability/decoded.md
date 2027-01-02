# Independent AI reading of the five statements

This reading uses the supplied interface and two earlier definition headers. It does not assess proofs or implementation.

Let \(F\) swap the two factors, \(W(X)=\operatorname{Re}\operatorname{tr}(FX)\), and let a local state be a positive semidefinite complex \(d\times d\) matrix of trace one. Tensor products use the specified flattening of paired indices.

**ProductMixture** means exact equality \(X=\sum_{i=1}^n w_i(A_i\otimes B_i)\) for some finite family of local states and nonnegative real weights summing to one. Mixed local states are allowed.

1. **mixture_witness** gives \(W(X)\ge0\) for every product mixture, without symmetry or dimension hypotheses. A negative value rules out such a decomposition.
2. **product_orbit** takes any finite group and matrix monoid homomorphism \(U\) satisfying \(U_g^\dagger U_g=I\) for every group element. For any local states \(A,B\), the uniform average of \(V_g(A\otimes B)V_g^\dagger\), with \(V_g=U_g\otimes U_g\), is a product mixture. No moment condition is required.
3. **realize_overlap** says that for \(d>1\), every real \(s\in[0,1]\) occurs as the exact complex trace \(\operatorname{tr}(AB)=s\) of two local states. No group is required.

Both remaining statements assume \(d>1\), a representation as in item 2, and \(|G|^{-1}\sum_g|\operatorname{tr}(U_g)|^4=2\).

4. **werner_separable_iff** says that for real \(s\in[-1,1]\), the matrix \(((d-s)I+(ds-1)F)/(d(d^2-1))\) is a product mixture exactly when \(s\ge0\).
5. **invariant_separable_iff** gives the same equivalence with \(W(X)\ge0\) for every positive semidefinite trace-one \(X\) commuting with every \(V_g\).

The last two criteria are conditional. They do not establish that a qualifying representation exists in each dimension. The statements give no general converse for arbitrary states, measurement protocol, or finite-sample error guarantee.

## SHA-256 of interface files

- `INTERFACES.md` `2ee3546b2c2f668116c07ff5d874e7baef382b45d0cb29b01530ac11bffb9e62`
- `werner-average/INTERFACES.md` `885291dfbd4aff647c39f73df9ccbcf2b009eeca5eb05c3d283301986b3d9ba1`
- `two-copy-twirl/INTERFACES.md` `f8ac84be3a121e4852f2afb4b030079eb16a4571f1123a76fcfba9d0a0f80bcc`
