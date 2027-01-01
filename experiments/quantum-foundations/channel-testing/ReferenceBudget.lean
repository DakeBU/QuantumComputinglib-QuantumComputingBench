import OutputFactors

/-! Select a nonzero column before imposing a rank bound on the system marginal. -/

namespace ChannelTesting
open Matrix FiniteChannel QITMarginal StateTesting
open scoped ComplexOrder Kronecker

variable {d f r m n : Nat}

private theorem diagonal_overlap {A : Type} (C : Matrix (Fin d × Fin r) A ℂ)
    (a : A) (M : Mat d) :
    let v := fun u => C u a
    (traceRight (vecMulVec v (star v)) * M).trace =
      (Cᴴ * (M ⊗ₖ (1 : Mat r)) * C) a a := by
  intro v
  rw [← test_local, vecMulVec_mul, trace_vecMulVec, dotProduct_comm]
  rfl

theorem pure_iff {Φ Ψ : Process d f} {K : Family d f m} {L : Family d f n}
    (hk : Represents Φ K) (hl : Represents Ψ L) (ht : TP Φ) (hu : TP Ψ)
    {ψ : Fin d × Fin r → ℂ} (hψ : star ψ ⬝ᵥ ψ = 1) :
    Perfect Φ Ψ (vecMulVec ψ (star ψ)) ↔
      Vanishes K L (traceRight (vecMulVec ψ (star ψ))) := by
  let C := replicateCol Unit ψ
  have hv : vecMulVec ψ (star ψ) = C * Cᴴ := vecMulVec_eq Unit _ _
  have tv : (C * Cᴴ).trace = 1 := by
    rw [← hv, trace_vecMulVec, dotProduct_comm, hψ]
  rw [hv, factor_iff hk hl ht hu C tv]
  conv_rhs => rw [← hv]
  constructor
  · intro h i j
    exact (diagonal_overlap C () _).trans (congrArg (fun M => M () ()) (h i j))
  · intro h i j
    ext ⟨⟩ ⟨⟩
    exact (diagonal_overlap C () _).symm.trans (h i j)

private theorem extract {Φ Ψ : Process d f} {K : Family d f m} {L : Family d f n}
    (hk : Represents Φ K) (hl : Represents Ψ L) (ht : TP Φ) (hu : TP Ψ)
    (h : Feasible Φ Ψ r) :
    ∃ ρ : Mat d, ρ.PosSemidef ∧ ρ.trace = 1 ∧ ρ.rank ≤ r ∧ Vanishes K L ρ := by
  obtain ⟨X,hx,tx,perfect⟩ := h
  obtain ⟨C,hC⟩ := psd_columns X X.rank hx le_rfl
  rw [← hC] at tx perfect
  obtain ⟨a,ha⟩ : ∃ a, (fun u => C u a) ≠ 0 := by
    by_contra! bad
    have z : C = 0 := Matrix.ext fun u a => congrFun (bad a) u
    simp [z] at tx
  let v := fun u => C u a
  let P := traceRight (vecMulVec v (star v))
  have hp : P.PosSemidef := positive_traceRight _ (posSemidef_vecMulVec_self_star v)
  have tn : P.trace ≠ 0 := by
    unfold P
    rw [trace_traceRight, trace_vecMulVec, Ne, dotProduct_self_star_eq_zero]
    exact ha
  have ht' : P.trace = (P.trace.re : ℂ) :=
    Complex.eq_re_of_ofReal_le (r := 0) (by simpa using hp.trace_nonneg)
  have hi : 0 ≤ P.trace⁻¹ := by
    rw [ht', ← Complex.ofReal_inv]
    exact Complex.zero_le_real.mpr (inv_nonneg.mpr (Complex.nonneg_iff.mp hp.trace_nonneg).1)
  refine ⟨P.trace⁻¹ • P, hp.smul hi, ?_, ?_, ?_⟩
  · rw [trace_smul, smul_eq_mul, inv_mul_cancel₀ tn]
  · rw [rank_smul_of_mem_nonZeroDivisors _ (mem_nonZeroDivisors_of_ne_zero (inv_ne_zero tn))]
    unfold P
    rw [traceRight_outer]
    exact (rank_mul_le_left _ _).trans (rank_le_width _)
  · intro i j
    have zero := (factor_iff hk hl ht hu C tx).mp perfect i j
    have vanish : (P * ((K i)ᴴ * L j)).trace = 0 :=
      (diagonal_overlap C a _).trans (congrArg (fun M => M a a) zero)
    rw [Matrix.smul_mul, trace_smul, vanish, smul_zero]

theorem dimension_iff {Φ Ψ : Process d f} {K : Family d f m} {L : Family d f n}
    (hk : Represents Φ K) (hl : Represents Ψ L) (ht : TP Φ) (hu : TP Ψ) (r : Nat) :
    Feasible Φ Ψ r ↔
      ∃ ρ : Mat d, ρ.PosSemidef ∧ ρ.trace = 1 ∧ ρ.rank ≤ r ∧ Vanishes K L ρ := by
  refine ⟨extract hk hl ht hu, ?_⟩
  rintro ⟨ρ,hρ,tρ,hr,h⟩
  obtain ⟨ψ,hψ,hred⟩ := (purification_iff ρ hρ tρ).mpr hr
  refine ⟨_, posSemidef_vecMulVec_self_star ψ, ?_, (pure_iff hk hl ht hu hψ).mpr ?_⟩
  · rw [trace_vecMulVec, dotProduct_comm, hψ]
  · rw [hred]
    exact h

theorem reference_bound {Φ Ψ : Process d f} (hp : CP Φ) (hq : CP Ψ)
    (ht : TP Φ) (hu : TP Ψ) :
    (∃ r, Feasible Φ Ψ r) ↔ Feasible Φ Ψ d := by
  obtain ⟨_,hk⟩ := (kraus_iff Φ (choi Φ).rank).mpr ⟨hp,le_rfl⟩
  obtain ⟨_,hl⟩ := (kraus_iff Ψ (choi Ψ).rank).mpr ⟨hq,le_rfl⟩
  refine ⟨?_, fun h => ⟨d,h⟩⟩
  rintro ⟨r,h⟩
  obtain ⟨ρ,hρ,tρ,_,hv⟩ := (dimension_iff hk hl ht hu r).mp h
  exact (dimension_iff hk hl ht hu d).mpr ⟨ρ,hρ,tρ,rank_le_width ρ,hv⟩

end ChannelTesting
