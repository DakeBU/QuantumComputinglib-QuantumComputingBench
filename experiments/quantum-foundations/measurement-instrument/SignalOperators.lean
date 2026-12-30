import ExactConsumer

/-! The signal register is the high index. Fix the input sector and keep
every output sector to obtain the full family of measurement operators. -/

namespace QITInstrument

open QuantumBlockEncoding.BlockEncodingClassics
open QuantumBlockEncoding.QASCChapter9

/-- The system action from signal sector `a` to the recorded sector `j`. -/
noncomputable def signalKraus {s d : Nat}
    (U : Matrix (Fin (s*d)) (Fin (s*d)) ℂ) (a j : Fin s) : Matrix (Fin d) (Fin d) ℂ :=
  Matrix.of fun u v => U (productIndex j u) (productIndex a v)

private theorem sum_signal {s d : Nat} (f : Fin (s*d) → ℂ) :
    (∑ j : Fin s, ∑ u : Fin d, f (productIndex j u)) = ∑ k, f k := by
  have h := (finProdFinEquiv (m := s) (n := d)).sum_comp f
  rw [Fintype.sum_prod_type] at h
  have heq (j : Fin s) (u : Fin d) : finProdFinEquiv (j, u) = productIndex j u := by
    apply Fin.ext
    change u.val + d * j.val = j.val * d + u.val
    ac_rfl
  simpa only [heq] using h

/-- The inner products of clean input columns sum over every signal sector. -/
theorem signal_complete {s d : Nat} (U : Matrix (Fin (s*d)) (Fin (s*d)) ℂ)
    (a : Fin s) (hu : U ∈ Matrix.unitaryGroup (Fin (s*d)) ℂ) :
    (∑ j, (signalKraus U a j).conjTranspose * signalKraus U a j) = 1 := by
  have hU : U.conjTranspose * U = 1 := Matrix.mem_unitaryGroup_iff'.mp hu
  have hinj : Function.Injective (productIndex (system := d) a) := by
    intro i k h
    exact Fin.ext (Nat.add_left_cancel (congrArg Fin.val h))
  ext i k
  have h := congrArg (fun M : Matrix (Fin (s*d)) (Fin (s*d)) ℂ =>
    M (productIndex a i) (productIndex a k)) hU
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply, hinj.eq_iff] at h
  simp only [Matrix.sum_apply, Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply,
    signalKraus, Matrix.of_apply]
  exact (sum_signal (s := s) (d := d)
    (fun u => star (U u (productIndex a i)) * U u (productIndex a k))).trans h

/-- Recording the input sector again gives the existing clean output. -/
theorem signal_action {s d : Nat} (U : Matrix (Fin (s*d)) (Fin (s*d)) ℂ)
    (a : Fin s) (b : Fin d → ℂ) :
    (signalKraus U a a).mulVec b = cleanOutput U a b :=
  (cleanOutput_eq_blockAction U a b).symm

end QITInstrument
