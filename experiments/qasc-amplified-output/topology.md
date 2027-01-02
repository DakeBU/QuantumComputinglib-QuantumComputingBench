# From a margin certificate to expected cost through success or the cap

## Independent argument

AI agent `/root/outputplan45` considered a clean zero label. Relabeling
the selected signal sector gives the same argument for arbitrary $a$.
The target $x=Ab$ and scaled output $y=\alpha Cb$ satisfy
$\|x-y\|\le\epsilon$. Orthogonally projecting away the line through
$y$ gives $\|x\|^2(1-F(x,y))\le\epsilon^2$. For the cost, write the total
as the sum of the costs of the attempts reached. The probability of
reaching attempt $j$ is $(1-P)^{j-1}$. Reaching it depends only on earlier
outcomes. Multiplying that probability by the unconditional mean cost
$M$ of a fresh attempt and summing gives the capped formula.

## Checked argument

The implementation reuses the established [conditional bound](../qasc-block-error/ConditionalConsumer.lean).
It proves invariance of squared fidelity under nonzero complex scaling
and uses the real coefficient from the [coherent trajectory](../qasc-amplification/CoherentStep.lean).
A zero multiplier cannot occur under the nonzero branch hypothesis.
No claim is made about a normalized vector on a zero-weight branch.

| Result | Joint inputs |
| --- | --- |
| `stopped_cost` | Mean of odd query counts, distributivity over the finite window, recurrence and mean bounds |
| `success_ray` | Clean normalization, coherent trajectory, selected coordinate membership and nonzero observed branch |
| `output_quality` | Nonzero scaling invariance, positive scale, successful ray and conditional estimate |
| `certified_trial` | Approximate block error, margin, window bound and repetitions, ordered sector sum and stopped cost |

The algebraic recurrence proof is by induction on the attempt cap.
The physical interpretation requires fresh inputs and independent choices.
An outcome-dependent choice of a later window or reuse of a failed
state would require a new recurrence. The independent argument and the
compiled route both count the last failed attempt at the cap.

The [extractor](OutputGraph.lean) follows local compiled values from
the fidelity and cost applications. It records type and proof references
separately and stops at earlier experimental modules.
The [comparison](comparison.md) checks statement meaning only.
