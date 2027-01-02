# Two derivations of the amplification law

## Independent plan

AI agent `/root/aaplan43` used the ordered orthonormal pair consisting
of $Pv/\sqrt{p}$ and $(I-P)v/\sqrt{1-p}$ when both are defined.
The product of the reflections has rows $(\cos 2\theta,\sin 2\theta)$
and $(-\sin 2\theta,\cos 2\theta)$ on this plane. Applied to the column
$(\sin\theta,\cos\theta)$, this advances the angle by $2\theta$. A
separate argument gives the endpoint actions directly.

## Compiled route

The implementation works coordinate by coordinate. Its two scalar
multipliers act on unnormalized components. Their recurrence at an
empty sector need not describe a physically observable multiplier,
but the vector identity and both weights still hold.

| Declarations | Joint inputs |
| --- | --- |
| `reflection`, `trajectory` | Matrix action, adjoint cancellation, conjugate dot product, complementary weights, recurrence |
| `angle_sq`, `rotation` | Principal arcsine, square root bounds and two trigonometric addition laws |
| `signed_amplitudes` | Coordinate trajectory and weighted rotation |
| `amplified_weight` | Squared scalar multipliers on each sector, trajectory, rotation and trigonometric normalization |
| `choice_bound`, `known_weight` | Positive angle, ceiling inequalities, cosine monotonicity, sine bound and exact probability |
| `clean_sector` | Clean input norm, product-index injectivity, selected-coordinate sum and exact probability |

The two routes both require the same reflection sign. Reversing one
sign leaves every weight unchanged and can invalidate the amplitude
claim. The first update multiplies the accepted coordinates by $3-4p$
and the rejected coordinates by $1-4p$. These factors distinguish the
sign convention at interior weights.

AI agents `/root/rotation43` and `/root/rounding43` contributed the
two real-variable arguments. The separate [statement review](comparison.md)
does not certify the implementation. The [graph extractor](SignalGraphAA.lean)
starts from the signed law, budget guarantee and clean application.
It follows local values and stops at upstream imports. It records
constant references in types separately from proof dependencies.
