# Lattices source-first intake: quantum preparation and sampling

Status: bounded static source audit, not a build/replay certificate or independent topology approval.

## Pin, provenance and scope

- Repository: `anthropics/formal-math`, commit `487d55985d80f85f6b749248c513ec43eae38336` (read-only HEAD checked).
- All paths below are relative to that commit's `lattices/` directory. Stable URL prefix: `https://github.com/anthropics/formal-math/blob/487d55985d80f85f6b749248c513ec43eae38336/lattices/`.
- Paper 1 front matter (PDF page/printed page 1): author **Anthropic**; title **Galactic quasi-polynomial quantum algorithms for integral and module lattices**; date **November 2026**. The PDF metadata agrees on author and title. No individual author names are supplied there.
- Toolchain read: `leanprover/lean4:v4.34.1`; `lakefile.toml` pins Mathlib to `d13f23b723b8a846827a245b89c10fc7d3f11612`.
- Read the contribution repository's AGENTS, HARNESS, proof-digestion, theorem-publication and evidence-routed-memory protocols before source intake. Source topology was reconstructed without reading any proposed ASPBE implementation.
- No upstream tactics, macros, scripts, builds, programs, Comparator or evaluation commands were executed. Only file inspection, PDF text/render inspection, SHA256 and read-only Git pin checks were used. No canonical repository file was changed.
- Primary mathematical coverage: Paper 1 A.3-A.4 (printed pp.250-253), Construction B.1 and Proposition B.2 (pp.253-255), Lemma 34.2 statement/context (p.211), Appendix E (pp.267-268). Pages 252-253 were also rendered and visually inspected. The title page was text/metadata inspected.
- Definition/proof substrate inspected: the specific CryptoDefs, PaperDefs, QLStatement, Ket, Prepare and Prob/Sampling files anchored below. This is not exhaustive coverage of all four papers or every upstream declaration. Paper 2 preparation was inspected only at named-program entry points; papers 2-4 are not independently paper-audited here.

### Whole-file SHA256 bindings

| Path | SHA256 |
| --- | --- |
| `README.md` | `8410117defe83eab068c02d9b60d227860bded92362aff48f4bcfcd30d3d835e` |
| `docs/departures.md` | `9a9b8594671d4c0e387b15eabbaa21760c0e88179043d40ce10501e9d39da672` |
| `proof/QL/Quantum/Built/Prepare/Grover.lean` | `ccb9b95cf3757c45ed8a983bd8da452b86d1507be22b4fbcdd7fd5807701f7a1` |
| `papers/01-quasi-polynomial-quantum-algorithms.pdf` | `7b71950d47bea41760b3e32908c7f90f470074d2d8e289c5daec01c139559b22` |

These hashes bind full raw files, not extracted snippets. The selected error declaration is `QL.sum_amps_sub_sq_le`, lines 46-72 of the bound Grover file, with its carrier definition at lines 28-30 and normalization at lines 36-43.

## What the source actually asserts

### Machine and trust boundaries

- `CryptoDefs/Foundations.lean:16-19,25-29,61-87`: classical random access controller, fixed 64-bit words, natural-number addresses, six elementary gates, no quantum-addressed memory. Arithmetic on one word (including multiply/divide) costs one step.
- `Foundations.lean:89-111,130-146,162-180`: qubits are finite density matrices indexed by `BitVec`; extension puts fresh qubits above the low bits, partial trace keeps low bits; gate qubit j is bit j; CNOT control is bit 0, Toffoli controls bits 0 and 1.
- `Foundations.lean:184-205,223-225`: classical/coherent oracle widths and prices are supplied by `Arity`; `qprice` and `qdepth` are chosen contracts, not derived physical implementation costs. Classical call cost includes query/answer words plus price. Coherent oracle is a fixed classical function implemented as XOR into an output register (`oracleAt`, lines 121-124), not an arbitrary matrix oracle.
- `Foundations.lean:378-382,655-662`: address copy/load costs are charged, along with program text length and start parameter words. Unhalted/time-exceeding branches have weight zero. `CryptoDefs/Complexity.lean:24-31` explicitly warns about literal advice precomputation and RAM lower-bound artifacts.
- `PaperDefs/Common/Programs.lean:253-257`: `QuantumTime` is all-branch halting and time/qubits bounded by T, with specified output probability. This differs from merely having enough successful branches under a timeout.
- `PaperDefs/P01/Cases.lean:82-102,494-499`: `ModuleLWETheorem` chooses ONE program and constant before all ranks; for every rank >=1 and eventually powers of two n (threshold may depend on rank), every noise>=1 and q in [11 rank noise^2 n,2^n], all but fraction 2^(-n/(240 rank)) of square A have success >=2/3 on EVERY allowed secret/error instance, within 2^(c rank^8 log2(n)^2) machine steps. It does not say all matrices, every finite n, standard ML-KEM parameters, or practical time.
- The repository contains source statements plus proof entry points, not merely abstract README claims. However static inspection does not independently establish the advertised axiom closure or replay success. README:56-62 accurately makes statements/definitions/checkers part of what readers must trust and warns that compiling tactics executes code.

