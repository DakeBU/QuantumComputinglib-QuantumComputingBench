# Finite channels and prescribed environment size

Frozen before proof implementation, 2026-12-30. This is a staged
[shared-foundations task](../../../docs/quantum-domain-roadmap.md) for
Part III. No admission or benchmark changes. Work over finite complex
coordinate spaces with column action and unnormalized trace.

## Source and scope

John Watrous, [The Theory of Quantum Information, Chapter 2](https://cs.uwaterloo.ca/~watrous/TQI/TQI.2.pdf),
author-hosted 66-page chapter inspected 2026-12-30. Printed pages are
used below. The source is a companion for finite channels, with no
claim of a new proof of unrelated parts of the textbook.

* Pages 82–84, Theorem 2.22 and proof. Complete positivity implies
  positivity at input dimension. Evaluate on the outer product of the
  unnormalized identity vector to obtain the Choi matrix. Factor that
  matrix into rank-many columns, reshape each column into one rectangular
  Kraus operator and use equality on matrix units to recover the entire
  map. Stacking the Kraus operators gives the environment representation.
  Conversely positivity of joint inputs is preserved by conjugation and
  summation. Include all seven equivalents via a prescribed cardinality
  test and an existential corollary. Exclude the subsequent uniqueness
  corollaries and the general two-sided representation for nonpositive maps.
* Pages 87–89, Theorem 2.26, use only the trace and output-marginal
  equivalence, with the basis test (2.126)–(2.128), and the same-family
  effects and isometry specializations. Exclude the adjoint-map and
  two-family statements. Page 89, Corollary 2.27, include all six
  alternatives via their prescribed-size versions. Exclude the following
  channel examples and extension results.

## Local route and binders

A map is complex-linear on the entire input matrix algebra. Choi indices
are (output, input). The reference register is second in the extension.
Restricting the extension to each pair of reference coordinates implements
the input map on that whole matrix slice. Match the formula to the tensor
rule on products and to the existing finite instrument action on arbitrary
correlated inputs. Use the actual partial trace over the second factor
after swapping factors for the Choi marginal. Trace preservation is tested
on every complex matrix. Use no supplied Kraus representation as a
hypothesis of the characterization.

The [purification theorem](../purification/Purification.lean) supplies
spectral factorization after normalizing nonzero positive matrices.
Handle the zero matrix separately. Cardinality r may exceed rank or
be zero, and spaces of dimension zero are included. Prove necessity
by bounding the rank of the product by the width. Identify an isometric
dilation by the literal Gram equation and its marginal action. Neither
an efficient circuit nor an environment bound for another task is implied.
Test a trace-preserving positive map that fails complete positivity
and a channel for which two environments of different sizes separate
existence from impossibility. No claims about infinite spaces, noise
capacity, isolation, learners or resource complexity are made.
