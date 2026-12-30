import Purification
import Purity
import ReferenceIsometry

/-! The rank-one boundary and invariance under changing the reference. -/

namespace QITMarginal
open scoped ComplexOrder

theorem extreme_iff_trivial_reference {d : Nat} (ρ : Matrix (Fin d) (Fin d) ℂ)
    (hp : ρ.PosSemidef) (ht : ρ.trace = 1) :
    ρ ∈ ({A : Matrix (Fin d) (Fin d) ℂ | A.PosSemidef ∧ A.trace = 1} : Set _).extremePoints ℝ ↔
    ∃ ψ : Fin d × Fin 1 → ℂ, star ψ ⬝ᵥ ψ = 1 ∧
      traceRight (Matrix.vecMulVec ψ (star ψ)) = ρ := by
  rw [QITFirstSlice.extreme_iff_rank_one ρ hp ht, purification_iff ρ hp ht]
  have hn : ¬ ρ.rank ≤ 0 := by
    intro h
    obtain ⟨ψ, hψ, _⟩ := (purification_iff ρ hp ht).mpr h
    simp [dotProduct] at hψ
  omega

theorem equal_marginal_iff {d r s : Nat} (ψ : Fin d × Fin r → ℂ)
    (φ : Fin d × Fin s → ℂ) (hrs : r ≤ s) :
    traceRight (Matrix.vecMulVec ψ (star ψ)) =
      traceRight (Matrix.vecMulVec φ (star φ)) ↔
    ∃ V : EuclideanSpace ℂ (Fin r) →ₗᵢ[ℂ] EuclideanSpace ℂ (Fin s),
      ∀ i, V (WithLp.toLp 2 (fun k => ψ (i, k))) = WithLp.toLp 2 (fun k => φ (i, k)) := by
  refine ⟨purification_isometry ψ φ hrs, ?_⟩
  rintro ⟨V, hV⟩
  ext i j
  have h := V.inner_map_map (WithLp.toLp 2 (fun k => ψ (j, k)))
    (WithLp.toLp 2 (fun k => ψ (i, k)))
  rw [hV, hV, EuclideanSpace.inner_eq_star_dotProduct,
    EuclideanSpace.inner_eq_star_dotProduct] at h
  exact h.symm

end QITMarginal
