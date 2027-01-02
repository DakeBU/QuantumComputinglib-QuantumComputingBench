# Capped estimator dependencies

The window gives a hit probability and a stopped cost. The common
successful ray and the conditional readout bound give a single bias
estimate for the capped bit. The count recurrence analyzes that bit
on independent repetitions.

| Proof | Selected direct value references |
| --- | --- |
| [count_moments](BernoulliCount.lean) | Recursive equation for the count expectation |
| [biased_tail](BernoulliCount.lean) | Shifted moment, scaled monotonicity and the absolute difference inequality |
| [first_report](FirstReport.lean) | Recursive first-hit equation and uniform mean |
| [ray_outcome](FirstReport.lean) | Success ray and private rescaling lemma, which uses the pure gap identity and separation |
| [capped_estimator](CappedEstimate.lean) | Certified trial, positive clean branch, channel positivity, binary gain bounds, conditional readout, both first-hit lemmas and the biased tail |

The executable graph starts at the estimator. It follows local values,
including generated equations and private helpers, and records type
references separately. Imported declarations form the boundary of this
direct traversal. Axiom collection follows imported proofs as well.
The boundary examples compile independently and supply no premise.
