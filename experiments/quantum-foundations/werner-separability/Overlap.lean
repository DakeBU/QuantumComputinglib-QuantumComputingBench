import MixtureLayout

/-! Realize any permitted overlap using two orthogonal coordinate projections. -/

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {d : Nat}

theorem realize_overlap (hd : 1 < d) {s : ℝ} (hs : s ∈ Set.Icc (0 : ℝ) 1) :
    ∃ A B : Mat d, A.PosSemidef ∧ A.trace = 1 ∧ B.PosSemidef ∧
      B.trace = 1 ∧ (A * B).trace = (s : ℂ) := by
  let i : Fin d := ⟨0, Nat.zero_lt_of_lt hd⟩
  let j : Fin d := ⟨1, hd⟩
  have hji : j ≠ i := by simp [i, j]
  have hp (k : Fin d) : (Matrix.single k k (1 : ℂ)).PosSemidef := by
    simpa using posSemidef_conjTranspose_mul_self (Matrix.single k k (1 : ℂ))
  refine ⟨Matrix.single i i 1, s • Matrix.single i i 1 + (1 - s) • Matrix.single j j 1,
    hp i, trace_single_eq_same _ _, ((hp i).smul hs.1).add ((hp j).smul (sub_nonneg.mpr hs.2)),
    ?_, ?_⟩
  · simp [Complex.real_smul]
  · simp [trace_single_mul, hji, Complex.real_smul]

end FiniteTwirl
