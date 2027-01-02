import QuantumBlockEncoding.TensorTrainCanonical

open scoped BigOperators

set_option linter.unusedVariables false

theorem qcb_step_active : ∀ (l r B : ℕ) (hl : l ≤ B) (hr : r ≤ B) (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → Matrix.conjTranspose ((@QuantumBlockEncoding.TensorTrainCanonical.paddedCore l r B A).submatrix id (Fin.castLE hl)) * ((@QuantumBlockEncoding.TensorTrainCanonical.paddedCore l r B A).submatrix id (Fin.castLE hl)) = 1 := by
  intro l r B hl hr A hA
  ext a c
  rw [Matrix.mul_apply, Matrix.one_apply]
  exact QuantumBlockEncoding.TensorTrainCanonical.paddedCore_active_isometry hl hr A hA a c

theorem qcb_step_embed : ∀ (l r B : ℕ) (hl : l ≤ B) (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r) (v : Fin l → ℂ), ((@QuantumBlockEncoding.TensorTrainCanonical.paddedCore l r B A).mulVec (@QuantumBlockEncoding.TensorTrainCanonical.padVector l B v)) = ((@QuantumBlockEncoding.TensorTrainCanonical.paddedCore l r B A).submatrix id (Fin.castLE hl)).mulVec v := by
  intro l r B hl A v
  funext y
  exact QuantumBlockEncoding.TensorTrainCanonical.sum_padVector hl
    ((@QuantumBlockEncoding.TensorTrainCanonical.paddedCore l r B A) y) v

theorem qcb_step_mass : ∀ (l r B : ℕ) (hl : l ≤ B) (hr : r ≤ B) (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → ∀ v : Fin l → ℂ, (∑ y, star (((@QuantumBlockEncoding.TensorTrainCanonical.paddedCore l r B A).mulVec (@QuantumBlockEncoding.TensorTrainCanonical.padVector l B v)) y) * ((@QuantumBlockEncoding.TensorTrainCanonical.paddedCore l r B A).mulVec (@QuantumBlockEncoding.TensorTrainCanonical.padVector l B v)) y) = ∑ i, star (v i) * v i := by
  intro l r B hl hr A hA v
  let C := (@QuantumBlockEncoding.TensorTrainCanonical.paddedCore l r B A).submatrix id
    (Fin.castLE hl)
  have gram : C.conjTranspose * C = 1 := qcb_step_active l r B hl hr A hA
  rw [qcb_step_embed l r B hl A v]
  change dotProduct (star (C.mulVec v)) (C.mulVec v) = dotProduct (star v) v
  rw [Matrix.star_mulVec, Matrix.dotProduct_mulVec, Matrix.vecMul_vecMul, gram, Matrix.vecMul_one]

theorem qcb_step_failure : ∃ A : QuantumBlockEncoding.TensorTrainCanonical.Core 1 1, A * A.transpose = 1 ∧ (@QuantumBlockEncoding.TensorTrainCanonical.paddedCore 1 1 2 A) * Matrix.conjTranspose (@QuantumBlockEncoding.TensorTrainCanonical.paddedCore 1 1 2 A) ≠ 1 := by
  let A : QuantumBlockEncoding.TensorTrainCanonical.Core 1 1 :=
    fun _ out => if out.1 = 0 then 3 / 5 else 4 / 5
  refine ⟨A, ?_, ?_⟩
  · ext i j
    have h : i = j := Subsingleton.elim i j
    rw [Matrix.mul_apply, Matrix.one_apply, if_pos h, Fintype.sum_prod_type, Fin.sum_univ_two]
    simp only [Matrix.transpose_apply]
    norm_num [A]
  · intro eq
    have zero (a : Fin 2) :
        @QuantumBlockEncoding.TensorTrainCanonical.paddedCore 1 1 2 A (0, 1) a = 0 :=
      QuantumBlockEncoding.TensorTrainCanonical.paddedCore_inactive_output A 0 1 a (by decide)
    have h := congrFun (congrFun eq (0, 1)) (0, 1)
    simp [Matrix.mul_apply, zero] at h

theorem qcb_step_root : (∀ (l r B : ℕ) (hl : l ≤ B) (hr : r ≤ B) (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → Matrix.conjTranspose ((@QuantumBlockEncoding.TensorTrainCanonical.paddedCore l r B A).submatrix id (Fin.castLE hl)) * ((@QuantumBlockEncoding.TensorTrainCanonical.paddedCore l r B A).submatrix id (Fin.castLE hl)) = 1) ∧ (∀ (l r B : ℕ) (hl : l ≤ B) (hr : r ≤ B) (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → ∀ v : Fin l → ℂ, (∑ y, star (((@QuantumBlockEncoding.TensorTrainCanonical.paddedCore l r B A).mulVec (@QuantumBlockEncoding.TensorTrainCanonical.padVector l B v)) y) * ((@QuantumBlockEncoding.TensorTrainCanonical.paddedCore l r B A).mulVec (@QuantumBlockEncoding.TensorTrainCanonical.padVector l B v)) y) = ∑ i, star (v i) * v i) ∧ (∃ A : QuantumBlockEncoding.TensorTrainCanonical.Core 1 1, A * A.transpose = 1 ∧ (@QuantumBlockEncoding.TensorTrainCanonical.paddedCore 1 1 2 A) * Matrix.conjTranspose (@QuantumBlockEncoding.TensorTrainCanonical.paddedCore 1 1 2 A) ≠ 1) := by
  exact ⟨qcb_step_active, qcb_step_mass, qcb_step_failure⟩
