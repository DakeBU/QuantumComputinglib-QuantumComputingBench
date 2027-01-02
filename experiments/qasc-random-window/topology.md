# Deriving the window bound

## Independent plan

AI agent `/root/windowplan44` derived the sine telescoping argument
independently. In the central interval, both endpoints of the range
of $2\theta$ are at least $\pi/(2M)$ away from the nearest multiple
of $\pi$. Concavity then gives $M\sin(2\theta)\ge1$. The argument
uses $\theta\ge\sqrt L\ge1/M$ for the lower endpoint. Near certainty
the last sine changes sign, so the average is at least one half.

## Compiled route

The implementation splits first at $\pi/4$. Below that point the
monotonicity of the sine and the ceiling bound suffice. Above it the
proof uses the chord bound on the reflected angle only if
$M\sin(2\theta)\le1$. It treats certainty separately using the
integer shift identity for the sine. This also handles $L=1$.

| Declaration | Inputs used together |
| --- | --- |
| `window_identity` | Exact coherent probability, harmonic telescoping, positive window length |
| `window_cost` | Sum of the first $M$ odd numbers and the range of the draw |
| `side_bound` | Angle range, monotonicity, ceiling, concavity bound and periodicity |
| `guaranteed` | Mean identity, endpoint action, side bound, unit input and upper weight bound |
| `repeated` | Both probability bounds and monotonicity of natural powers |
| `clean_guarantee` | Normalization of the clean input, injectivity of ordered register indices and the generic trial guarantee |

The multiplication form of the identity is valid when $p=0$ or $p=1$.
At either endpoint it loses information. The ceiling schedule requires
a positive lower bound, so it never includes the zero-success case.
There is no distinct fallback draw. The zero-round option already has
probability $1/M$ in the uniform distribution.

AI agent `/root/windowbound44` proved the scalar side bound.
[Graph extraction](WindowGraph.lean) starts from the cost, repetition
and clean application. It follows local values, stopping at imported
modules. The separate [semantic review](comparison.md) checks the
statements, without certifying the proofs or an implementation of
uniform sampling.
