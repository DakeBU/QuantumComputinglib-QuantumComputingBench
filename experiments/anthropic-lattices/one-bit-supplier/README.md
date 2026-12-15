# Can the prefix table be eliminated for this distribution?

**Experimental · proved_locally.** This is a worked specialization of the
[conditional-mass route](../../../website/research/state-preparation-wiki.json),
not a public Lean module, QA item, lattice Gaussian sampler or claimed novelty.
The [sealed construction](Contract.md) is the source of the mathematical
problem. Its upstream link is the cumulative-weight *interface*, not the
one-bit shortcut. The [local comparator](../../../QuantumBlockEncoding/LatticeCDF.lean)
and [its attribution](../../../research-wiki/external-lean-libraries/anthropic-lattices/README.md)
retain their original license and scope.

## The idea

Read from the most significant bit. Toss a fair coin unless the previous
output was one; after a one, emit zero. For three bits the probabilities of
000 through 111 are (1,1,2,0,2,2,0,0)/8. They are **not** uniform on the
allowed strings. With three wires the two legal words 001 and 100 already
distinguish an endianness error.

To see what the circuit must do, consider a prefix of probability p.
If its last bit is zero, its two children each need amplitude √(p/2).
Otherwise they need √p and 0. This rule also holds at p = 0. It avoids a
division by an empty parent's mass. The full bisection circuit can choose
a different rotation there. It is their prepared columns that agree.

**Why the input matters.** For g=4 and input 1100, inspect output 1101.
Along the prefix 110 the first bit contributes 1/√2; the next two bits
remain 1 and 0. The last bit sees predecessor 0 in the shortcut and
splits, giving amplitude 1/2. In the full-prefix rule this parent has no
probability in the prepared state, so its last rotation is zero and the
entry is 0. The numerical scope probe in [replay.py](replay.py) compares
the loaded list against an independent ideal prefix calculation at both
inputs. This discriminator is not a Lean theorem about other columns.

| Step | Input → output | Evidence |
|---|---|---|
| Integer endpoints | One prefix address → adjoining endpoints scaled by 2^g | [window_ok, cdf_ok, child_law](Endpoints.lean) |
| Local split | Predecessor and fresh zero → preserved predecessor and its coherent child | [stage_action, branch](Column.lean) |
| Assembly | Prefix amplitudes → all complex amplitudes in public wire order → same column as bisection | [prefixes, column](Column.lean) |
| Counts | Actual placement and instruction list → logical tuple | [counts, resources](Endpoints.lean) |

All named experimental results use the prefix
`QuantumBlockEncoding.OneBitSupplier`. The [interface](Statement.lean)
and [consumer](Check.lean) keep the four target types explicit. Neither
a unitary equality nor a certified lower bound is inferred.

For g ≥ 1 the reference uses 2^g−1 RY and 2(2^g−1−g) CX. This list uses
2g−1 RY and 2g−2 CX on the same g wires, depth ≤ 4g−3, no work qubits,
oracle calls, measurements or postselection. Width zero uses no gates.
At g=8 the reference is 255 RY + 494 CX and the shortcut 15 RY + 14 CX.
These are exact logical counts at one matched input and gate model.

**Classical accounting.** For a valid endpoint query the recursive evaluator
uses one ancestor per level; all endpoints fit in g+1 bits by `window_ok`.
Shifting an address, testing parity, doubling and adding at most g+1 bits
cost O(g) bit operations per level with elementary binary arithmetic.
Thus an explicit stack with whole operands per level takes at most O(g²)
bits and O(g²) bit work for the dyadic endpoint pair, **before** rational
normalization. No table is stored. The circuit emitter never calls this
evaluator. The recursive Lean list builder traverses earlier gates at each
lift, so a linear emitted length is not evidence of linear generation time.
The gate parameters reduce to fixed multiples of π and the wire addresses
need O(log(g+1)) bits. This accounting is mathematical analysis; emitted
length, endpoint bounds and logical costs have Lean proofs, not stack usage,
Lean runtime, QASM bit error or Clifford+T synthesis.

## Reproduce

Use a full checkout containing `e6877e48176608d5791c9d348e19a119104c172d`,
the unchanged library inputs, the pinned toolchain and the Python environment
in [Screen.md](Screen.md). From the repository root:

```sh
lake build QuantumBlockEncoding.LatticeCDF QuantumBlockEncoding.PrimitiveDepthBound
lake env python -B experiments/anthropic-lattices/one-bit-supplier/replay.py
```

The [driver](replay.py) checks the seal, source bindings and actual direct
import providers, builds fresh experimental objects, consumes the four
propositions and audits their ordinary axioms. [Trace.lean](Trace.lean)
then serializes the actual circuit list. [The independent screen](screen.py)
compares the QASM replay with the coin law, not with the recurrence used
in the proof. Full library/website admission is separate.

[Source topology](Topology.md) · [independent topology audit](TopologyReview.md)
· [blind interface](neutral-17/Packet.md) · [independent reconstruction](neutral-17/Decoded.md)
· [source-first comparison and common-blind-spot audit](SourceReview.md).
The neutral labels Q17 and B0 replace the local experiment and comparator
names. A future production module needs a new binding and reviews; this
experiment does not change the official graph, curriculum status or QA split.

## Recorded handoff

Trial `cdf-one-bit-v1-923a4142`, code `923a4142889c565d7db6629649ab4c9c4fdc5e98`:
the focused Lean 4.33.0 replay passed. All four roots reported only
`propext`, `Classical.choice` and `Quot.sound`; the fresh trace matched
[the finite screen](Screen.md), including the four negative controls.
The nonzero-input scope probe also passed. These are not a library-wide
gate. The original column and gate list are retained as comparator.

Direction: replace full prefix control with the previous wire, under the
specific law above. One independent finite-screen worker tested export and
phase, distinct from the symbolic work. Three different audit roles covered
topology, blind decoding and source-first comparison. Process memory:
`QBE-PM-LOW-TOKEN-CONTROL-PLANE`, `QBE-PM-VERIFIER-SEMANTIC-LEVEL`,
`QBE-PM-DENSE-CHECK-SMALL-INSTANCE`, `QBE-NK-QISKIT-ENV-PREFLIGHT`.
Failure class for the stated target: NONE. An unrestricted unitary substitution
is not supported. No competing fast route, performance ablation or per-worker
token counts. Next: production binding and reader review, then a separate
costed finite-alphabet refinement. Purification pending.
