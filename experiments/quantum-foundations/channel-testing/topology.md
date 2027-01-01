# From a joint test to a rank constraint

## Independent mathematical plan

Before seeing the implementation, AI reviewer `/root/topology35`
worked from the local one-use problem alone. This section summarizes
that reconstruction. It also supplied the rational qubit pair in the
[contract](CONTRACT.md).

1. Split a successful mixed input into unit vectors with positive
   weights. Each wrong-decision probability is a sum of nonnegative
   terms. The accepting effect fixes each output vector of the first
   family and kills each output vector of the second family.
2. For any one of the pure components, the two output families are
   orthogonal. Pair their vectors and trace out the reference to get
   the scalar equations. The input vector has only $r$ columns, so
   its reduced state has rank at most $r$.
3. In reverse, factor the witness into at most $r$ columns, padding
   by zeros. The projector onto the first output span accepts that
   family and annihilates the other. Trace preservation gives certainty.

The plan explicitly warns against using the original mixed marginal
for the rank bound. The unit component route and the matrix route below
select the same kind of witness. The formal argument uses only the
matrix route. The separate [example check](example-check.md) uses a
direct measurement and a noise lower bound to test the threshold.

## Implementation and reusable steps

| Mathematical move | Checked declarations | Inputs consumed together |
| --- | --- | --- |
| Transfer the binary test to the joint output | `readout_state`, `perfect_product` | Channel action, positivity, trace preservation, joint state, state testing |
| Keep every Kraus and factor column | `output_gram`, `orthogonal_grams`, `factor_iff` | Amplification by identity, factorization, zero product |
| Reduce a pure input | `diagonal_overlap`, `pure_iff` | Single column, partial trace pairing, factor test |
| Extract a bounded witness | `extract` | General factor test, one nonzero column, positive trace, rectangular rank bound |
| Return to a physical input | `dimension_iff` | Full witness with rank bound, purification, pure test |
| Remove family choices | `reference_bound` | Existence of finite Kraus lists, dimension criterion, rank bound by input dimension |
| Test the boundary | `qubit_threshold`, `qubit_separation`, `same_marginal` | Concrete channels, unique trace-one solution, pure and mixed criteria |

Each row lists jointly needed inputs. The actual direct edges, including
internal helpers and generated constants, are read from compiled values
by [ChannelTestGraph.lean](ChannelTestGraph.lean). The type column in the
replay output is separate. The check stops expansion at imported modules.
All in-scope mathematical steps are accounted for above. No claim is made
about general minimum error, adaptive protocols, gate counts or a complete
curriculum chapter. This experiment awaits maintainer admission.
