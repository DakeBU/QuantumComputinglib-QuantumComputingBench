import ChannelLayout

/-! Extension by identity and tests on a basis of matrix units. -/

namespace FiniteChannel
open Matrix QITInstrument QITMarginal
open scoped ComplexOrder Kronecker

variable {d f r : Nat}

theorem amplify_tensor {R : Type} (Φ : Process d f) (X : Mat d) (Y : Matrix R R ℂ) :
    amplify Φ (X ⊗ₖ Y) = (Φ X) ⊗ₖ Y := by
  ext ⟨a,p⟩ ⟨b,q⟩
  have h : (Matrix.of fun i j => (X ⊗ₖ Y) (i,p) (j,q)) = Y p q • X := by
    ext i j
    simp only [Matrix.of_apply, kronecker_apply, Matrix.smul_apply, smul_eq_mul, mul_comm]
  simp only [amplify, of_apply, h, map_smul, Matrix.smul_apply, smul_eq_mul]
  rw [kronecker_apply, mul_comm]

theorem omega_test (Φ : Process d f) :
    let Ω := fun p : Fin d × Fin d => (1 : Mat d) p.1 p.2
    amplify Φ (vecMulVec Ω (star Ω)) = choi Φ := by
  intro Ω
  ext ⟨a,i⟩ ⟨b,j⟩
  have h : (Matrix.of fun k l => vecMulVec Ω (star Ω) (k,i) (l,j)) =
      Matrix.single i j 1 := by
    ext k l
    by_cases hi : i = k
    · subst k
      simp [vecMulVec_apply, Ω, Matrix.single_apply, one_apply, eq_comm]
    · simp [vecMulVec_apply, Ω, one_apply, hi, Ne.symm hi]
  exact congrArg (fun X => Φ X a b) h

theorem cp_choi (Φ : Process d f) (h : CP Φ) : (choi Φ).PosSemidef := by
  rw [← omega_test]
  exact h _ _ (posSemidef_vecMulVec_self_star _)

theorem units (X : Mat d) :
    X = ∑ i, ∑ j, X i j • (Matrix.single i j 1 : Mat d) := by
  simpa only [Matrix.smul_single, smul_eq_mul, mul_one] using Matrix.matrix_eq_sum_single X

private theorem tr_single (i j : Fin d) :
    (Matrix.single i j (1 : ℂ)).trace = (1 : Mat d) i j := by
  by_cases h : j = i
  · subst j
    simp [Matrix.trace]
  · simp [Matrix.trace, one_apply, Ne.symm h]

theorem tp_iff (Φ : Process d f) :
    TP Φ ↔ outputTrace Φ = 1 := by
  constructor
  · intro h
    ext i j
    exact (h (Matrix.single i j 1)).trans (tr_single i j)
  · intro h X
    have t (i j : Fin d) : (Φ (Matrix.single i j 1)).trace =
        (Matrix.single i j (1 : ℂ)).trace :=
      (congrArg (fun M : Mat d => M i j) h).trans (tr_single i j).symm
    rw [units X]
    simp only [map_sum, map_smul, Matrix.trace_sum, Matrix.trace_smul, t]

end FiniteChannel
