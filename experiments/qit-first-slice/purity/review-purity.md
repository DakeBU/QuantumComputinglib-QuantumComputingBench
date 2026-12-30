# Independent semantic review of the purity statements

Reviewer — `/root/densityreview25`

**Verdict.** The reconstruction faithfully describes all three signatures. Together they give a mathematically sound strengthening of the finite-dimensional claim in the cited paragraph. Attributing all three biconditionals directly to that paragraph would overstate the source.

## Source and scope

I inspected the rendered pages of Felix Leditzky, [Representation-theoretic methods in quantum information theory](https://www.felixleditzky.info/teaching/FT25/math595-repth-qit.pdf), §2.1, printed pp. 3–4 (PDF indices 2–3). The supplied edition date is 10 April 2026. The historical PDF SHA-256 is `90784b02b568b8c7bb6a1ec20588d801541d047779333bd2b2b8e63749dc0fe3`. The page views establish the relevant content. I could not independently verify the edition date or the PDF byte hash from those views.

On p. 3, Definition 2.1 supplies positivity and trace one. In complex coordinates, reality of every quadratic form value implies Hermiticity by polarization. Equation (2.4) conjugates the first argument, matching the explicit star in the norm and the conjugated row in the projector. On p. 4, the unnumbered paragraph immediately **before** Definition 2.3 identifies purity with extremality and gives two consequences. Definition 2.3 itself concerns ensembles.

Real two-point extremality captures the finite convex decompositions in this reading. A nontrivial finite mixture can be split into one positive-weight term different from the mixture and the normalized remainder. Conversely, a strict two-point mixture is already a finite mixture. Fixing one endpoint to the mixture forces the other to coincide as well.

## Directionality

Let E denote extremality including density membership, R complex rank one, and V representation by a unit column times its adjoint.

| Signature | Scope | Relation to the cited paragraph |
| --- | --- | --- |
| `extreme_iff_vector` | Any square complex matrix | E ⇒ V is explicit. V ⇒ E adds the converse and establishes density membership. |
| `rank_one_iff_vector` | Density matrices | Both R ⇒ V and V ⇒ R require an inference. The paragraph gives R and V as consequences of E. |
| `extreme_iff_rank_one` | Density matrices | E ⇒ R is explicit. R ⇒ E adds the converse. |

The normalization equivalence concerns the trace of an outer product. Trace one alone cannot identify purity. For a positive rank-one matrix, the sole nonzero eigenvalue equals its trace, giving V at trace one. A unit projector has rank one and is a density matrix. In any strict convex decomposition of it, positivity forces both summands to annihilate the orthogonal complement of its range. Trace one then fixes each summand to the projector.

The zero-dimensional case is a consistent vacuous extension with no density matrices or unit vectors. Dimension one has a single density matrix. This review covers finite-dimensional statement semantics only. It does not certify Lean proofs, imported definitions, or a theorem about infinite ensembles.

## Independently computed input SHA-256 values

- `INTERFACES.md` — `e51375f9e8811a68fce1ae43857676f8e8da51faef1ded152bd9991f2749baf8`
- `decoded-purity.md` — `28375780d494825c25e42d7cfcbd4a7dffa793dead81b3a4ecb5821fb17d7924`
