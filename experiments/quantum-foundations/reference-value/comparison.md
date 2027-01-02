# Independent comparison

**Verdict — match on all four claims.** I found no extra hypotheses,
weaker conclusions or unresolved differences in the boundary cases.

The formalizer `/root`, decoder `/root/decode38` and comparator
`/root/compare38` are separate AI agents in the same model family.
As comparator I read the three files below and the five linked
definition files. I did not inspect implementations or check proofs.
Shared model biases remain possible.

| File | SHA256 |
| --- | --- |
| `CONTRACT.md` | `adde078af90816128add5b5273a7fecc4ded0853f6cc45601ab8bebad061d540` |
| `INTERFACES.md` | `0d062589de9608b3773a3af275551418f1c35837b672c5863a3bfa3b9f1a1a16` |
| `decoded.md` | `c42751ceb3ad5a0ea7c17c4b164790b82e7a6bc3d2c4ec411abba8e08d8eb271` |

Both accounts use system-first indexing, two CPTP maps, the first
channel's prior in $[0,1]$, one shared input and a joint binary test.
The readout retains the reference. The fixed-input optimum is the
inherited interpretation of the score for unit vectors.

1. `same_value` requires equality of the full system marginals.
   Reference sizes are unrelated. The score keeps its constant term
   for arbitrary vectors, giving $1/2$ for zero vectors.
2. `rank_ceiling` asserts that the two sets have exactly the same
   real upper bounds. Outcomes at $r$ allow mixed inputs. The other side uses
   unit vectors at dimension $d$ with system marginal rank at most $r$.
   If $d=0$ or $r=0$, both conditions are vacuous.
3. `budget_values` gives attained maxima for $d>0$ and $0<r\le s$.
   The first is at most the second, with equality when $d\le r$.
   Earlier equality remains possible.
4. `saturation_witness` takes any actual maximum at dimension $d$.
   For positive $d,r$, attaining that optimum at $r$ is equivalent to
   existence of one unit maximizing vector at dimension $d$ with
   marginal rank at most $r$. There is no upper limit on $r$ or
   rank condition on mixed maximizers.

The prior endpoints allow perfect constant guesses whenever inputs
exist. No separate output positivity assumption is needed since trace
preservation excludes $f=0$ when $d>0$.
