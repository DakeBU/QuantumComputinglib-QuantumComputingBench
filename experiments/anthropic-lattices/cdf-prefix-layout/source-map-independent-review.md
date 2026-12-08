# Independent source-only review: generic dyadic CDF bisection

**Verdict: PASS in the stated general-CDF scope.** I found no material error in the two bound summaries. I compared their assertions with Git blobs resolved from the pinned tree, not with a downstream implementation. This is a source review: no build, extraction, circuit execution, downstream equivalence check, or cryptographic-paper audit.

## Identity of the evidence

| Reviewed artifact | SHA-256 of raw file bytes |
|---|---|
| Original `source-first.md` | `f834012f2171c7094305a904c14336d7cbc9970cc0e7361ca15f79efc30309b9` |
| Portable `experiments/anthropic-lattices/cdf-prefix-layout/source-map.md` | `fedf3fda4a65e55f5fb6e691e0af9b267717866448fe280eefaf7194ce120ce3` |

The portable text differs only on line 3 (upstream locator); the mathematical and staging claims reviewed below are identical. Objects are at [anthropics/formal-math commit 487d55985d80f85f6b749248c513ec43eae38336](https://github.com/anthropics/formal-math/tree/487d55985d80f85f6b749248c513ec43eae38336/lattices/proof). All paths below are relative to `lattices/proof/`; line numbers label the named blobs.

| Key | Path | Git blob |
|---|---|---|
| G | QL/Quantum/Built/Prepare/Grover.lean | `6f39057d8b9a9766d530d0cc08aa64f32e19e0f4` |
| S | QLStatement/Base/Tie/Circuit/Gates.lean | `e5e138750c08fd270b00afca23fbd2fde798e724` |
| A | QL/Quantum/Built/Prepare/Angle.lean | `8c4d02035c32cd82b8af19bdf054a77e934f06c8` |
| N | QL/Quantum/Uniform/Near.lean | `ea873d919d60c185488a5a7f1f8601440b00f875` |
| U | QL/Quantum/Uniform/Staged/QStg.lean | `73a4b3229f0447166a9ed11c088b83a4c1576de0` |
| C | QL/Quantum/Registers/Ctx.lean | `10547654d0f170eeb8240ea8a28ced5cfd0d48c8` |
| P | QL/Poly/Core/Poly.lean | `cf26e0d0db12a5bbb657309bf4f4a73bd86f037d` |
| B | QL/Quantum/Registers/Binary.lean | `b949d4aae990c2328ac9a916447e27959e1c431a` |
| T | QL/Quantum/Uniform/Staged/Taped.lean | `39e22492857c634146f80ee550cbce02b6ba026d` |
| W | QL/Quantum/Registers/Raw.lean | `0b96bb633544e07a62ca2fa380ff3164b735d464` |
| H | QL/Quantum/Stages/Rules/Hom.lean | `f8a0cafdac56b2ae37b5c255eebb626dc66c1039` |
| D | QL/Quantum/Ops/Gate.lean | `85aa71908d5b78d6d48209075a2ee16dd930e34d` |

## Bit coordinates and mass identities

1. B:19–32,48–49 identify `Bits g` with `Fin (2^g)` by ordinary numeric value and coordinate `d` with `(x.val / 2^d) % 2`: coordinate zero is least significant. G:134–154 and S:124–127 reverse **the schedule**, not the numeric row label. In increasing round `b : Fin g`, the target is `d=b.rev=g-1-b` and the control index is the high prefix `x.val / 2^(d+1)`. S moves the old target out of the control word before the rotation (it does not erase the logical bit). The controlled ratio uses the ordered pair (right child, parent). N:99–102,156–165 confirm that the first factor applied to a ket is round zero; the unordered scalar product after G:149 is not a license to permute controlled gates. The separate G:26–30,168–175 use increasing physical bit and a lower-bit residue instead. G:139–144 establish staged `.mat = .op` (including the spare); this is not an equality to `.ideal`.
2. G:126,207–208,338–344 give `f(d,r)=F((r+1)2^d)-F(r2^d)`, right numerator `f(d,2r+1)`, denominator `f(d+1,r)`. The telescoping endpoint identity needs no positivity. For monotone F, both children are nonnegative. G:211–251 distinguish (i) zero denominator alone, sufficient for exact `angleOf=0` by total rational division, even for arbitrary f; (ii) global nonnegativity and child additivity, sufficient for zero child masses when the parent is zero; and (iii) positive parent, where `angleOf(p)=arcsin(sqrt(p))` and cosine/sine times its square-root mass are the respective child square roots. The last assertion includes p=0 and p=1. S:117–118 special-case zero computed turns; the zero-mass branch places no independent exactness requirement on all rounded gates.
3. G:253–264's private ideal lemma uses global nonnegativity, child additivity and strict root positivity. G:346–354's public theorem instead has implicit naturals q,g, implicit `F : ℕ → ℚ`, **global** `Monotone F`, and `F 0 < F (2^g)`. Its conclusion is equality of vectors for **ideal applied to ket zero**. At ordinary row x it is the complex embedding of the nonnegative real square root of the rational leaf increment divided by the root increment (division is inside the square root). It needs neither F(0)=0 nor a unit root mass. It says nothing about the remaining columns of an arbitrary state preparer. A flat F meets monotonicity but violates positive total: the mass formula cannot be extended just by adopting total division (all its entries would be zero).

## Falsification attempt: two rounds

For g=2, F on 0,…,4 is 5,5,5,6,9; extending by 9 preserves global monotonicity. Endpoints give whole mass 4, half masses 0 and 4, and singleton masses 0,0,1,3. At b=0,d=1 the high-prefix right probability is 1. At b=1,d=0 it is 0/0=0 over prefix 0 and 3/4 over prefix 1. The intermediate ideal state is entirely on numeric row 2; the second rotation leaves amplitudes 1/2 and √3/2 on rows 2 and 3. These have total squared mass 1. The odd residue class instead has mass 3, so an LSB-first root would use 3/4, not 1. Its correct subsequent conditionals can still give the same final vector: the fixture falsifies a claim of equal **root conditionals**, not every implementation that happens to match the column. No distinction between first-bit choices exists at widths zero or one. Using F(4)=9 in place of F(4)−F(0)=4 would yield squared norm 4/9.

## Approximation and staging are distinct claims

- A:241–255,269–279,293–298: q+1 places in **turns** are used to approximate the rotation. The scalar angle inequality in radians is `|computed(q+1,p)-angleOf(p)| ≤ 2π/2^q` for rational p. The finite rotation error term `2^(-q)` and the angle error are combined and weakened to the **operator comparison** `Good (16/2^q)`. G:146–147,344 and N:139–141,156–165 then give `Good (g*(16/2^q))` for arbitrary natural q,g and rational-valued F, without monotonicity or positive total. In particular, Good alone cannot supply a CDF interpretation for an arbitrary F.
- N:26–30,73–78,123–128, S:76–77: Good includes isometries for both matrices, a nonnegative ε and Near. The quantifier in Near is over **every** complex logical vector φ, not just basis states, normalized inputs, or ket zero: the norm of `op(φ⊗|0⟩) − (ideal φ)⊗|0⟩` is at most `ε · knorm φ`. The spare here is `Bits 1`. The comparison fixes its input to zero and includes it in the output norm. This bound does not require exact absence of leakage or give a comparison for dirty spare inputs; this observation about the bound is not a claim that this particular circuit leaks.
- G:356–364: the staging theorem binds `[Extra] {Q : QCtx} {rev : Prop} {q g : Q.par.ι → ℕ}`, `hQ : Q.Ok`, unary-polynomial q and g on Q.par, `{F : Q.all.ι → ℕ → ℚ}` and `hF : Poly (Q.on fun _ => ℕ) fun p => F p.1 p.2.1`. It concludes `QStg Q rev ⊤ ⊤` of the family `j ↦ ByBits.qubitByQubit (q (Q.π j)) (g (Q.π j)) (intervalSum (F j))`. No monotonicity, positivity, or unary bound on `2^g` is a premise. C:19–26,51–64 and P:12–26 distinguish parameter-dependent precision/width from the single polynomial-time evaluator on all-data plus an unrestricted encoded natural. G:179–202,269–281,359–364 show how two computed endpoints suffice per interval. G:322–333's different theorem for point weights takes unary-polynomial `2^g` and a bounded point-evaluation domain.
- U:295–301,375–381: `ok, src, tgt, built` mean context validity, polynomial-size injective occupied encodings on the two sides, and a staged realization from/to the held contents. Here ⊤ permits all states of the staged register type, including its spare; that does not enlarge Near's clean-spare comparison. U:51–60; T:114–119; H:193–198; W:73–76 unpack `built` to **existence** of a well-formed circuit family, polynomial-time constructed from parameters with bounded wires, enacting the specified stages for corresponding all-inputs in the tape model. U:512–516 explicitly gives the implementation-of-`.mat` corollary for top source and finite target. The theorem has implicit rev; the structure has Allowed and Phase parameters (D:100–124 supplies default instances), not arbitrary extra gate-set hypotheses in the displayed theorem. This supplies a qualified uniform realization, not a concrete emitted circuit, explicit gate-count polynomial, proof for an unevaluated oracle, or exact preparation of the ideal vector by finite gates.

No discrepancy requires changing either bound summary. This verdict covers the specific upstream definitions, theorem statements, proof paths, and small discriminator above only.
