# How the median argument uses the capped estimator

| Proof | Direct dependencies checked in compiled proof values |
| --- | --- |
| [median_bad](MedianRank.lean) | Sorting preserves multiplicities and orders the list. A prefix or suffix gives a lower bound on the count using the one-sided deviation lemma. |
| [exponential_count](GroupMoment.lean) | The recursive group equation, indicator count on a cons, and affine and scaling rules for finite averages. |
| [median_tail](MedianTail.lean) | Median rank, exponential moment, monotonicity for both finite recurrences and order bounds on powers. |
| [reliable_estimator](ReliableEstimate.lean) | The capped estimator supplies the bit range, one-group tail and cost. The median bound applies to that same bit. |

The traversal starts at the last proof and follows local constants with
values, including equation lemmas and private helpers. Imported declarations
stop the direct traversal. The axiom check also follows imported proofs.
Type references are recorded separately. The examples compile separately
and are never used as proof inputs.
