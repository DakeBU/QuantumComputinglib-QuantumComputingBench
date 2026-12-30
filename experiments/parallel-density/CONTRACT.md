# Parallel registers and swap sandwich

Sealed 2026-12-30 before proof search. The interfaces, local conventions
and primary source scope below constrain the experiment. Staging here
does not change the canonical inventory, curriculum, evidence or release.

## Evidence boundaries

* [Tensor card](../../research-wiki/block-encoding-library/cards/BE.Arithmetic.Tensor.md).
  The local task asks for two independent systems and two signals. The
  physical tensor order must be converted to the flat library convention
  by the same permutation on both axes. Expand a selected entry, factor
  the scalar normalizers and check unitarity independently. Include a
  witness that omitting the permutation changes the result. This is a
  finite linear algebra derivation from the card. No external attribution
  of this particular indexing theorem is intended.
* [Density card](../../research-wiki/block-encoding-library/cards/BE.Density.FromPurification.md).
  Gilyén, Su, Low and Wiebe, [arXiv:1806.01838v1](https://arxiv.org/abs/1806.01838v1),
  6 June 2018, PDF SHA-256
  `0326a3de56b10c9805074031a827b1ac4c5ee526c5ad362096adfbacc261c60d`.
  Use Definition 43 and Lemma 45 only, printed pp. 41–42, excluding
  the next POVM construction. The stated gate prepares a purification,
  swaps the prepared system with the input system and unprepares. The
  source computes matrix elements in a Schmidt basis. Its first displayed
  proof line has an adjoint at the right where the statement uses the
  forward gate. Follow the statement. The local proof expands in the
  computational basis and sums over the untouched environment. It must
  recover the partial trace in system-first order. Include a test
  sensitive to complex conjugation or the wrong preparation direction.

## Local extension

All finite signal and system dimensions count basis elements. A supplied
sector forces its space to be nonempty. Pair coordinates place the second
index at low significance. The existing signal operator takes input
before output. The tensor and sandwich entry identities are algebraic
and need no unitarity. Require unitarity of the full construction when
the inputs are unitary. Positive real normalizers specialize the tensor
identity to the card. The pure-state specialization uses the same
preparation and same selected sector twice, with normalization derived
from a unitary column. Arbitrary left and right matrices or distinct
sectors yield cross terms and do not imply a density matrix.

The paper orders the environment before the prepared system. Conjugate
that convention by a factor exchange on the preparation register.
Qubit dimensions and all-zero sectors are special cases. No complexity,
gate synthesis, parallel depth, finite precision or optimality is claimed.
