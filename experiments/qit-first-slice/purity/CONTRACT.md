# Finite purity contract v1

Frozen before proof implementation on 2026-12-30. The complete signature
packet [INTERFACES.md](INTERFACES.md) has SHA-256
`e51375f9e8811a68fce1ae43857676f8e8da51faef1ded152bd9991f2749baf8`.
This experiment keeps the earlier [forward contract](../statement-seal.md)
intact. It has no publication or chapter status.

## Source and direction

Felix Leditzky, [lecture notes](https://www.felixleditzky.info/teaching/FT25/math595-repth-qit.pdf),
10 April 2026, printed pp. 3–4. The earlier seal records PDF SHA-256
`90784b02b568b8c7bb6a1ec20588d801541d047779333bd2b2b8e63749dc0fe3`.
The date, pagination and relevant statements were checked against the web
copy. Its bytes have not been independently hashed here.

Definition 2.1 AND (2.4) give the finite coordinate setting. The paragraph
just before Definition 2.3 defines purity by extremality, then asserts
rank one and a normalized outer product. The forward implications from
extremality are the text's claims. Converse implications are local additions.
The text supplies no proof here. All steps connecting extremality, rank and
factorization are SOURCE_GAP, including the converse arguments. No
alternative printed derivation is assumed.

For the complete region inventory use the two-page
[prior topology](../source-topology.md). Keep all dispositions except
the following. Include the extreme point definition and the rank-one and
projector assertions in the pure-state paragraph. Use the convexity
paragraph to identify the ambient set, with no compactness assertion and
no separate convexity theorem requested. Keep ensembles, spectral
decomposition, measurement and the mixed-state terminology outside the
target. In particular (2.8) is not a hypothesis.

## Binder and convention audit

* The natural dimension is typing. A zero-dimensional matrix cannot have
  trace one. The matrix and existential vector are the shared finite
  coordinate aliases. Use the standard complex basis and ordinary trace.
* Positivity and trace one on the rank statements are the two state
  requirements. In the first statement state membership is part of
  extremality and must follow from the vector in the reverse direction.
  There is no nonemptiness, eigenbasis, rank factorization, purity
  or idempotence assumption hidden in a wrapper.
* The set is literal. Extremality uses Mathlib's real open segments,
  preserving both endpoints and the strictly positive weights. Endpoint
  reversal supplies the other endpoint equality. No extra complex
  convex weights are allowed. Rank is complex linear rank.
* Coordinate conjugation is in the first inner-product slot, and the
  second outer-product slot. Unit norm is literal. A witness need not be
  unique. Global phase is neither fixed nor quotiented.
* No circuit, subsystem order, oracle, ancilla, tolerance, probability,
  preparation, readout, complexity, or synthesis promise applies.
