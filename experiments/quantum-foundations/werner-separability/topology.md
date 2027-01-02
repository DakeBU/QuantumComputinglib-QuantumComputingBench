# Exchange criterion dependencies

| Proof | Selected direct value references |
| --- | --- |
| [mixture_witness](SwapWitness.lean) | Product readout, nonnegative gain and trace of a sum |
| [product_orbit](ProductOrbit.lean) | Tensor adjoint, submatrix multiplication, positive conjugation, cyclic trace and reindexing a group sum |
| [realize_overlap](Overlap.lean) | Positivity of a Gram matrix, scaling and the trace of a product with a matrix unit |
| [werner_separable_iff](SwapCriterion.lean) | Witness and Werner readout in one direction, attainable overlap, product orbit and product average in the other |
| [invariant_separable_iff](SwapCriterion.lean) | Invariant density classification, Werner readout and the state criterion |

The graph starts at the last theorem and follows local values including
the mixture definition and generated helpers. It keeps type dependencies
separate. Imported references terminate the direct traversal. Axiom
collection continues through imports. The integer example supplies no
premise to any proof.
