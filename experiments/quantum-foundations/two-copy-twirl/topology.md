# Proof dependencies for the two-copy criterion

## Mathematical route

1. The diagonal coefficients on the matrix-unit basis give the character
   sum. Projection onto the commutant makes this sum a dimension after
   normalization. The positive-dimensional one-copy gap uses integrality
   and the previous orbit criterion.
2. Tensor products preserve the representation and its adjoint identity.
   Their trace changes the order of the moment. Flattening is an index
   permutation on both axes.
3. Exchange commutes by the two scalar factors in each entry. Two
   distinct labels suffice for independence from the identity.
4. The commuting pair gives a lower bound. Equality forces the span
   to exhaust the image. The reverse implication reads off the dimension.
   Failure of equality gives the integer gap.

## Actual local proof references

| Declaration | Evidence followed in the proof value |
| --- | --- |
| [dimension_average](AverageDimension.lean) | Matrix-unit coordinates, trace in a basis, average projection and projection trace |
| [gap_or_uniform](AverageDimension.lean) | Dimension formula, positive identity contribution, character and orbit criteria |
| [pair_representation](PairAction.lean) | Kronecker multiplication, adjoint and trace |
| [exchange_commutes](SwapPair.lean) | Flattened permutation entries and finite sums |
| [pair_dimension](SwapPair.lean) | Independence of two matrices and dimension of their span |
| [fourth_moment_test](MomentTest.lean) | Tensor action, range characterization, dimension formula, swap lemmas and subspace comparison |

The one-copy gap is a separate root. The fourth-moment theorem only needs
the dimension formula from that file. The extractor follows local constants
from both roots, records type references separately and stops the direct
expansion at imports. It includes any private or generated helpers encountered.
Axiom collection continues through imports. The references describe this proof
and do not restrict other possible proofs.
