# Source-first reconstruction: the ideal bisection column

Phase 1, independent upstream-only reading. Pin: `487d55985d80f85f6b749248c513ec43eae38336`. Target: `lattices/proof/QL/Quantum/Built/Prepare/Grover.lean` 338–354. No comparison target was consulted. This is a reading of the proofs and definitions, not a new execution or a claim of kernel replay.

## What the equality determines

For **all** natural precision parameters q and register lengths g (including zero), and F : ℕ → ℚ, assume BOTH (i) F is monotone on ℕ and (ii) F(0) < F(2^g). Let n = 2^g and Z = F(n) − F(0). The vector equation in 346–348 says, for the particular matrix U = (bisection q g F).ideal and every g-bit register x with t = x.val,

    (U |0…0⟩)(x) = U[x,0…0] = ofReal(sqrt((F(t+1) − F(t)) / Z)).

The subtraction and quotient on the right are in ℚ, then cast to ℝ for the principal real square root, then to ℂ with zero imaginary part. The ket is the Kronecker delta of the all-zero word (not the zero vector); matrix rows are output labels and columns are input labels. Thus this is simultaneously an equality of whole vectors and all entries of one column. It is not an equality of full operators from their action on this one input. The construction independently specifies the rest of U; alternative completions of this column need not equal that U.

The representative is fixed *exactly*, including its phase and sign. Squared moduli give the normalized increments; the finite sum of the increments telescopes to Z. The converse from squared moduli alone fails (different branches may have different phases). There is no arbitrary overall phase in the equality. No assumption F(0)=0, F(n)=1, F taking values in [0,1], every leaf positive, g>0 or q>0. A nonzero offset is harmless; strict positivity is only required of the root weight. For g=0, the empty product is the identity and the sole entry is 1 under the same strict endpoint condition. A constant F fails that condition, not the definition of bisection.

## The matrix built by the source

Write W(d,r) = F((r+1)2^d) − F(r2^d), the mass of the half-open integer window [r2^d,(r+1)2^d). Parent P=W(d+1,r) has left L=W(d,2r) and right R=W(d,2r+1); L+R=P, by endpoint cancellation. The right-child probability is p=R/P in totalized ℚ (division by zero returns zero). The exact angle is α=arcsin(sqrt((p:ℝ))), not p, a rounded angle, or twice this angle. For a positive parent, p∈[0,1]. In target-bit basis order 0,1 the matrix is

    [ cos α   −sin α ]
    [ sin α    cos α ] .

In a convention defining Ry(θ) with cos(θ/2), this is Ry(2α), not Ry(α). The target starts at 0 when reached. The first column feeds cos α to bit 0 (left), sin α to bit 1 (right), with no complex phase or independent sign. On an empty parent, both children vanish by nonnegativity, and α=0. An empty child of a positive parent may give α=0 or π/2. There is no division by the vanishing amplitude in the induction.

The register type is Fin g → ZMod 2 with val = Σ_d (x d).val·2^d. Hence the *indexing* is little-endian, whereas the *processing* is most significant first: d = g−1,g−2,…,0 (Fin.revPerm). For fixed final t, bit d is ⌊t/2^d⌋ mod 2, and the already-processed higher prefix is r=⌊t/2^(d+1)⌋. `split d` takes out d and replaces its old position by 0 in the control word. `ctl` is block diagonal in that control; the angle ignores the lower unprocessed bits. Reindex both matrix indices by split. If V_d denotes that full-register ideal controlled rotation, the ideal operator on column vectors is V_0 V_1 … V_(g−1): the rightmost factor acts first. The implementation uses Apx.prod (reverse matrix product over round index b) with target b.rev. This is coherent linear action, not measurement, independent samples, or direct selection of amplitudes.

`bisection q g F := halving q g (intervalSum F)`; `halving := ByBits.qubitwise … (groverProb …)`. An Apx value pairs a matrix op on data × Spare with an ideal on data alone; Spare = Bits 1. `rotTo` retains the operation of a q-precision rotation register using q+1 digits but uses `aim` to specify the exact controlled rotBy(angleOf p) as ideal. Thus q is present in the constructor and immaterial to this exact column. The displayed equality is not about the finite-precision op or a vector on data × Spare.

## NODE / EXCLUDED ledger and dependency logic

