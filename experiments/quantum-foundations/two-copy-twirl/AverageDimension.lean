import DoubleLayout
import Mathlib.LinearAlgebra.Matrix.StdBasis

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

private theorem coordinate (X : Mat d) (i j : Fin d) :
    (Matrix.stdBasis ℂ (Fin d) (Fin d)).repr X (i, j) = X i j := by
  conv_lhs => rw [units X]
  simp [← Matrix.stdBasis_eq_single, Finsupp.single_apply, ite_and]

/-- The trace of conjugation by a single matrix needs no unitarity. -/
private theorem diagonal_mass (A : Mat d) :
    (∑ i : Fin d, ∑ j : Fin d, (A * Matrix.single i j (1 : ℂ) * Aᴴ) i j) =
      ((‖A.trace‖ ^ 2 : ℝ) : ℂ) := by
  have entry (i j : Fin d) :
      (A * Matrix.single i j (1 : ℂ) * Aᴴ) i j = A i i * star (A j j) := by
    rw [Matrix.mul_assoc, Matrix.mul_apply]
    simp [Matrix.mul_apply, Matrix.single_apply, ite_mul, ite_and]
  rw [← Complex.normSq_eq_norm_sq, ← Complex.mul_conj, Matrix.trace, map_sum,
    Finset.sum_mul]
  simp only [entry, diag_apply, Finset.mul_sum]
  rfl

private theorem trace_average (U : G →* Mat d) :
    LinearMap.trace ℂ (Mat d) (average U) =
      (characterMass U : ℂ) / (Fintype.card G : ℂ) := by
  rw [LinearMap.trace_eq_matrix_trace ℂ (Matrix.stdBasis ℂ (Fin d) (Fin d)),
    Matrix.trace, Fintype.sum_prod_type]
  simp only [diag_apply, LinearMap.toMatrix_apply, Matrix.stdBasis_eq_single,
    coordinate, average, LinearMap.coe_mk, AddHom.coe_mk, Matrix.smul_apply,
    Matrix.sum_apply, ← Finset.mul_sum, smul_eq_mul, div_eq_inv_mul]
  congr 1
  conv_lhs =>
    enter [2, i]
    rw [Finset.sum_comm]
  rw [Finset.sum_comm, characterMass, Complex.ofReal_sum]
  exact Finset.sum_congr rfl fun g _ => diagonal_mass (U g)

theorem dimension_average (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    characterMass U / Fintype.card G =
      (Module.finrank ℂ (LinearMap.range (average U)) : ℝ) := by
  have proj : LinearMap.IsProj (LinearMap.range (average U)) (average U) := by
    refine ⟨LinearMap.mem_range_self _, ?_⟩
    rintro _ ⟨Y, rfl⟩
    exact (average_projection U hu Y).1
  rw [← Complex.ofReal_inj, Complex.ofReal_div, Complex.ofReal_natCast,
    Complex.ofReal_natCast, ← trace_average, proj.trace]

theorem gap_or_uniform (hd : 0 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    uniform (average U) ∨ 2 ≤ characterMass U / Fintype.card G := by
  have pos : 0 < characterMass U := by
    refine Finset.sum_pos' (fun g _ => sq_nonneg _) ⟨1, Finset.mem_univ _, ?_⟩
    simp
    exact pow_pos (Nat.cast_pos.mpr hd) 2
  have card : 0 < (Fintype.card G : ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  have nz := div_pos pos card
  have eq := dimension_average U hu
  rw [eq] at nz
  have hn : 0 < Module.finrank ℂ (LinearMap.range (average U)) := Nat.cast_pos.mp nz
  rcases (Nat.succ_le_of_lt hn).eq_or_lt with he | h
  · have h := he.symm
    left
    rw [orbit_criterion hd U hu, character_criterion hd U hu]
    rw [h, Nat.cast_one, div_eq_iff card.ne', one_mul] at eq
    exact eq
  · right
    rw [eq]
    exact_mod_cast (Nat.succ_le_of_lt h)

end FiniteTwirl
