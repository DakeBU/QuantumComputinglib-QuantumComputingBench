# Q17 | Source and semantics review

Reviewer: `q17_source_review` (Codex, independent source reader).

**Verdict: PASS for the experimental WIP's four sealed mathematical targets.**
No source/statement mismatch or extra premise found. This is a static review,
not a build attestation, production promotion, or claim about upstream costs.

## Reconstruction before reading the candidate

I read the contract and the pinned Grover excerpt first, then the committed
statements, proof sources, checks, trace emitter and relevant library definitions.
Only then did I compare the neutral packet and decode. I used no prior verdict.

The source requires one law for *every* natural width, including the empty word.
Starting at mass 1 and predecessor 0, read the public bits from high to low.
Appending s to prefix r produces 2r+s. On even r split the mass equally; on
odd r keep it all on s=0. This applies even to zero masses. Require ordered
adjoining integer windows for all natural indices, a nondecreasing rational
left-endpoint function from 0 to 1 with a constant tail, and the **nonnegative
real-root convention** in every complex entry of the zero
input column. Implement the specified placed list on the output wires alone,
including the stated logical counts and depth bound.

At Grover lines 340–358, `ideal_bisection_mulVec` quantifies over q, g and
rational F with monotonicity and strictly positive total. It specifies
the square root of the ratio (numeric-label increment)/(root
increment), on input ket 0. The local comparison is by that formula, with
total 1, not by identifying upstream `Bits` and local wires definitionally.
The neighboring approximation and staging results supply no premises or
resource conclusions here. The local predecessor law is a specialization
from the contract, not a theorem stated by Grover.

## Independent checks of the law

For a window [L,U] let w=(U−L)/2^b. The midpoint rule gives widths
(U−L,U−L) or (2(U−L),0) over the doubled denominator. Siblings share their
midpoint; the gap to the next pair vanishes by doubling the old shared
endpoint. The root's degenerate tail doubles to [2^g,2^g] for all r≥2^g.
Thus adjacency identifies w with the forward CDF difference. The left
child starts at the old scaled left endpoint, so F_(b+1)(2r)=F_b(r).
Iterating gives F_g(r·2^(g−b))=F_b(r) for b≤g. This checks independently
that the reference's *fixed final-width* intervals carry exactly the
new route's *variable prefix-width* masses.

At width two, 00 and 01 each have mass 1/4; 10 has 1/2 and 11 has 0.
An endian reversal would exchange the unequal middle weights. At width
zero the empty list gives amplitude 1. These checks use the source law,
not agreement of two implementations sharing the same compiler.

## Side-by-side audit of shared failure modes

| Risk | New route | Local reference route |
|---|---|---|
| Hidden inputs or weakened scope | `window_ok` ranges over every natural r; `cdf_ok` is global. `child_law` covers all b,r and both bits. `column` covers every x : Fin g → Fin 2. All four targets quantify over g without a lower bound or hypotheses. | `LatticeCDF.ideal_firstColumn` requires monotonicity and F(0)<F(2^g). Both follow here from `cdf_ok`, including g=0. No free distribution, positivity of every branch, precision parameter or externally supplied table survives. |
| Address or wire mismatch | `index_step` interprets the newest chronological bit as the low prefix bit. Stage b>0 uses internal control b−1 and new target b. After placement they are g−b and g−1−b. Stage 0 targets g−1 when present. | `address_snoc` has the same radix recurrence. At depth b<g, `rotationTree` controls on all b old wires in chronological order, with new target b. Right-child interval number 2r+1 has length 2^(g−b−1). No nearest-neighbor claim for this route. |
| Opaque multiplexor or reversed time | First a single RY(π/2); then the one-control compiler takes half-sum and half-difference of (π/2,0). Both evaluate to π/4. The time order is RY, CX, RY, CX on the same target with the same control for both CXs. | With no controls emit one RY. Otherwise recurse on the tail with half-sums, emit head CX, recurse with half-differences, emit head CX. Tables use exact real angles 2 arcsin √(R/P), not a finite-precision executable oracle. |
| Wrong sign, phase or branch | For A=RY(π/4), control 0 gives A², control 1 gives XAXA=I. `fair`, `branch` and `prefixes` multiply the parent amplitude by the first-column entry, never divide by it. The explicit root equality is independent of the comparator conclusion. | `weighted_children` handles P=0 via both child masses being zero. Lean rational 0/0 gives 0 in the angle expression. Otherwise R/P lies in [0,1], so both first-column entries have nonnegative sign. `prefix_column` carries the total normalization through the induction. |
| Hidden work wires, oracle or success condition | Only g output wires, rational multiples of π and CX. No CDF evaluation in the list; the remembered bit is an output. No inverse call, measurement, success test, ancilla or garbage. | Same typed g-wire list, with F used to **define** the mathematical angles. No work register or query instruction. This says nothing about providing those real constants at finite cost. |
| Under-counting | For h=max(g−1,0), exact counts g+h RY, 2h CX, g+3h list entries; depth ≤ g+3h and zero oracle calls. All vanish for g=0. | Per layer b: 2^b RY and 2(2^b−1) CX. Summing over b<g gives 2^g−1 and 2(2^g−1−g), as in `reference_gate_counts`. These count this unoptimized emitter only. No strict gain at g=0,1,2. |

