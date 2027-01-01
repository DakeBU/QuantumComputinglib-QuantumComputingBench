# Proof map for one use with a prior

## Independent route

AI reviewer `/root/plan36` derived the following route from the
earlier qubit example independently of the new implementation.
Express the noise as the mixture of Pauli conjugations with weights
$8/25,8/25,9/25$ for $X,Y,Z$ respectively. The equally weighted
part uses the identity
$\sum_{P\in\{X,Y,Z\}}P\rho P=2I-\rho$ for trace-one qubit states.
Separate a multiple of $\rho$ and two positive remainders. The sign
of $p-8(1-p)/25$ determines which endpoint of the acceptance interval
can maximize success. Check zero coefficients before inferring equality
of individual terms. Then combine the two attainable lines with perfect
joint discrimination and optimize their difference from one.

The calculation and the Lean implementation share a possible error
source in the channel convention. The [semantic comparison](comparison.md)
checks the operators and the hypothesis assigned to each effect.
The implementation expands the stored Kraus sum directly. It bypasses
the intermediate Pauli identity. The [reader calculation](README.md)
checks both trial strategies independently by their outcome probabilities.

## Formal route

| Obligation | Declarations | Necessary inputs |
| --- | --- | --- |
| Expand the fixed channel on bare states | `qubit_split`, `complement_positive` | Matrix entries, trace one, transpose positivity for the complement |
| Bound the penalty and detect zero | `residual_test`, `gain_one` | Complement, phase conjugation, both effect inequalities, zero-product criterion |
| Find and saturate the upper bound | `score_formula`, `bare_bound`, `bare_equality` | Trace preservation, penalty, gain interval, slope and endpoint cases |
| Transfer all bare scores | `readout_single`, `single_scores` | Product index equivalence and trace reindexing in both directions |
| Exhibit an optimal bare pair | `balanced_probe`, `bare_maximum` | Explicit projector, zero effect, singleton transfer, equality cases and upper bound |
| Extend certainty to every prior | `output_gain`, `assisted_scores` | Complete positivity, preservation of the reference marginal, balanced threshold and conditional bounds |
| Compare attained scores | `one_use_value`, `peak_advantage`, `balanced_values` | Dimension split, uniqueness of a greatest value, scalar arithmetic |

Each row needs the listed inputs jointly. In particular, a valid upper
bound alone cannot establish the comparison when existence is required.
The [extractor](PriorGraph.lean) follows constants in compiled proof
values and local definitions through helper declarations. It records
type references separately and stops expanding at the imported foundations.
The [replay](replay.py) checks selected proof edges and the complete
local graph digest. The comparison concerns one fixed channel pair.
Repeated queries and general channel optimization remain outside its scope.