### Shared preparation semantics

- `PaperDefs/Common/Circuits.lean:34,60-66`: bit-j/qubit-j convention; first circuit gate acts first (matrix product reverses temporal list order).
- `PaperDefs/Common/Circuits.lean:175-185`, `QL.Prepares`: low data qubits hold signed two's-complement integer coordinates in blocks of 64*kappa bits; higher ancillas target zero. Error is Euclidean amplitude distance INCLUDING the target probability outside the finite representable range. No global phase is silently quotiented.
- `proof/QLStatement/Base/Tie/Circuit/Applied.lean:23-43`, `QuantumCircuit.AppliesOn`, `BuildsOn`, `Builds`: one unitary circuit for all admissible input contents, input register preserved, final external workspace zero. Writer time and circuit size both bounded by T. The condition is vacuous for an empty admissible input type; concrete consumers must exhibit inputs.
- Same file:61-66, `StateNear`: injective embedding into the target carrier and a bound on every finite partial sum of squared error after zero extension. This covers infinite integer-carrier tails rather than ignoring overflow.
- `proof/QLStatement/Base/Tie/Circuit/Gates.lean:52-56`, `Approximates`: initialized-ancilla subspace operator approximation for ALL input vectors, with no implicit global phase. `proof/QL/Quantum/Uniform/Near.lean:28-30,74-78,123-128`, `Ket.Near`, `Apx`, `Apx.Good`: actual/ideal maps, both isometries, nonnegative error, initialized-ancilla approximation. It is not a projected-block/normalization-alpha definition of block encoding.
- `proof/QLStatement/Base/Machine/OverGates.lean:18-23`, `GateSet.OverAll`, and `proof/QL/Named/Gates.lean:18-30`: admitted gate sets may use gate-dependent finite tables/kits and constants chosen before inputs; a distinguished concrete gate set has closed data. This is not a free uniform compiler whose constants are independent of the chosen gate set.

## Source mathematical construction topology

This topology comes from the paper itself; upstream Lean files below locate corresponding evidence, not the reason for choosing the topology.

### A.10: reusable coherent rotations and outcome error

1. A.8 fixes elementary gate/circuit and uniformity conventions (p.250); A.9 fixes fresh executions, input-independent gate sequence, controlled computations and uncomputation, norms, global phase convention, and finite integer registers (pp.251-252).
2. A.10(a) uses Bennett reversible evaluation; in-place bijections additionally require an algorithm for the inverse. Compute F, erase its original input through F-inverse, then swap. This is not free coherent evaluation of an arbitrary classical callback.
3. A.10(b) decomposes a dyadic-angle controlled rotation/phase into bit-controlled `U X U^-1 X` factors. Approximate U up to phase, use the inverse of the SAME word, so its phase cancels. Each factor gets epsilon/j error. Solovay-Kitaev in the cited vMW12 form supplies short words; the source's proof also needs classical angle/word computation.
4. A.10(c) bounds statistical outcome distance by sqrt(1-|inner|^2), then by vector norm difference.

Corresponding anchors: `proof/QL/Quantum/Built/Prepare/Phase.lean:41-73` (`Ket.twist`, private phase-cancellation bound), `Word.lean:102-130` (near compiler, explicit word length <=9(n+1)^6*193546, polynomial writer), `Angle.lean:241-298` (`angleOf`, computed angle error, `good_rotTo` with 16/2^q), `Quick.lean:30-64` (`Means.quick`), `proof/QL/Ket/Measure/Measurement.lean:78-114` (`Measurement`, `tv_le_sqrt`, `tv_le_norm`). Original cited works were not re-audited here.

