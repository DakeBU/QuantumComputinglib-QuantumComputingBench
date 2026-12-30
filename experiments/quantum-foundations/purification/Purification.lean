import Marginal

/-! A reference of any prescribed finite dimension, including the singular case. -/

namespace QITMarginal
open scoped ComplexOrder
open Matrix

/-- Store just the nonzero columns, with zero columns in the unused reference slots
when the chosen dimension is larger than the rank. -/
private theorem factor {d r : Nat} (ρ : Matrix (Fin d) (Fin d) ℂ)
    (hp : ρ.PosSemidef) (hr : ρ.rank ≤ r) :
    ∃ C : Matrix (Fin d) (Fin r) ℂ, C * Cᴴ = ρ := by
  let h := hp.isHermitian
  let w := h.eigenvalues
  let U : Matrix (Fin d) (Fin d) ℂ := h.eigenvectorUnitary
  let S := {k : Fin d // w k ≠ 0}
  have hcard : Fintype.card S ≤ Fintype.card (Fin r) := by
    rw [Fintype.card_fin]
    exact h.rank_eq_card_non_zero_eigs.symm.le.trans hr
  obtain ⟨e⟩ := Function.Embedding.nonempty_of_card_le hcard
  let v (i : Fin d) (k : S) := U i k.val * (Real.sqrt (w k.val) : ℂ)
  let C : Matrix (Fin d) (Fin r) ℂ :=
    Matrix.of fun i => Function.extend e (v i) (fun _ => 0)
  refine ⟨C, ?_⟩
  conv_rhs => rw [h.spectral_theorem, Unitary.conjStarAlgAut_apply]
  ext i j
  rw [Matrix.mul_apply, Matrix.mul_apply]
  let f (k : Fin d) := U i k * (w k : ℂ) * star (U j k)
  have unpack : ∑ k : S, f k.val = ∑ k, f k := by
    refine Fintype.sum_of_injective Subtype.val Subtype.val_injective _ _ ?_ (fun _ => rfl)
    intro k hk
    have hz : w k = 0 := by
      by_contra hn
      exact hk ⟨⟨k, hn⟩, rfl⟩
    simp [f, hz]
  calc
    _ = ∑ k : S, f k.val := by
      symm
      apply Fintype.sum_of_injective e e.injective
      · intro k hk
        rw [show C i k = 0 from Function.extend_apply' (v i) (fun _ => 0) k hk, zero_mul]
      · intro k
        have hi (a : Fin d) : C a (e k) = v a k := e.injective.extend_apply (v a) (fun _ => 0) k
        rw [conjTranspose_apply, hi, hi]
        have sq : (Real.sqrt (w k.val) : ℂ) * (Real.sqrt (w k.val) : ℂ) = w k.val := by
          rw [← Complex.ofReal_mul, Real.mul_self_sqrt (hp.eigenvalues_nonneg k.val)]
        dsimp only [f, v]
        simp only [star_mul, Complex.star_def, Complex.conj_ofReal]
        rw [← mul_assoc, mul_assoc (U i k.val) (Real.sqrt (w k.val) : ℂ) _, sq]
    _ = _ := by
      rw [unpack]
      apply Finset.sum_congr rfl
      intro k _
      rw [Matrix.mul_diagonal, Matrix.star_eq_conjTranspose, Matrix.conjTranspose_apply]
      rfl

theorem purification_iff {d r : Nat} (ρ : Matrix (Fin d) (Fin d) ℂ)
    (hp : ρ.PosSemidef) (ht : ρ.trace = 1) :
    (∃ ψ : Fin d × Fin r → ℂ, star ψ ⬝ᵥ ψ = 1 ∧
      traceRight (Matrix.vecMulVec ψ (star ψ)) = ρ) ↔ ρ.rank ≤ r := by
  constructor
  · rintro ⟨ψ, _, hψ⟩
    rw [← hψ, traceRight_outer]
    exact (rank_mul_le_left _ _).trans (rank_le_width _)
  · intro hr
    obtain ⟨C, hc⟩ := factor ρ hp hr
    let ψ := fun p : Fin d × Fin r => C p.1 p.2
    have hψ : traceRight (Matrix.vecMulVec ψ (star ψ)) = ρ :=
      (traceRight_outer ψ).trans hc
    refine ⟨ψ, ?_, hψ⟩
    rw [← hψ, trace_traceRight, trace_vecMulVec, dotProduct_comm] at ht
    exact ht

end QITMarginal