NODE denotes a construction, semantic definition, or proof obligation supporting the stated column. EXCLUDED means a separate result not required by this exact-column claim; it does not mean false or absent upstream. Line numbers without a filename here refer to Grover.lean.

| Region | Status | Role |
|---|---|---|
| 335–338 | NODE W | Section description and exact rational endpoint difference. |
| 340–342 | NODE U | Concrete Apx construction; use W, not an existential choice of state preparer. |
| 344 | EXCLUDED | Separate unconditional `good_bisection`: error ε=g·(16/2^q). Derived from good_qubitwise, not an assumption or proof of this column; no monotonicity or endpoint hypothesis. |
| 346–348 | NODE Goal | Two hypotheses, particular ideal, all-zero input and exact normalized real-positive-amplitude formula (nonnegative including zero). |
| 349–351 | NODE Add | Unfold W and use ring normalization for the cancellation at the shared dyadic midpoint; independent of monotonicity. |
| 352 | NODE NN | Monotonicity and ordered endpoints give nonnegativity for all d,r. |
| 353 | NODE Root/Compose | At (g,0), W = F(2^g)−F(0)>0; instantiate ideal_halving_mulVec with NN AND Add AND Root. |
| 354 | NODE Leaf | W(0,t)=F(t+1)−F(t); simplify both window endpoints to identify the asserted vector. |
| 24–95, 168–175 | EXCLUDED | Lowest-digit-first recurrence, normalization, angle perturbation, and residue-class factorization are a different construction/branch. |
| 97–112 | NODE Product | General controlled-rotation product on the zero ket under dependence only on earlier coordinates. The general product lemma keeps all as-yet untouched bits zero; one-target action multiplies by the (bit,0) matrix entry. |
| 114–120 | NODE Prefix | Clearing a bit i<c leaves quotient by 2^c unchanged, proved by bit tests. Validates the dependence condition for the reverse order. |
| 124–136, 204–208 | NODE U | Right/parent probability, zero-division convention, reverse-target controlled product, then halving wrapper. |
| 138–147, 156–166 | EXCLUDED | Actual staged matrix identification, general product goodness, and independent Born/root characterization. None is used by ideal_halving_mulVec. |
| 149–154 | NODE Path | Specialize Product to Fin.revPerm AND discharge dependence by Prefix. This yields a componentwise product over digits of cos/sin, coerced to ℂ. The commutative scalar product does not change the operator application order. |
| 179–202, 268–281, 305–333, 356–364 | EXCLUDED | Staging, polynomial computability and bounded-window criteria (including separate QStg.bisection) are not exact column preparation. |
| 213–215, 217–228 | NODE Angle | Zero denominator gives angle zero; positive-parent lemma supplies BOTH square-root child identities from nonnegative children. |
| 230–250 | NODE Split | Case OR by parent mass: zero OR positive, exhausting nonnegative parents. In each case prove left AND right. Then select zero OR one according to the digit, using parity and the quotient identity. |
| 252–264 | NODE Telescope | Path AND Split give, by induction, (product of factors d<l)·√W(l,⌊t/2^l⌋)=√W(0,t). Base l=0 is empty product; at the successor use Split. Set l=g; t<2^g gives root index 0; divide by √W(g,0) only using Root>0. |
| 283–303 | EXCLUDED | Analogous `grover` from sums over explicit leaf weights is a sibling specialization; not the F-endpoint construction or its proof. |

At the goal the dependencies are conjunctive: U's definition AND Path AND NN/Add/Root AND telescope AND endpoint identifications. The ORs above are **exhaustive internal proof cases**, not options to establish the equality by proving only normalization, only interval arithmetic, or only one branch. The angle lemma (217–228) uses cos/arcsin and sin/arcsin at √p, including the complement 1−p=L/P; multiplying by √P gives √L and √R. The stage-product induction is a matrix-action argument; the mass induction alone cannot identify the column of the named operator.

For the EXCLUDED L344, `Apx.Good ε` conjoins isometry of op and ideal, ε≥0, and a bound for every data vector φ comparing op(φ⊗|0⟩) to (ideal φ)⊗|0⟩ in ket norm, at most ε·‖φ‖. It is neither op=ideal nor exact equality on arbitrary auxiliary inputs. Grover 146–147 uses goodness of each conjugated rotation and goodness of product; Angle 293–298 provides the single-step bound. Carrying this result across systems would require a separate implemented operator, ancilla embedding, norm, and error proof, not merely a locally chosen unitary completion. The source's rotated target and the auxiliary Spare are different registers.

