import Lean
import QuantumBlockEncoding.HermiteCutRank
import QuantumBlockEncoding.Robin.ComplexLCU
import QuantumBlockEncoding.TensorTrainCanonical
open scoped BigOperators
universe u v

theorem repair_b0c5d76c : ¬ (∀ {l r : ℕ} (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → ∀ v : Fin l → ℝ, QuantumBlockEncoding.TensorTrainCanonical.mass (Matrix.vecMul v A) = 1) :=
by
  intro h
  let A : QuantumBlockEncoding.TensorTrainCanonical.Core 1 1 := fun _ out => if out.1 = 0 then 1 else 0
  have hA : A * A.transpose = 1 := by
      ext a c
      fin_cases a
      fin_cases c
      change (∑ out : Fin 2 × Fin 1, A 0 out * A 0 out) = 1
      norm_num [A, Matrix.mul_apply, Matrix.transpose_apply,
        Matrix.one_apply, Fintype.sum_prod_type, Fin.sum_univ_two, Fin.sum_univ_one]
  have bad := h A hA (fun _ => 2)
  norm_num [QuantumBlockEncoding.TensorTrainCanonical.mass, Matrix.vecMul, dotProduct, A,
    Fintype.sum_prod_type, Fin.sum_univ_two] at bad

theorem repair_c947872c : ¬ (∀ (A : QuantumBlockEncoding.TensorTrainCanonical.Core 1 2), A * A.transpose = 1 → (fun (out : Fin 2 × Fin 2) (a : Fin 1) => (A a (out.2, out.1) : ℂ)) = QuantumBlockEncoding.TensorTrainCanonical.complexCore A) :=
by
  intro h
  let A : QuantumBlockEncoding.TensorTrainCanonical.Core 1 2 := fun _ out => if out = (1, 0) then 1 else 0
  have hA : A * A.transpose = 1 := by
      ext a c
      fin_cases a
      fin_cases c
      change (∑ out : Fin 2 × Fin 2, A 0 out * A 0 out) = 1
      norm_num [A, Matrix.mul_apply, Matrix.transpose_apply,
        Matrix.one_apply, Fintype.sum_prod_type, Fin.sum_univ_two, Fin.sum_univ_one]
  have bad := congrFun (congrFun (h A hA) (0, 1)) 0
  norm_num [A, QuantumBlockEncoding.TensorTrainCanonical.complexCore] at bad

theorem repair_d883d091 : ¬ (∀ {l r : ℕ} (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → (QuantumBlockEncoding.TensorTrainCanonical.complexCore A) * (QuantumBlockEncoding.TensorTrainCanonical.complexCore A).conjTranspose = 1) :=
by
  intro h
  let A : QuantumBlockEncoding.TensorTrainCanonical.Core 1 1 := fun _ out => if out.1 = 0 then 1 else 0
  have hA : A * A.transpose = 1 := by
      ext a c
      fin_cases a
      fin_cases c
      change (∑ out : Fin 2 × Fin 1, A 0 out * A 0 out) = 1
      norm_num [A, Matrix.mul_apply, Matrix.transpose_apply,
        Matrix.one_apply, Fintype.sum_prod_type, Fin.sum_univ_two, Fin.sum_univ_one]
  have bad := congrFun (congrFun (h A hA) (1, 0)) (1, 0)
  norm_num [A, QuantumBlockEncoding.TensorTrainCanonical.complexCore, Matrix.mul_apply,
    Matrix.conjTranspose_apply, Matrix.one_apply] at bad

theorem repair_badaa09e : ∀ {coefficient : Type} {selector : Type} {system : Type} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [fx : Fintype system] [dx : DecidableEq system] (permutation : selector → system ≃ system), (@QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dx (fun s => (permutation s).symm) * @QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dx permutation = 1) ∧ (@QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dx permutation * @QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dx (fun s => (permutation s).symm) = 1) :=
by
  intro coefficient selector system fc dc fs ds fx dx permutation
  have undo (p : selector → system ≃ system) :
      QuantumBlockEncoding.Robin.ComplexLCU.selectLift
          (coefficient := coefficient) (fun s => (p s).symm) *
        QuantumBlockEncoding.Robin.ComplexLCU.selectLift p = 1 := by
    change QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix
          (QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv
            (coefficient := coefficient) (fun s => (p s).symm)) *
        QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix
          (QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv p) = 1
    rw [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul]
    have cancel :
        (QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv
          (coefficient := coefficient) p).trans
          (QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv
            (fun s => (p s).symm)) = Equiv.refl _ := by
      ext ⟨c, s, x⟩ <;>
        simp [QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv]
    rw [cancel]
    ext row column
    simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix,
      Matrix.one_apply]
    rfl
  exact ⟨undo permutation, by simpa using undo (fun s => (permutation s).symm)⟩


theorem qcb_step_expansion : ∀ {α : Type u} {β : Type v} (p : Polynomial ℝ) (d : ℕ) (hd : p.natDegree ≤ d) (row : α → ℝ) (col : β → ℝ), ∀ x y, p.eval (row x + col y) = ∑ i : Fin (d + 1), (Polynomial.taylor (row x) p).coeff (i : ℕ) * col y ^ (i : ℕ) :=
by
  intro α β p d hd row col x y
  have hdegree : (Polynomial.taylor (row x) p).natDegree < d + 1 := by
    rw [Polynomial.natDegree_taylor]
    omega
  have he := Polynomial.eval_eq_sum_range' hdegree (col y)
  rw [Polynomial.taylor_eval, ← Fin.sum_univ_eq_sum_range] at he
  simpa only [add_comm] using he

theorem qcb_step_rank_bridge : ∀ {α : Type u} {β : Type v} [Fintype β] (d : ℕ) {F : Matrix α β ℝ}, @QuantumBlockEncoding.HermiteCutRank.FactorsThrough α β (Fin (d + 1)) inferInstance F → F.rank ≤ d + 1 :=
by
  intro α β inst d F h
  obtain ⟨A, B, hAB⟩ := h
  have hmul : F = A * B := by
    ext x y
    rw [Matrix.mul_apply]
    exact hAB x y
  rw [hmul]
  simpa using (Matrix.rank_mul_le_left A B).trans (Matrix.rank_le_card_width A)

theorem qcb_step_factorization : ∀ {α : Type u} {β : Type v} (p : Polynomial ℝ) (d : ℕ) (hd : p.natDegree ≤ d) (row : α → ℝ) (col : β → ℝ), @QuantumBlockEncoding.HermiteCutRank.FactorsThrough α β (Fin (d + 1)) inferInstance (fun x y => p.eval (row x + col y)) :=
by
  intro α β p d hd row col
  refine ⟨(fun x i => (Polynomial.taylor (row x) p).coeff (i : ℕ)),
    (fun i y => col y ^ (i : ℕ)), ?_⟩
  ext x y
  simpa only [Matrix.mul_apply] using (qcb_step_expansion p d hd row col x y)

theorem qcb_step_root : ∀ {α : Type u} {β : Type v} [Fintype β] (p : Polynomial ℝ) (d : ℕ) (hd : p.natDegree ≤ d) (row : α → ℝ) (col : β → ℝ), (∀ x y, p.eval (row x + col y) = ∑ i : Fin (d + 1), (Polynomial.taylor (row x) p).coeff (i : ℕ) * col y ^ (i : ℕ)) ∧ @QuantumBlockEncoding.HermiteCutRank.FactorsThrough α β (Fin (d + 1)) inferInstance (fun x y => p.eval (row x + col y)) ∧ (Matrix.rank (fun x y => p.eval (row x + col y) : Matrix α β ℝ) ≤ d + 1) :=
by
  intro α β inst p d hd row col
  refine ⟨qcb_step_expansion p d hd row col,
    qcb_step_factorization p d hd row col, ?_⟩
  exact qcb_step_rank_bridge d (qcb_step_factorization p d hd row col)

#print axioms repair_b0c5d76c
#print axioms repair_c947872c
#print axioms repair_d883d091
#print axioms repair_badaa09e
#print axioms qcb_step_expansion
#print axioms qcb_step_rank_bridge
#print axioms qcb_step_factorization
#print axioms qcb_step_root
