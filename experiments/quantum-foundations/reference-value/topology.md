# Two routes to the reference bound

## Independent plan

AI agent `/root/boundplan37` reconstructed the finite-dimensional
optimization route without the implementation. A vector can be written
as a local matrix applied to an unnormalized maximally entangled vector.
In reference-first coordinates the Gram matrix of that local map is
the **transpose** of the system marginal in the chosen basis. A polar
decomposition preserves the nonzero singular values on the support,
and factoring the Gram matrix gives the converse rank constraint.
The independent plan also identifies compactness as the step needed
to turn upper bounds into attained optima.

## Checked route

The implementation stays in system-first coordinates throughout and
does not use a formula for the Choi sandwich. Its starting point is
the earlier [fixed-budget maximum](../one-use/README.md). The two
routes both depend on transport by a single reference map, and a
transpose or swap at this step would affect both readouts. The Lean
argument carries the same isometry through each Kraus operator, then
reindexes the two matrix axes with the same product equivalence.

| Step | Declarations | Facts consumed together |
| --- | --- | --- |
| Transport pure readouts | `amplify_reference`, `shared_isometry` | Purification isometry, complete positivity, Kraus expansion, tensor identity |
| Preserve weighted trace norm | `mass_isometry`, `transport_up`, `same_value` | Orthogonal Jordan factors, trace cyclicity, common readout transport |
| Identify feasible marginals | `change_reference`, `marginal_rank` | Unit vectors, partial trace identities, finite purification criterion |
| Compare upper bounds | `rank_ceiling` | Pure-input reduction, transport both ways, rank constraint |
| Compare maxima | `budget_values` | Existence at each budget, inclusion, rank bounded by width |
| Detect early saturation | `saturation_witness` | Attainment, transfer at equal value, pure optimal test and upper bounds |

Trace preservation is part of the channel problem. Transport alone
uses only complete positivity of the maps. No rank claim is applied to
a mixed probe. The graph records direct references separately in types
and values. Expansion stops at the earlier imported experiments.
The independent Choi route and any universal lower-bound example
remain outside these four claims.
