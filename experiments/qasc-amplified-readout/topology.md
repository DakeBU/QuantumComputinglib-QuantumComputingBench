# How the two proof chains meet

## Mathematical route

The science algorithm supplies a conditional bound on the loss of
squared fidelity. The information-theory branch needs a trace distance.
Normalized rank-one projectors, a cubic identity and positivity of
the matrix square root relate the two quantities. A common channel
contracts the distance. Binary testing then controls the chosen readout.

## Direct proof references

| Declaration | Selected dependencies in the compiled value |
| --- | --- |
| [ray_state](RayState.lean) | Positive outer product, inner product in coordinates and the dyad multiplication helper |
| [ray_overlap](RayState.lean) | Dyad multiplication, trace and the same helper |
| [mass_of_cubic](CubicMass.lean) | Functional calculus square root, absolute square, positive trace-zero criterion and zero mass |
| [pure_gap](PureGap.lean) | Projector cubic, ray state and overlap, cyclic trace and cubic mass |
| [readout_distance](MeasuredOutput.lean) | Channel positivity and contraction, absolute test, ray state and pure gap |
| [amplified_readout](MeasuredOutput.lean) | Readout distance, conditional output quality and comparison of squares |

The extractor starts at the last declaration. It follows local values,
including private and generated helpers. It records type references
separately. Direct expansion stops at imports while axiom collection
continues through imports. These observations describe this proof.
The two boundary examples compile separately and are not premises of
the main theorem.
