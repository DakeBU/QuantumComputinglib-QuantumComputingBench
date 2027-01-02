# Dependencies of the invariant-state classification

## Mathematical route

Self-adjoint exchange supplies two positive tests. Their traces bound the
swap expectation for every density matrix. An independent calculation
checks the two traces of the proposed parametrization. These two facts
give necessity. A decomposition into two positive terms proves sufficiency.
The finite representation enters at the final step through its commutant.
The recovered parameter also gives uniqueness.

## Compiled proof values

| Declaration | Direct evidence |
| --- | --- |
| [exchange_adjoint](SwapExpectation.lean) | The definition of the exchange permutation |
| [swap_expectation](SwapExpectation.lean) | Adjoint and square identities, congruence of a positive matrix, cyclic trace, trace nonnegativity and complex order |
| [werner_readout](WernerPositive.lean) | Exchange laws, traces of the identity, scaled terms and sums |
| [signs](WernerPositive.lean) | Adjoint and square identities, positivity of a Gram matrix and positive scaling |
| [werner_positive](WernerPositive.lean) | Readout, the expectation bound, signs, positive addition and scaling |
| [invariant_states](InvariantStates.lean) | Fourth-moment criterion, reconstruction, expectation bound, positivity and readout |

The classification is the single root. The extractor follows proof
references inside these three modules, including local helpers. Imported
results are recorded at the boundary. Type references are separate.
Axiom collection follows imports as well. These edges describe the
compiled argument and need not be present in every valid proof.
