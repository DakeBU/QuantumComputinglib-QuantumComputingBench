# Isometry dimensions and physical padding

Two unadmitted Lean views of the public LA009 and LA010 questions, frozen
on 2027-01-02. The [coverage review](../next-coverage/REVIEW.md) records the
overlap with the earlier course. Preserve both existing split assignments.
The [training](train/obligations.json) and [development](dev/obligations.json)
packets give literal targets, import lists and a proposed decomposition.

## LA009, train

The first assertion quantifies over a real matrix with orthonormal
columns, without any assignment. Infer the dimension inequality.
Independently, place labels injectively into positions. Count the
unused positions, show one exists precisely for strict inequality and
prove surjectivity in the equality case. Allow all zero dimensions.
The explicit count is a supporting step. Accept any correct justification
of the counting argument in the prose assessment. No requirement concerns
completing a basis or choosing its orientation.

## LA010, dev

Use the existing real right-canonical tensor core, both physical bit
values and zero filling to a common bond size at least as large as each
active rank. The physical matrix has the bit and the new bond as row
indices. Prove the active column Gram identity and preservation of
squared mass for a padded incoming boundary. The formal boundary may be
complex, which includes real row contraction after transposing the input
and using the core's real entries. The embedding equality is a supporting
step. Give a single explicit right-canonical core with both active ranks
one and physical bond size two that violates the full output row identity.
This fixes one sufficient witness size for Lean. Other valid examples
remain acceptable for the natural-language question. Explain the two
matrix orientations separately. An unspecified completion of the active
columns is outside the target.

## Interpretation

An edge lists a proposed prerequisite of the given argument, with all
listed predecessors used together. It does not exclude alternative proofs.
The root in each packet stands alone, without any supplied intermediate
facts. The fixed imports permit library application. Assess the requested
reasoning separately from successful elaboration. No learner submission,
score, corpus admission or claim of a new mathematical core is included.
