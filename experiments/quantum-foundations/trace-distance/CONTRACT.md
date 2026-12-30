# Binary tests and loss of distinguishability

Statement and mechanism freeze, 2026-12-30. Scope is the shared finite
matrix foundation in [the roadmap](../../../docs/quantum-domain-roadmap.md).
This is an experiment. The publication graph, benchmark and library
admissions stay unchanged.

## Source boundaries

John Watrous, *The Theory of Quantum Information*, author-hosted PDF
chapters inspected 2026-12-30. Page numbers below are printed ones.

* [Chapter 1](https://cs.uwaterloo.ca/~watrous/TQI/TQI.1.pdf),
  pp. 33–34, (1.181)–(1.182). Use the trace of the operator absolute
  value for the trace norm. Work on square complex matrices.
* [Chapter 3](https://cs.uwaterloo.ca/~watrous/TQI/TQI.3.pdf),
  pp. 128–129, Theorem 3.4 and (3.11)–(3.20). Include arbitrary priors
  in the closed interval, both states on the same space, all binary
  measurements, an upper bound and its attainment with a projective
  measurement. One effect determines its complement. Do not require
  strictly positive states, distinct states or a unique optimizer.
* Same chapter, p. 168, (3.241) after Corollary 3.40. Specialize to
  Hermitian inputs while retaining positive trace-preserving maps.
  This does not establish the full induced norm identity or contraction
  on non-Hermitian inputs. Supply the channel consequence with the
  existing definition of complete positivity. No completely bounded
  distance or channel discrimination claim is included.

## Mechanism before proof search

The source rewrites success using the weighted difference and bounds
the resulting pairing by duality. For equality it separates positive and
negative parts and projects onto the positive support. The local route
uses that separation for both directions. For an arbitrary Hermitian H,
bound the contribution of its positive part by its trace and discard
the nonpositive contribution. An orthogonal test saturates both bounds.
The optimum includes half the signed trace. It reduces to half the trace
norm for equal traces. Keep the normalization of states explicit in the
unequal-prior calculation. The binary measurement has complementary
effects, so idempotence of a Hermitian first effect makes the two
projections orthogonal.

For contraction, decompose the input once. Its two images remain
positive and keep both traces, but need not be orthogonal. Use the
variational formula on their difference and an inequality for arbitrary
positive decompositions. Recover positivity of channels through the
[previous finite Kraus criterion](../channels/ChannelLift.lean).
Treat zero-dimensional spaces without a nonempty assumption.
Additional local checks should cover separation, symmetry, the triangle
inequality, boundedness on states, equal priors and strict contraction.

The pinned library supplies spectral decomposition, functional calculus
and positive matrices. Reuse those and the existing channel and
instrument layers. The optional external quantum adapters listed in
the roadmap are not dependencies in the pinned package graph. No new
density operator or channel abstraction is needed.