Shared definitions checked directly: `primitiveBasisLEEquiv_succ_value`
reads wire 0 plus twice the tail index. Lifting preserves numbers and acts
as identity on the fresh bit. `PrimitiveWireRename` maps each operand and
reindexes **both** matrix boundaries; reversal is involutive, fixes the
zero label, adds no SWAP and does not reverse time. Later gates multiply
on the left. CX permutes a column to its target-flipped row iff control
is one. `standardRyMatrix` has rows (cos,−sin), (sin,cos) at half angle.
The exact complex circuit evaluation, not a phase-adjustable program,
is unitary by `evalPrimitiveCircuit_unitary`. The shared block/lift
multiplication selects exactly the old prefix with fresh bit zero.
The depth fold advances the maximum touched-wire depth by one; the
library bounds the resulting global maximum by list length. Oracle and
pure-ancilla resource fields are zero by construction for *all* primitive
lists, so those fields alone would not exclude implicit classical work.

**Scope check by counterexample.** At g=4, prefix 110 has zero prepared
mass but is even. The shortcut rotates the last wire by π/2 there; the
reference uses 0. In fact on input 1100 (MSB first), the first three
stages give prefix 110 amplitude 1/√2 in both: choose high bit 1, then
the two controlled identities leave bits 1 and 0. Thus the 1101 output
entry is 1/2 versus 0. This does not affect either all-zero input column.

## Packet, decode and definition integrity

The UTF-8 LF digest of `Statement.lean` matches the contract seal. Removing
the two imports and following blank line, renaming OneBitSupplier to Q17
and LatticeCDF.circuit to B0.circuit reproduces the packet's Lean block
byte-for-byte. Each of the four `Check.lean` example types matches its
corresponding target verbatim and applies the named theorem at g.
The library tree, manifest and toolchain show no change between contract
base `c5d9d26e6aaf38cce385e0e16677f5be8c6068d1` and the reviewed commit.

The packet's imported conventions agree for these terms. The decoder's
packet digest matches. Its four propositions preserve the binders,
conjunctions, casts, zero cases, normalized endpoints and one-sided depth
bound. The examples through width three and positive-support description
follow by the mass recursion. Its “rational angle label” here means
`piRational`, not the library's distinct `.rational` constructor.
B0 denotes the local adapter, not the upstream approximation. The packet
does not encode the separate comparator counts or production exclusions
as targets; their absence from the four reconstructed statements does
not weaken the seal.

## Unresolved issues and boundaries

No unresolved semantic discrepancy within these targets. I did not
build, replay the kernel, inspect axiom output, or run traces.
`#check` and `#print axioms` are commands, not evidence of their results.
`Trace.lean` maps the placed list for widths 0 through 8, accepting only
CX and reducible π-rational expressions; it is not an all-width proof.
The bit bound follows from endpoints ≤2^g and the denominator 2^g;
one parent per recursion is visible in `window`. Neither is a certified
bit-operation, storage, or emitter-time analysis. No optimality, finite
alphabet synthesis, hardware, full-unitary equivalence, lattice-Gaussian
application, upstream speedup, novelty or admission follows.

## Reviewed input identities

