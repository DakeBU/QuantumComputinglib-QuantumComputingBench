# From trace constraints to a sharp dimension threshold

## Independent construction

AI agent `/root/sharpplan40` proposed spanning the traceless directions
with off-diagonal matrix units and one diagonal difference for each
**unordered** distinct pair. That choice contributes $(d-1)I$ from each
family to the unscaled total effect. In the [frozen question](CONTRACT.md)
both orders of each diagonal difference occur. The corresponding
contribution doubles, so the squared denominator changes from $2(d-1)$
to $3(d-1)$. The additional sign copies do not change which pairings vanish.
The channels defined by these two normalizations need not coincide.

## Checked argument

The proof has two branches. One identifies the unique system matrix
required by the rank criterion. The other relates perfect discrimination
to a greatest element of the success set.

| Result | Proof inputs used together |
| --- | --- |
| [Channel normalization](DisturbanceChannel.lean) | Finite pair reindexing, matrix-unit products, real square root identity, Kraus representation and effect criterion |
| [Kernel of the pairings](ErrorKernel.lean) | Inverse enumeration, nonzero scaling, trace against individual units, trace-one equation |
| [Dimension threshold](SharpReference.lean) | Identity representation, channel normalization, rank criterion, kernel and rank of a scaled identity |
| [Perfect value](CertainOutcome.lean) | Output states, effect bounds, support separation for both priors, existence of an admissible probe |
| [Sharpness](SharpReference.lean) | Attainment, upper bound of one, threshold and prior cases |

The rank criterion converts the mixed-input existence problem to one
about **some** low-rank system state. A particular mixed probe need
not have a marginal of rank at most the reference dimension.
The [graph extractor](SharpGraph.lean) starts from `sharp_reference`,
follows local value dependencies and stops at imported results.
The replay distinguishes proof dependencies from mentions in theorem types.

AI agent `/root/normalize40` contributed the normalization proof.
The [independent comparison](comparison.md) reviews the statements.
Neither AI review constitutes a human verification of the development.