### A.11: structured Gaussian preparation, with an intrinsic error term

The statement (p.252) has rational Gram G and rational a^2,s^2, rank m>=1, 0<epsilon<=1/2, a,s>0, exp(-pi*a^2)<=1/(24m), and s>=a*||GramSchmidt_i||. Gram/a^2/s^2/epsilon have <=beta bits in total. Output approximates the normalized lattice Gaussian square-root state with clean ancillas within `5m exp(-pi*a^2)+epsilon`; construction is polynomial in beta, a^2 and log(1/epsilon).

The proof (p.253) is an AND composition:

- Rational triangular Gram-Schmidt data factors each Gaussian coordinate conditionally on higher coordinates.
- Scale potentially exponential widths by powers of two: z_i=2^k_i y_i+u_i, effective width in [a,2a), k_i polynomially bounded; uniformly superpose u_i.
- Ideal sequential conditional Gaussian preparation, including reversible replacement of (u_i,y_i) by z_i and uncomputation of the centers, produces p(z), not exactly the target q(z).
- Poisson bounds on one-dimensional coset masses bound ratios p/q and their square-root-state error by 5m exp(-pi*a^2).
- Truncate each conditional coordinate to a 2n0-element window, approximate its positive weights by rational numbers with controlled RELATIVE error, and pay omitted tails. This contributes <=epsilon/2.
- Grover-Rudolph conditional rotations prepare the finite rational-weight states. Zero parent mass means angle zero. Computed angles, controlled Hadamards, and synthesized rotations contribute the other <=epsilon/2.
- Prove bit lengths and finite register support bounds, rather than charging exponential-width enumeration as polynomial work.