## Reproduction boundary

An implementation-independent restatement using the basis indexed by Fin (2^g) needs the binary reindexing (equivalence preserves val and sends all-zero to 0). A comparison to another formalization must exhibit that system's specified operator, input column and output coordinates; if it uses a recursive tree instead of the source's product of controlled matrices, it needs an action/coordinate bridge, with the chosen order and phase. If only a distribution or scalar weights are available, operator identity, phase and the zero-input action remain open. A finite-domain monotonicity variant could be enough mathematically but is not the source theorem's hypothesis verbatim. No evidence about whether another library has these bridges, no full-matrix equality with any external circuit, and no runtime or complexity result follows from this audit. No missing proof step was found in the inspected source chain; no kernel or axiom audit was run. **Source-to-local verdict pending a distinct second phase.**

## Pinned blob manifest

Paths below are relative to repository root. Each line gives path, Git blob OID and SHA-256 of the raw blob payload (no Git header; byte stream from git cat-file blob; no checkout newline conversion). Auxiliary ranges used: Angle 241–250, 277–279, 293–298; Phase 96–110; Ket/Method/Prepare 20–66; Near 28–30, 73–108, 123–128; PaperDetails Qubits 23–27 and States 20–21; statement Qubits 31–33, Hiding 24–26, Gates 76–77; Products 21; Binary 18–49. Unrelated declarations in these supporting files are outside the scope.

```text
lattices/proof/QL/Quantum/Built/Prepare/Grover.lean 6f39057d8b9a9766d530d0cc08aa64f32e19e0f4 dfa21d8cc7736dfbe9df6acedd85ba38dfcd5fd466d8cd23f2f20617dcea8cf4
lattices/proof/QL/Quantum/Built/Prepare/Angle.lean 8c4d02035c32cd82b8af19bdf054a77e934f06c8 5481a270e8919d70c8ba841a1b654e0c4bf6790b5cf2a4067e53422501da4568
lattices/proof/QL/Quantum/Built/Prepare/Phase.lean bbcee0e355a66927c268558c7a7519e51fa4e016 b616a69280d9ce37c00523d3e2374153cb9244c8302f64968f552c1f17804972
lattices/proof/QL/Ket/Method/Prepare.lean 4056a9a7f25b0a2009d68b10d9ff80a8bd0d28e8 79dd0ec21cc60cb879dfc27d7ced461dfe05f86d060a1e526e079b23efa649ad
lattices/proof/QL/Quantum/Uniform/Near.lean ea873d919d60c185488a5a7f1f8601440b00f875 b1c74503985ff1656c847b015933ea4ded414827566df7ff1be6005de3cfb6d8
lattices/PaperDetails/Common/Qubits.lean 328211e2f81c49a41ada830f04a21313a7004f09 06887160a96e8967eea13f9bcf46d7550e1c28cd93bc2d3afdbdaac3b03f2d6a
lattices/PaperDetails/Common/States.lean a0781ba3981b27cb3c95b04776b804a691058b04 eb00ce89d83c029dc485aeafa95da96ff2bf9b970543da14ac761f7008b56d04
lattices/proof/QLStatement/Base/Registers/Qubits.lean 76f2d56a9a54ccb567e1cdf78fb4751dc1fc9924 45a0a7656aa65302644c779222dc925836e94997a96c6411cbc58b2decb4fa4d
lattices/proof/QLStatement/Base/Registers/Hiding.lean 4d907903698aec728a960a4b4a9865dd6d0997c2 22e3e5ea8b7115e402e043f275e63bc941e2134de3df6b3ef0c5ce5f8af62059
lattices/proof/QLStatement/Base/Tie/Circuit/Gates.lean e5e138750c08fd270b00afca23fbd2fde798e724 a20bae79ddb52387f60a1c0d48bdf44006529b24a04ad5f6c2c040f15f64f661
lattices/proof/Crypto/Quantum/Products.lean 27f3b86cf9f5b03ed08d75ec23d5994b0f70eb16 b35c9e389d8dbd94114a64528adfc1d0144b9208edb55db71c9702190cd534ad
lattices/proof/QL/Quantum/Registers/Binary.lean b949d4aae990c2328ac9a916447e27959e1c431a e38ee34bdd992c3a25106be20c598107110e9d4371d2cc486bc2add971c0208a
```
