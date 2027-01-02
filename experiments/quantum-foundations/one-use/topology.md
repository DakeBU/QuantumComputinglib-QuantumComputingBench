# From a fixed test to a global optimum

## Independent plan

AI agent `/root/boundplan37` considered the general one-use problem
independently of the new Lean implementation. For a fixed effect the
score is affine on states, so the top eigenvector of the pulled-back
payoff operator does at least as well as the given input. Optimize
the measurement using the weighted state test. To assert a maximum,
use continuity of the vector objective on the compact unit sphere.
A single optimal test for a mixture must work for every positive
component.

The implementation uses a spectral expansion of the **input** with
the original test held fixed. This avoids introducing a channel
adjoint or changing tensor order. The weighted sum calculation also
explains the common-effect requirement for arbitrary ensembles. Both
routes would fail if the component label were supplied to the tester.
The bit-flip check in the [lesson](README.md) detects this change to
the problem.

## Checked path

| Mathematical step | Lean declarations | Jointly needed facts |
| --- | --- | --- |
| Prepare a convex decomposition | `probe_ensemble` | Hermitian diagonalization, positive spectrum, unit trace |
| Keep one effect throughout | `gain_ensemble`, `score_ensemble` | Amplification on matrix blocks, linearity, complementary effects |
| Characterize zero shortfall | `ensemble_equality` | Common ceiling, nonnegative weights, normalization and unit vectors |
| Optimize each pure input | `output_state`, `pure_test` | Complete positivity, preservation of the reference marginal, weighted state test |
| Compare upper bounds | `pure_ceiling` | Decomposition, fixed-test linearity, pure optimal witnesses |
| Obtain an actual maximum | `continuous_readout`, `continuous_pureScore`, `pure_maximum` | Finite dimensionality, continuous matrix absolute value, nonempty compact sphere |
| Return a physical pair | `one_use_optimum` | Maximum, ceiling equivalence and projective witness |

The compiled graph follows local proof values and definition bodies.
Type mentions are separate. Expansion stops at the imported foundations.
The reusable spectral argument follows the pattern of the earlier
[purity proof](../../qit-first-slice/purity/Purity.lean), here for
product indices. No choice of eigenbasis enters the result. A variable
reference budget and Choi representations are outside this packet.
