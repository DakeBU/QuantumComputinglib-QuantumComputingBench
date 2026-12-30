# Partial trace and finite purification contract v1

Frozen before proof implementation on 2026-12-30. The full local
[signature packet](INTERFACES.md) has SHA-256
`49789a109dce6b6f02df8ec6d15c4700d2093b54065ac6ef2ab93339bcb0673a`.
Experimental status only. No admission or benchmark changes.

## Sources and construction

Felix Leditzky, [lecture notes](https://www.felixleditzky.info/teaching/FT25/math595-repth-qit.pdf),
10 April 2026. The [previous state seal](../../qit-first-slice/statement-seal.md)
records PDF SHA-256
`90784b02b568b8c7bb6a1ec20588d801541d047779333bd2b2b8e63749dc0fe3`.
This inspection uses the rendered pages and carries that historical hash
without a new byte-level verification.

* Page 6, (2.14) and (2.15). Include the defining expectation identity,
  uniqueness and the standard-coordinate sum. The explicit matrix-unit
  argument for uniqueness is a SOURCE_GAP. The basis-independence remark
  motivates uniqueness. General basis conversion is outside the target.
  Exclude the correlation taxonomy, (2.16), Example 2.6 and (2.17)–(2.18).
* Page 10, Definition 2.10 and Proposition 2.11. Include the definition,
  both parts and their proof paragraphs. The construction takes the
  positive spectral support AND the corresponding orthonormal columns AND
  independent orthonormal reference labels, scaling each pair by the
  square root of its weight. The printed construction uses exactly the
  rank. Explicit padding to any larger dimension, normalization and
  verification of the marginal are local details. Necessity of the rank
  bound is a local addition. The source invokes Schmidt decomposition and
  an exercise for (ii). The intermediate isometry construction is a
  SOURCE_GAP. No alternate printed proof is asserted. Exclude Section 2.4
  including Definitions 2.12–2.13, (2.33), Proposition 2.14 and its proof.
* The earlier [state inventory](../../qit-first-slice/source-topology.md)
  supplies density and coordinate conventions only. The finite spectral
  theorem and ordinary matrix rank come from Mathlib.

## Interpretation of the parameters

Use finite complex coordinates, system first and reference second. The
reference is the summed index, with ordinary trace and no dimension divisor.
Types, finite instances and index decidability provide representation only.
The characterization allows arbitrary joint matrices and all local tests.
The formula for the marginal is literal, with no unspecified state predicate.

The two state hypotheses in `purification_iff` are positivity and trace one.
They include pure inputs as a generalization of the mixed state premise.
The witness is a unit column in the product space. Its outer product
conjugates the second factor. There is no supplied eigenbasis or preselected
support. Dimension zero has no normalized state. The necessity and
sufficiency directions must work for every requested natural reference size.

For `purification_isometry`, reference dimensions are ordered. Equal
marginals replace the two equations to the same state. No normalization
is needed for this strengthened claim. The same map acts on every system
slice. This is literal action by identity on the system and a complex-linear
isometry on the full reference, with exact phase and no quotient. No cost,
circuit, preparation access, approximation or uniqueness claim is made.
