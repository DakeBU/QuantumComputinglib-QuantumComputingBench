# When is a finite quantum state pure?

For a positive semidefinite complex matrix $ρ$ with trace one,
[Purity.lean](Purity.lean) proves the equivalence of three properties.

1. $ρ$ is an extreme point of the set of density matrices under real mixing.
2. $ρ$ has complex rank one.
3. $ρ=ψψ^†$ for some unit column $ψ$.

The first and third properties are equivalent even if the input is an
arbitrary square matrix. Either one implies state membership. Rank alone
does not. The [contract](CONTRACT.md) distinguishes the textbook directions
from the additional implications proved here. These are staged proofs
outside the production library. Admission, reader review and any benchmark
use remain separate decisions.

## Proof

The earlier [two lemmas](../FirstSlice.lean) supply positivity, trace one
and idempotence for a unit outer product. The spectral theorem in Mathlib
supplies orthonormal columns $v_i$ for a density matrix. Write
$P_i=v_i v_i^†$ and $ρ=∑_i w_i P_i$. The eigenvalues are nonnegative,
sum to one and have support size equal to the rank.

**From extremality.** Choose a positive weight $a=w_i$ and set
$R=∑_{j≠i}w_j P_j$. If $1-a=0$, positivity and zero trace force $R=0$.
Otherwise $ρ$ is a strict mixture of $P_i$ and $R/(1-a)$. Extremality
forces $ρ=P_i$. This uses no division at zero.

**From a unit vector.** Let $P=ψψ^†$ and $B=I-P$. Suppose $P=aX+bY$
for density matrices and strictly positive real weights summing to one.
The trace of $BPB^†$ vanishes. Both summands have nonnegative trace after
the same transformation, so $\operatorname{tr}(BXB^†)=0$. Expand $X$
in unit projectors as above. For each positive weight the trace of
$(BP_i)(BP_i)^†=BP_iB^†$ must vanish. Hence $BP_i=0$ for those indices,
so $BX=0$. Taking adjoints gives $PX=XP=X$. Now
$X=PXP=\operatorname{tr}(PX)P=P$. This proves the endpoint condition.
Exchanging the endpoints gives the corresponding conclusion for $Y$.

**Rank.** If there is just one nonzero eigenvalue it equals one, giving
the unit vector. In the other direction the outer product has rank at most
one. Trace one rules out empty spectral support.

## Dependency and review evidence

| Role | Evidence |
| --- | --- |
| Earlier direction | [Formal input](../FORMAL_PACKET.md), [blind reconstruction](../decoding.md), [source comparison](../comparison.md) |
| Three equivalences | [Formal input](INTERFACES.md), [blind reconstruction](decoded-purity.md), [source comparison](review-purity.md) |
| Compiled expressions | [Exporter](ProofGraph.lean), [content and graph digests](binding.json) |
| Application and boundary cases | [Lean checks](PurityChecks.lean) |

The two pairs of independent agent reviews concern statements. Neither
decoder saw the source. Each comparison used the corresponding decoder
output and the rendered source pages. A separate read of the new proofs
checked the hypotheses and the zero-remainder case. No human approval,
fresh PDF byte verification or canonical publication verdict is implied.

The compiled proof of `extreme_iff_rank_one` uses `extreme_iff_vector`
and `rank_one_iff_vector`. Both reach the same spectral expansion.
The extreme-point argument reuses both earlier roots. Its mathematical
spine is spectral decomposition, selection of a positive component,
and support restriction by positivity. The count of Lean references does
not measure the length of that mathematical argument.

The last implication used in the measurement application requires the
single recorded clean branch of the [signal calculation](../../quantum-foundations/measurement-instrument/SignalInstrument.lean),
an outer-product input **and** strictly positive branch weight. Under
these conditions the normalized branch has rank one and is extreme.
The application is an example, with no claim about zero-weight branches,
unobserved mixtures, physical implementation cost or categorical transport.

## Reproduction

From a trusted checkout with the pinned toolchain and packages, run

```sh
lake build QuantumBlockEncoding.ConcreteSemantics Mathlib.Analysis.Convex.Extreme \
  Mathlib.Analysis.Matrix.PosDef Mathlib.LinearAlgebra.Matrix.Rank \
  Mathlib.Tactic.LinearCombination
lake env python3 -B experiments/qit-first-slice/purity/replay.py
```

The command verifies the input lock, recompiles the experimental files
in a temporary directory with warnings fatal and emits the graph on standard
output. The six new examples exercise zero dimension, wrong trace,
a maximally mixed qubit, the conditional branch, a rank-one non-Hermitian
matrix and a normalized relative phase. The earlier six checks also run.

Each row names a declaration and gives the direct constants used in
its type and compiled value, separately, via Lean's `getUsedConstants`.
Edges point from the row to its references. Projection structure labels
are not counted as constant expressions. Traversal follows value edges
in `Purity` and `FirstSlice` only. The additional `clean_conditioned` row
checks the earlier signal dependency independently. The axiom check uses
Lean's transitive collection. The verifier requires the three standard
axioms for each observed declaration, exact module ownership, reachability
and the complete graph digest. This is a bounded observation, with no
claim of minimality, semantic equivalence or graph-wide coverage.
