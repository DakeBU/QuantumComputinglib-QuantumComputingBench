# A. Low-bit tree: independent source-first comparison

Reviewer: /root/dual_anchor_source_first. Verdict: **accepted** for the bounded five-declaration mathematical adaptation and its corrected local descriptions. Not an acceptance of the old registry binding, integrated reader, entire upstream library, costed state loader, or a purification seal.

## Chain of evidence

I first reconstructed the upstream contract from Git objects alone, before access to the receiving worktree or blind decoder. Fixed upstream: anthropics/formal-math commit `487d55985d80f85f6b749248c513ec43eae38336`, `lattices/proof/QL/Quantum/Built/Prepare/Grover.lean`, blob `6f39057d8b9a9766d530d0cc08aa64f32e19e0f4`, lines 28–72, 169–176; product-factor proof at 88–112. Phase-1 archive: `reviews/publication/lattice-reader-correction/source-first.md`, section A, raw SHA-256 `27e8745bf83d811a9784e23239ce4316f15d90ba545e27bd17c9af32de365ce6`.

Receiving source revision: `9e6c1789b936312d0bed2d052a02688d37a0cf7e`. I hashed the raw files, independently ran the registry's binding_digest over this worktree (including 144 production and 62 consumer Lean files), checked the five public names against the Library inventory, and compared the actual decoder bytes with the archived copy:

| Input | SHA-256 |
| --- | --- |
| QuantumBlockEncoding/LatticeRotationTree.lean | ee765d261707a1daea0b1a8ed1d0919169c86e307e653fad69ecad30fb8e8774 |
| ABEISTests/LatticeRotationTree.lean | 9367537feaa9e5dd7ea3b1c7ed22ce9b0494f178f09687de286b30d259ed87fa |
| docs/lessons/lattice-rotation-tree.md | 4be86dbe4d9c6c147b9c86ffb3c12bbceb70832fbfb6847ab1e4cf3e3cc4327f |
| Receiving binding_digest (not the historical registry field) | 5764909e3fd7f96f3779ec86bb12c05aebe686cd9562dc32304de64b2953a23b |
| packet-a.md | 7e4f92339e5b10cca509966973e2d8a37901a488bc7d228f7e40236dae1f1873 |
| decoded-a.md, exact text reviewed | c1cb1948edc14c1b1196486115adefc9b0abee0d3d7972c07976d8da6efbe319 |

## U / L / delta

| Slot | U: upstream | L: receiving Lean | Delta / judgment |
| --- | --- | --- | --- |
| target | Recursively signed real amplitudes are precisely the zero-ket product column. | Actual emitted circuit columns are compared entrywise in the common complex basis. A separate consumer targets the specified real table. | Same prepared-state mechanism; not an operator equality between libraries. The table corollary is local. |
| normalization | Root is one; each cosine/sine split preserves squared mass, also at zero amplitude. | Each tree has unit column mass. Only the normalized-target corollary assumes pointwise nonnegative f and Z = sum f² > 0, and uses f/sqrt(Z). | Two-tree comparison and list equality do not require a nonnegative or normalized table. |
| registers | Bit b is rotated after, and controlled by, bits below b; valid prefixes correspond to residues mod 2^b. | PrimitiveBasis b = Fin b → Fin 2. Lift old wires, control on Fin.castSucc, target Fin.last, zero-input column. | Same low-bit order via named wires, not an equality of integer encodings. Width zero gives the empty list and the unique unit amplitude. |
| oracles | Arbitrary real angles are given, not computed. | ExactAngle.eval may be an arbitrary real. The emitted primitive list contains RY/CX instructions, with no black-box angle or table-query gate. | A value-dependent mathematical definition does not give an algorithm, much less cheap coherent access. |
| ancillas_phases | Exact entrywise column; real signs possible. No global phase quotient, measurement, or ancilla condition in this ideal product. | n data wires only. The private reality lemma proves the full complex entry equals its real part, so comparison loses neither signs nor imaginary data. | No phase alignment, postselection, garbage, or discarded output; no general complex-target preparation. |
| error_success | Every used level and every label must be within ε; resulting sum of squared differences ≤ l ε². | Ordinary evaluated logical RY angles differ by at most δ, including at zero-mass prefixes. Both first columns have squared Euclidean distance ≤ n δ²/4. | Standard RY uses half angles; ε = δ/2. Not a gatewise rounding, operator norm, fidelity or success-probability guarantee. At n=0 the premise is vacuous. |
| resources | The ideal recurrence/product and state bound do not certify a supplier or gate cost. | The explicit enumerable table route retains local prepareCircuit counts 2^n−1 RY and 2(2^n−1−n) CX. | These previously proved counts are for this list, not an upstream efficiency claim or a charging scheme for angle computation. |

## Declarations, proof and correction

1. rotationTree (line 25) constructs a literal chronological list, not a synthetic state-valued function. UniformlyControlledRy.lean:193–212,260ff and PrimitiveSemantics.lean:18,116,380ff connect its exact block action, half angle, carrier, and execution order. entry_succ, column_succ and entry_real derive the signed real sibling recurrence for that very list from its lifted prefix and the controlled-last multiplication.
2. firstColumn_error_sq_le (147) uses the recurrence, last-bit sum equivalence, column_mass and split_error. The cross term is 2AB(1−cos(a−b)); the cosine factor is nonnegative, so even for opposite signs it is safe to replace 2AB by A²+B² before bounding it. Summing the two unit parent masses spends δ²/4 per level, and entry_real restores the complex norm. This transports the source proof topology without importing its matrix representation.
3. tableAngles (157) gives rational zero outside the used levels. At a used level it gives the prescribed splitAngle on the two entries of the appropriate marginal. RealAmplitudePreparation.lean:149–157,208–215 shows why zero angle does **not** imply an unused level or even an empty parent: (0,0) returns literal rational zero; (1,0) returns a real-valued angle evaluating to zero. For a used exact split, evaluated zero means right value zero and left nonnegative; unlike a zero pair norm this does not imply left zero. Arbitrary comparison angles have no such converse.
4. rotationTree_tableAngles (177) is equality of primitive lists for every real table, without normalization or sign hypotheses. rotationTree_congr ignores off-tree levels; induction shares the exact same marginal, lift and compiled UCRY as prepareCircuit.
5. normalized_target_error_sq_le (197) combines the two-tree bound with this list equality and the existing prepareCircuit_firstColumn; it does not silently upgrade list equality to a signed/nonzero-table target theorem. The consumer file exercises empty width and exact-angle error zero; I inspected it, not a new Lean build.

The actual blind decode agrees on all five declarations, including the finer distinction between a zero syntactic constructor and zero evaluated angle. Comparing commit 544f9d36 to 9e6c1789, only the two-line tableAngles comment changed in production. In ABEISBlueprint/Catalog/PaperAndExamples.lean the tableAngles synopsis/note changed; in web/library/declarations.json its synopsis/note and the preceding theorem's lookahead preview changed. The proof bodies, declarations, tests and lesson were not changed by that correction. The corrected comment, these generated surfaces, lesson and mathematical record descriptions agree; no remaining wrong converse found there. At this review snapshot the registry still contained the stale binding 5cd08b405a8323afd1f0812bb0b4f42b4e7c3d4240037c72536d29ad3e321841: refresh the evidence and validate it separately. This comparison is not itself a publication-gate run or a live-site audit.