SHA-256, UTF-8 with CRLF normalized to LF; retain final newlines. The
excerpt includes the LF on line 358. Bare experiment names are relative
to this directory at `e6877e48176608d5791c9d348e19a119104c172d`;
library paths, toolchain and manifest are relative to that repository's
root. `Grover.lean` is `lattices/proof/QL/Quantum/Built/Prepare/Grover.lean`
at anthropics/formal-math `487d55985d80f85f6b749248c513ec43eae38336`
(whole blob identified; only indicated lines reviewed). `neutral-17/`
identifies the separate comparison inputs.

```text
c59864d886588da04f724caf569fb74370b089b99973850138826f662716f267  Contract.md
dfa21d8cc7736dfbe9df6acedd85ba38dfcd5fd466d8cd23f2f20617dcea8cf4  Grover.lean
5c101ecbae7fd3421a12c2d07ddd17f600cd9778b6803f974aad0e089c928a11  Grover.lean:340-358
f2cc052f48c0585aa69cf89c1cd90af0471858b94ebf9c20e965290f4bc8801a  Statement.lean
18340d840acd331fcad0ba419e9efbf449761da32713103428e80b13bea6a132  Endpoints.lean
96048b39ca32089bf8bc03140b5176624a738cf2607852bebecebaf83d812c9c  Column.lean
bcc2f707f61a9014622f1c07d0a933eda8f3c82027b3183ca8f80dab5cbd7f13  Check.lean
ac363e4a5443bd4797b5d9e8f1864e57706a756866f18b82ca380ee3e8a3c257  Trace.lean
c7e76d91c7fcfd844177f99c0399a3465a7d8360d3a522acb5d4c4e2f8277894  QuantumBlockEncoding/Core.lean
d7d939aa5e74965a28a3835750aa7ca5fa27aeeb0ef14ad1f5555cbf6279e09d  QuantumBlockEncoding/Resources.lean
aa51d33a6ca788b17879e1d88030b525f4f035c97d74588636ccf25f8c04b843  QuantumBlockEncoding/Robin/ComplexLCU.lean
d5019ef58ce1ce65664d2a40979cdd652ca691c94743532c59dfe18cf2036d4c  QuantumBlockEncoding/PrimitiveCircuit.lean
fd31cfd12a5ed193608b0f666ee1e990981f36b45182fc34dd0fc2db1cf62b16  QuantumBlockEncoding/PrimitiveDepthBound.lean
a68955f9dbe0e951c2751fcd14c535c28da7c8bcac75787b0005808b951f28de  QuantumBlockEncoding/PrimitiveSemantics.lean
00672a2bc6aab0861bf9dfed3eab651d3b649d3c5386d6f6ca8374e012e366ed  QuantumBlockEncoding/PrimitiveBasisLE.lean
78d1aed9bb4068bcee138b665bd93a389463bbb591108837758a6d80752a1cf1  QuantumBlockEncoding/UniformlyControlledRy.lean
3c1c145a5262b85159bcead1997ec87875184ac06dfe4da8a6595ae063e434f7  QuantumBlockEncoding/RealAmplitudePreparation.lean
9f9b653ddda82a40bc9eafde31f6c932f59f631c03bfe24fbdc282acb8307727  QuantumBlockEncoding/PrimitiveWireRename.lean
2b7d16226ae2ebf09f5ead27572af52d75f37b0e1e7a8133bd2f0ee42d3a82e4  QuantumBlockEncoding/TensorTrainWord.lean
ee765d261707a1daea0b1a8ed1d0919169c86e307e653fad69ecad30fb8e8774  QuantumBlockEncoding/LatticeRotationTree.lean
a1d8e9069b09a9a58e25155b6dda0024d64afe7ecb300e9f54663c441a078be5  QuantumBlockEncoding/LatticeCDF.lean
302cd63c54178885b89e669f33b38f12f4dd7ae7e5cac537b3203e3768d8fb2b  lean-toolchain
510171e8214a2ac5e00f16c1bf92ad474d2de42c4cd2dc2b3d411272f7b58763  lake-manifest.json
7b2e33c8f06cf6dec434019f15545227004aa0233562b86b766f7e64a5e0b15a  neutral-17/Packet.md
56d69140eb765b7ec19adcd18fd3bee42bf3129e480e54d4fc43625eefb3ade8  neutral-17/Decoded.md
```
