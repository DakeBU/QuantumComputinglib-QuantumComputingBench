# Character test proof map

## Mathematical dependencies

* Matrix units and reshuffling give the sum of squared image norms.
  Conjugation invariance of each output and trace cyclicity reduce
  these squares to diagonal coefficients of the map. Multiplying the
  two diagonal sums gives the absolute square of the character.
* The trace-preserving condition fixes the component along the identity.
  Subtracting this component gives the quantitative formula.
* Vanishing of the residual is a separate equivalence by the matrix-unit
  basis. The earlier orbit characterization then applies in both directions.
* Saturating the old group-size bound forces all nonidentity traces
  to vanish. Invariance of the group sum and the averaging formula
  force the action to be trivial. The dimension condition excludes that case.

## Compiled route

| Node | Inputs used by this proof |
| --- | --- |
| [Average purity](CharacterPurity.lean) | Reshuffling, pairing via the commutant, matrix-unit entries |
| [Centered trace and zero residual](ChoiCenter.lean) | Diagonal unit traces, entrywise characterization, linear extension |
| [Mixing defect and criterion](CharacterTest.lean) | Trace preservation, both rows above, zero Gram trace, orbit theorem |
| [Strict bound](StrictBound.lean) | Prior weak bound, criterion, nonnegative summands, translations and fixed points |

The weak bound in the last row is the existing Kraus argument, while
the mathematical derivation can also read it from the identity summand.
The graph starts at the strict bound. It follows local value references,
records type references separately and stops expansion at imported
declarations. Axiom collection continues through imports. Private helpers
and compiler-generated constants may appear. A direct reference does not
claim mathematical necessity or a unique route.
