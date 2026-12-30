# Finite block product contract v1

Frozen before proof search on 2026-12-30. The
[packet](INTERFACES.md) has SHA-256
`8025b06e2ddf28d9ae68c6011ba8e12d22df5a9651175f68a9e15a3950f6c6ed`.
This experiment addresses the [P0 product card](../../research-wiki/block-encoding-library/cards/BE.Arithmetic.Product.md).
It does not change production, admission, benchmark answers or releases.

## Sources and proof structure

Gilyén, Su, Low and Wiebe, [arXiv:1806.01838v1](https://arxiv.org/abs/1806.01838v1),
PDF dated June 6, 2018, 1,257,483 bytes, SHA-256
`0326a3de56b10c9805074031a827b1ac4c5ee526c5ad362096adfbacc261c60d`.
Page numbers refer to the printed pages.

* Page 41, Definition 43 and the first norm observation. The definition
  bounds the error after scaling the block. Unitarity bounds the target
  norm by scale plus error. Exclude the subsequent embedding discussion
  and Sections 4.2–4.3.
* Pages 46–47, Section 4.4 introduction, Lemma 53 and footnote 25.
  Act on different signals with a shared system, right factor first.
  Each spectator stays fixed, so the two selected blocks multiply.
  Explicit finite wire permutations, unitarity and the index calculation
  fill in omitted steps. The proof splits the product difference by
  inserting an intermediate product and applying submultiplicativity.
  The bound on the right target by its scale alone is a SOURCE_GAP under
  Definition 43. Check both the stronger-premise estimate and a general
  bound with the mixed term. Include an explicit scalar obstruction.
* Pages 47–48, Lemma 54. At unit scales, with both targets unitary,
  insert the selected projector and its complement. The former gives
  the product of clean blocks. Bound the latter by the two leakage
  norms. The local argument uses matrix defect identities in place of
  bounding individual amplitudes. It must work also above error one
  without squaring a negative lower bound. Keep the adjoint on the
  left leakage input explicit.
* Corollary 55 on page 48 is an optional application. Its printed proof
  pads to a power of two and pairs equal-length subproducts. A direct
  iteration with varying errors would be a separate strengthening.
  Exclude the subsequent smooth-function material.

## Local interpretation

Matrices act on columns. The combined order is left signal, right
signal, then system, with the system least significant. The names
`l`, `r`, `s` count signal dimensions and `d` is the system dimension.
The source qubit sizes specialize to powers of two with zero signal
sectors. Finite dimensions and arbitrary chosen sectors are local
generalizations. A sector index requires a nonempty corresponding
signal. The unitarity and entry identities use no state, probability
or postselection premise. The registered `productIndex` fixes each
flattening. The staged signal operator already represents the literal
matrix entries with its input sector listed first.

Use the Euclidean operator norm. The scales are positive real numbers.
The two error premises imply nonnegative error budgets, including zero.
The shared construction multiplies the original matrices on the same
space. Make no assumption about measurement, reset or global phase.
No operator access, cost, implementation depth, preparation or precision
claim is part of this contract.
