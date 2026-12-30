import ExactConsumer

/-! Accepted and rejected Born weights for an arbitrary signal sector. -/

namespace QuantumBlockEncoding.QASCChapter9

open ConcreteSemantics BlockEncodingClassics
open scoped BigOperators

private theorem signal_injective {s d : Nat} (a : Fin s) :
    Function.Injective (productIndex (system := d) a) := by
  intro i j h
  apply Fin.ext
  exact Nat.add_left_cancel (congrArg Fin.val h)

theorem cleanInput_weight {s d : Nat} (a : Fin s) (b : StateVector d ℂ) :
    (∑ k, Complex.normSq (cleanInput a b k)) = ∑ i, Complex.normSq (b i) := by
  let S := Finset.univ.image (productIndex (system := d) a)
  have inj := signal_injective (d := d) a
  have hS : ∀ k ∈ (Finset.univ : Finset (Fin (s*d))), k ∉ S →
      Complex.normSq (cleanInput a b k) = 0 := by
    intro k _ hk
    have hne : ∀ j : Fin d, productIndex a j ≠ k := by
      intro j hj
      exact hk (Finset.mem_image.mpr ⟨j, Finset.mem_univ _, hj⟩)
    simp [cleanInput, Finset.sum_apply, basisKet_apply, hne]
  rw [← Finset.sum_subset (Finset.subset_univ S) hS]
  unfold S
  rw [Finset.sum_image inj.injOn]
  apply Finset.sum_congr rfl
  intro i _
  simp [cleanInput, Finset.sum_apply, basisKet_apply, inj.eq_iff]

private theorem born_as_dot {d : Nat} (v : StateVector d ℂ) :
    ((∑ i, Complex.normSq (v i) : ℝ) : ℂ) = dotProduct (star v) v := by
  refine (map_sum Complex.ofRealHom (fun i => Complex.normSq (v i)) Finset.univ).trans ?_
  exact Finset.sum_congr rfl (fun _ _ => Complex.normSq_eq_conj_mul_self)

theorem unitary_weight {d : Nat} (U : FiniteMatrix d d ℂ) (v : StateVector d ℂ)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin d) ℂ) :
    (∑ k, Complex.normSq (applyVec U v k)) = ∑ i, Complex.normSq (v i) := by
  have hU : U.conjTranspose * U = 1 := (_root_.Matrix.mem_unitaryGroup_iff').mp hu
  apply Complex.ofReal_injective
  rw [born_as_dot, born_as_dot, applyVec, _root_.Matrix.star_mulVec,
    ← _root_.Matrix.dotProduct_mulVec, _root_.Matrix.mulVec_mulVec, hU, _root_.Matrix.one_mulVec]

theorem cleanOutput_weight_add_rejected {s d : Nat}
    (U : FiniteMatrix (s*d) (s*d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s*d)) ℂ) :
    (∑ i, Complex.normSq (cleanOutput U a b i)) +
      (∑ k ∈ (Finset.univ.image (productIndex (system := d) a))ᶜ,
        Complex.normSq (applyVec U (cleanInput a b) k)) = ∑ i, Complex.normSq (b i) := by
  have h := Finset.sum_add_sum_compl (Finset.univ.image (productIndex (system := d) a))
    (fun k => Complex.normSq (applyVec U (cleanInput a b) k))
  rw [Finset.sum_image (signal_injective a).injOn, unitary_weight U _ hu, cleanInput_weight] at h
  exact h

theorem cleanOutput_probability_le_one {s d : Nat}
    (U : FiniteMatrix (s*d) (s*d) ℂ) (a : Fin s) (b : StateVector d ℂ)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s*d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1) :
    (∑ i, Complex.normSq (cleanOutput U a b i)) ≤ 1 := by
  rw [← hb, ← cleanOutput_weight_add_rejected U a b hu]
  exact le_add_of_nonneg_right (Finset.sum_nonneg fun _ _ => Complex.normSq_nonneg _)

#print axioms cleanOutput_weight_add_rejected
#print axioms cleanOutput_probability_le_one

end QuantumBlockEncoding.QASCChapter9