Statement anchors: `proof/QLStatement/P01/Lemmas/States/PartOne.lean:25-33,69-75`, `KleinInput`, `SuperpositionCircuit`. The writer and circuit-size bound is `(beta+ceil(a^2)+2)^C`. It is polynomial in the VALUE a^2, not merely its binary length. Its error guarantee is phase-fixed (stronger than A.9's permission).

Circuit-text anchors: `proof/QLStatement/Base/Routines/Klein.lean:23-40,79-106,114-152`. These explicitly contain scaling, uniform u, conditional center, write/erase, finite table generation, precision and coordinate order m-1 down to 0. Proof entry: `proof/QL/Named/PartOneStates.lean:27-28,42-44`, `superpositionWriter`, `superpositionCircuit_named`; statement-to-lattice bridge `proof/QL/P01/Part1/Tools/Circuits.lean:51ff`, `Part1.superposition_lattice`.

### Lemma 34.2 / Appendix E: arbitrary precision is a different sufficient route

Lemma 34.2 (p.211) has the SAME Gaussian input/width conditions but error epsilon alone. Appendix E pp.267-268 provides the additional mechanism; it is not licensed by A.11 alone:

1. Modify A.11 to upper rational weights v_y and a center-independent envelope V_i; prepare the normalized finite conditional coordinate and an acceptance flag with probability sum(v_y)/V_i. Uncompute table data.
2. In the all-zero flag projection Pi the conditional normalizers cancel. Bounds on truncation, rational relative error and Poisson mass show initial accepted probability p>=1/2 and normalized accepted direction within epsilon/4 of the target.
3. Sixth-root selective phases R0 and RPi and recursion `A_(t+1)=A_t R0 A_t^-1 RPi A_t` yield EXACT failure `(1-p)^(3^t)`. Choose t so 3^t is O(log(1/epsilon)); count A/A-inverse and selective shifts explicitly.
4. Allocate error epsilon/(8 n1) to each synthesized rotation/phase, including dyadic replacement of 1/6, and retain bit-length/support bounds. Sum the three error contributions.

Anchors: `proof/QL/Quantum/Built/Prepare/Fixed.lean:39-49,121-122,147-150,185-216`, `Ket.fixedOp`, `Ket.weight_fixedOp`, `Ket.exists_knorm_fixedOp_sub_le`, `fixedWord`, `countP_fixedWord`, `countP_fixedWord_shift`; `FineOp.lean:477-492`, `superposition_fine`; `proof/QLStatement/P01/Lemmas/States/Circuits.lean:49-58`, `Iso.GaussianCircuit`; `proof/QL/Named/StateCircuits.lean:20,32-34`, `gaussianWriter`, `gaussianCircuit_named`.

CRITICAL PHASE BOUNDARY: GaussianCircuit states `for every input x, exists c, |c|=1, StateNear(output_x,c*sqrt(D_x),epsilon)`. The phase may depend on x. A single unitary circuit works on inputs, but that assertion alone does not provide a phase-aligned coherent PREPARE family across superpositions of x. A BE/LCU consumer must not silently erase those relative phases.

### B.1-B.2: sampling through coherent decoding and Fourier transform

Construction B.1 (p.254) is:

`Gaussian SP on finer lattice + center phase -> compute coset -> C-without-measurements -> conditional subtract decoder output -> inverse C -> negative-sign QFT on coset -> representative relabel`.

This is an AND-tail including coherent C and its inverse; a successful classical decoder is not enough without the reversible/circuit realization and register discipline. Decoder measurements are deferred, not actually measured and then inverted. Width and cost premises retain decoder output length and per-elementary-operation uniform generation.

B.2 (p.254) assumes delta_Lambda=rho_1(Lambda minus 0)<=1/3 and average Gaussian decoder failure delta_C<=1/2, and bounds state and measured-distribution error by sqrt(2 delta_C+3 delta_Lambda)+epsilon/2. Its p.255 proof has five separate nodes: coherent subtraction overlap; comparison to normalized coset state; Poisson calculation of negative QFT coefficients; representative-tail control; sum errors and invoke A.10(c). None of these follows merely from QFT correctness.

Selected QFT anchors: `proof/QL/Quantum/Built/Prepare/Fourier.lean:28-39,63-70,193-239,366-368`, `digits`, `ByBits.ideal_fourier`, `ByBits.good_fourier` (error l*16/2^n), `ByBits.stg_fourierTransform`. Full Regev root closure was NOT traced through every Lean proof module in this intake.

## Narrow generic conditional-rotation anchor

`proof/QL/Quantum/Built/Prepare/Grover.lean:28-30` defines real amplitudes recursively, LOW BIT FIRST: at level b, residue r<2^b controls the next qubit. This differs from A.11's high-bit interval-bisection order; source already distinguishes the two at lines 15-16.

`QL.sum_amps_sub_sq_le` (lines 46-72) has exactly:

    theta, theta' : Nat -> Nat -> Real; epsilon : Real; l : Nat
    H : for every b<l and r<2^b, abs(theta(b,r)-theta'(b,r)) <= epsilon
    ---------------------------------------------------------------
    sum_(r<2^l) (amps(theta,l,r)-amps(theta',l,r))^2 <= l*epsilon^2.

There is no extra mass-normalization, angle-range, epsilon-nonnegativity, runtime, gate-set or oracle premise. For l>0 H itself forces epsilon>=0; l=0 is harmless. The norm consequence is sqrt(l)*abs(epsilon), or sqrt(l)*epsilon when nonnegativity is stated. Do not restate this as an operator-norm error or arbitrary-input circuit error.

Source proof: `sum_amps_sq` (36-43) establishes each recursive amplitude state's squared norm one. Pair the two children of a prefix; the difference identity is `(A-B)^2+2AB(1-cos Delta)`. Bound `1-cos Delta <= epsilon^2/2` and `2AB <= A^2+B^2`; sum all prefixes and invoke the two unit-norm identities. Each level increases squared state error by <=epsilon^2. This is NOT the triangle-inequality bound l*epsilon on vector error.

Circuit bridge: `QL.ByBits.prodRev_lower_mulVec` (169-176) states that the sequential actual ideal controlled rotation matrices applied to ket zero have the `amps` vector. It relies on `proof/QL/Ket/Method/Prepare.lean:30-46`, `ctl_split_mulVec` and `prodRev_mulVec_ket`, which encode coordinate support and the dependency order. A local tree-depth error adapter must supply the actual circuit-to-amplitude bridge, not only copy the recurrence theorem.

Mass-target bridge: `amps_mul_sqrt` (75-86) needs both child cosine/sine square-root split identities on every valid prefix. Exact unitary semantics alone does not identify a requested probability family.

### Runtime assumptions are not free prefix access

- `QL.ByBits.stg_qubitByQubit` (182-202) requires Q.Ok, unary-polynomial precision q and depth g, and one polynomial algorithm computing the PAIR (right-child rational mass, parent rational mass) for every admissible layer/prefix in `Q.lower g`. This supplies reversible conditional evaluation and uncomputation through QStg, not a zero-cost coherent mass oracle.
- `QL.Poly`/`PolyU` mean one program plus polynomial output size in the context's size, and unary output for the numeric parameter: `proof/QL/Poly/Core/Poly.lean:12-26`, `Core/Computes.lean:20-26`. A plain matrix-entry/weight callback does not satisfy this obligation.
- Enumeration route: `ideal_grover_mulVec` (297-303) needs nonnegative rational weights and positive total. `QStg.grover` (322-333) needs polynomial-time individual weights AND `PolyU(2^g)`. The number of basis states is charged. No arbitrary-vector logarithmic-input SP theorem follows.
- CDF route: `intervalSum` (338), `bisection` (342), `ideal_bisection_mulVec` (346-354) need rational monotone F and F(0)<F(2^g), producing weights F(t+1)-F(t) normalized by F(2^g)-F(0). `QStg.bisection` (356-364) needs PolyU(g), PolyU(q), and a polynomial algorithm evaluating F(input,t) on binary-encoded t with polynomial output length. It does not require PolyU(2^g), because interval masses are supplied by the evaluator.
- Finite-angle layer is separate: construct/approximate asin(sqrt(p)), bound ratio and bit lengths, handle zero denominator, compute/uncompute on coherent prefixes, synthesize fixed-gate words and account for synthesis error. `good_grover`/`good_bisection` (289/344) provide the upstream compiled-approximation error g*16/2^q, distinct from the ideal angle-perturbation sqrt-depth estimate.

## Sampling-only helpers and SP/BE relevance

- Direct SP: conditional rotations, phase-cancelled coherent rotations, lattice Gaussian SP (both A.11 and 34.2), exact linear-solution superposition (`Iso.SolutionsCircuit`, States/Circuits.lean:27-32).
- Shared SP/BE mechanism candidates: initialized-ancilla approximation composition (`Ket.Near.mul`, Uniform/Near.lean:49-55; `.ctl`, 57-62); sixth-root fixed-point amplification with explicit accepted-branch normalization; finite-register tails and norm-to-outcome-TV. These require local semantic adapters before becoming ASPBE nodes.
- Indirect only: classical distribution inversion/rejection, lattice decoders, QFT/coset sampling, and cryptographic reductions. `proof/QL/Prob/Sampling/Inversion.lean:41-44`, `tv_located`, bounds TV by interval-cardinality*CDF-error plus tail; `Reject.lean:158-163`, `tv_firstOf`, bounds rejection retry TV by (1-a)^r, requiring the exact acceptance-density identity and acceptance probabilities in [0,1]. Neither theorem compiles a coherent state preparer.
- No BE root was found by searching `block encoding`, `BlockEncoding`, `LCU`, `PREPARE SELECT` in PaperDefs, PaperDetails, QLStatement and QL/Quantum. This is a bounded lexical result, not a theorem that the entire repository has no BE-equivalent mathematical construction. No inspected anchor states a normalized projected block with SELECT/unprepare costs.
- Proposed SP -> BE transport retains SELECT, inverse/unprepare, phase/normalizer, ancilla and resource premises. Proposed BE -> SP transport retains input state, nonzero success branch, normalization, postselection and amplification cost. Neither transport is supplied by this intake.

## Departures and no-claims

The complete departures file was read, not inferred from marketing prose:

- `docs/departures.md:5-10`: printed bit/gate counts become machine steps; explicit execution means ordered records/calls/draws, not a unique between-event implementation; unspecified cited subroutines may be implemented by different methods; real inputs are rational/finite-digit; programs are told lengths and possibly other bounds; constants may be statement-specific.
- Lines 14-18: Paper 1 Sampler hypothesis is discharged upstream; simplified Cases success is 2/3; scheme-like asymptotic thresholds are enormous. A local conditional-mass adapter does NOT inherit this discharge.
- Lines 22-30: Paper 2's main quantum interface may be a classical circuit-writing/running program; Paper 3 distinguishes writer time, oracle calls and machine execution and adds polylog factors in selected bounds. Never merge these tiers into one gate-time claim.
- Lines 34-40: Paper 4 time parameters may be explicitly told; oracle-free machine consistency is only polynomial-factor, and quantum-oracle/expected-time machine semantics have a narrower consistency scope.
- Lines 42-44: P01 Remark 25.20 and P04 Remark 6.4, proof outlines, and comparisons with literature are not formalized; Remark 7.17 is conditional as printed. These are exclusions, not complete-paper certifications.

No claims here of practical cryptographic breaks; full four-paper correctness; independently replayed upstream proof/axiom closure; reuse as an ASPBE import; exact finite-bit resource inheritance; arbitrary-amplitude poly(log dimension) preparation; phase-clean Gaussian controlled families; SELECT/LCU/block-encoding closure; hardware connectivity/depth/T-count optimization; or complete source/publication/purification acceptance.

## Bounded source coverage disposition

| Raw source region | Disposition |
| --- | --- |
| A.8 gate/circuit/algorithm/uniformity bullets; p.251 standard-gate discussion | NODE machine/gate conventions and cost-model adapter boundary |
| All six A.9 bullets including finite support/global phase/input definition | NODE conventions; not silently inferred from Lean implementation |
| A.10(a), (b), (c), each proof paragraph and Bennett/vMW12 citations | NODE reversible, phase-cancellation+synthesis, outcome-distance branches; cited-original audit EXCLUDED from current scope |
| A.11 statement, antecedent citations, scaling paragraph and Steps 1,2,3, final bit-length sentence | NODE Gaussian contract; conditioning/scaling; Poisson ratio; relative-error truncation; GR rotations; finite-bit/support accounting; historical comparisons EXCLUDED as no novelty claim |
| p.211 Lemma 34.2 statement and paragraph contrasting A.11 | NODE arbitrary-precision successor route and source attribution; neighboring class-state construction is EXCLUDED except named consumer context |
| Appendix E introductory paragraph and Steps 1-4 with every displayed projection/recurrence/error formula | NODE flags/envelopes; accepted-sector normalization/tail/p>=1/2; fixed-point recursion/counts; synthesis error/bit lengths |
| B introductory paragraph, B.1 five operations and resource paragraph | NODE prepare-phase-coset-decoder-uncompute-QFT-relabel AND route, coherent-access and per-step writer boundary |
| B.2 statement and five proof steps incl outcome bound | NODE overlap; coset normalization; Poisson/QFT; representative tail; sum error+measurement; decoder comparisons EXCLUDED from independent literature audit |
| Remaining paper1 sections, paper2-4 full text, untraced upstream Lean modules | EXCLUDED: outside bounded first intake; no root-closure claim |

This inventory is an extractor's proposed coverage. A distinct reviewer must re-read raw pages and approve topology/coverage before `SOURCE_TOPOLOGY_REVIEWED`; this author does not self-approve.

## Handoff and next objective

- Objective / delta: isolate a genuine source-backed generic sequential-rotation error mechanism, its circuit bridge, and its exact separation from Gaussian/supplier/resource closure.
- Failure class: NONE. No mathematical route was refuted or declared source-invalid. Missing local bridges are open obligations, not negative mathematics.
- Files changed: only this owned handoff and owned PDF inspection images; no canonical changes.
- Salvage candidates: depth-squared-error recurrence, sequential circuit/amplitude bridge, initialized-ancilla composition, phase-cancelled twist, fixed-point failure recurrence and word counts. None promoted as local verified memory.
- Process memory consulted: `QBE-PM-LOW-TOKEN-CONTROL-PLANE`, `QBE-PM-VERIFIER-SEMANTIC-LEVEL`; they govern process only.
- Direction fingerprint: `pinned-lattices-source-only-quantum-topology-cost-phase`; expected information gain: prevent resource/phase/quantifier drift independently of local implementation.
- Parallel admission: independent source uncertainty delegated by parent under the publication/source-topology protocol; no further agents spawned. Common-blind-spot review for multiple implementation routes not applicable in this intake.
- Default verified route/comparator: none selected; local implementation and source topology remain separate. A.11 and Appendix E are distinct sufficient preparation routes, with different error/phase guarantees.
- Purification / Exposition Seal: pending/not applicable to this static intake; no merged source anchor is certified PURIFIED here.
- Recommended next dependency-ready objective: seal and compile a narrow actual ideal controlled-rotation circuit-on-zero -> recursive amplitudes -> squared error <=depth*epsilon^2 theorem, with explicit bit order and no efficiency claim. Then independently review the source packet. Leave target-mass identities, efficient conditional-mass evaluator, finite-angle synthesis, Gaussian suppliers, finite-bit/runtime refinement, and any BE transport as separate open nodes.
