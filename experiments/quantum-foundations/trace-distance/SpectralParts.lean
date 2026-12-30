import ChannelLift

/-! The positive spectral projection separates the two Jordan parts. -/

namespace StateTesting
open Matrix FiniteChannel
open scoped ComplexOrder

variable {d f : Nat}

open Unitary

theorem separate {H : Mat d} (h : H.IsHermitian) :
    ∃ P N E : Mat d, P.PosSemidef ∧ N.PosSemidef ∧ H = P - N ∧
      (conjStarAlgAut ℂ _ h.eigenvectorUnitary)
        (diagonal (fun i => (↑|h.eigenvalues i| : ℂ))) = P + N ∧
      E.PosSemidef ∧ (1 - E).PosSemidef ∧ E * E = E ∧ E * P = P ∧ E * N = 0 := by
  let a := h.eigenvalues
  let p := fun i => if 0 < a i then (a i : ℂ) else 0
  let n := fun i => if 0 < a i then (0 : ℂ) else -(a i : ℂ)
  let e := fun i => if 0 < a i then (1 : ℂ) else 0
  let R := conjStarAlgAut ℂ _ h.eigenvectorUnitary
  have positive (b : Fin d → ℂ) (hb : ∀ i, 0 ≤ b i) : (R (diagonal b)).PosSemidef := by
    exact (posSemidef_diagonal_iff.mpr hb).mul_mul_conjTranspose_same (h.eigenvectorUnitary : Mat d)
  refine ⟨R (diagonal p), R (diagonal n), R (diagonal e), positive p ?_, positive n ?_,
    ?_, ?_, positive e ?_, ?_, ?_, ?_, ?_⟩
  · intro i
    unfold p
    split
    · exact Complex.zero_le_real.mpr (le_of_lt ‹_›)
    · exact le_rfl
  · intro i
    unfold n
    split
    · exact le_rfl
    · rw [← Complex.ofReal_neg]
      exact Complex.zero_le_real.mpr (neg_nonneg.mpr (le_of_not_gt ‹_›))
  · rw [← map_sub, diagonal_sub]
    refine h.spectral_theorem.trans ?_
    apply congrArg R
    apply congrArg diagonal
    funext i
    change (a i : ℂ) = p i - n i
    by_cases h' : 0 < a i <;> simp [p, n, h']
  · rw [← map_add, diagonal_add]
    apply congrArg R
    apply congrArg diagonal
    funext i
    change (↑|a i| : ℂ) = p i + n i
    by_cases h' : 0 < a i
    · simp [p, n, h', abs_of_pos h']
    · simp [p, n, h', abs_of_nonpos (le_of_not_gt h')]
  · intro i
    unfold e
    split <;> simp
  · rw [← map_one R, ← map_sub, ← diagonal_one, diagonal_sub]
    apply positive
    intro i
    unfold e
    split <;> simp
  · rw [← map_mul, diagonal_mul_diagonal]
    congr 2
    funext i
    unfold e
    split <;> simp
  · rw [← map_mul, diagonal_mul_diagonal]
    congr 2
    funext i
    by_cases h' : 0 < a i <;> simp [p, e, h']
  · rw [← map_mul, diagonal_mul_diagonal, ← map_zero R, ← diagonal_zero]
    congr 2
    funext i
    by_cases h' : 0 < a i <;> simp [n, e, h']

end StateTesting
