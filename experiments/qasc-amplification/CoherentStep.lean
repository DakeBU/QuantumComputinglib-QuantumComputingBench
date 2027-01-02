import ScaleAA

namespace CoherentSignal
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Real

variable {n s d : Nat}

theorem reflection (U : FiniteMatrix n n ℂ) (x z : StateVector n ℂ)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ) :
    applyVec U (mirror x (applyVec U.conjTranspose z)) = mirror (applyVec U x) z := by
  have hU : U * U.conjTranspose = 1 := _root_.Matrix.mem_unitaryGroup_iff.mp hu
  simp only [applyVec, mirror, _root_.Matrix.mulVec_sub, _root_.Matrix.mulVec_smul,
    _root_.Matrix.mulVec_mulVec, hU, _root_.Matrix.one_mulVec, _root_.Matrix.star_mulVec,
    _root_.Matrix.dotProduct_mulVec]

theorem total (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ) (hx : weight Finset.univ x = 1) :
    weight Finset.univ (applyVec U x) = 1 :=
  (unitary_weight U x hu).trans hx

theorem complement (v : StateVector n ℂ) (S : Finset (Fin n))
    (hv : weight Finset.univ v = 1) : weight Sᶜ v = 1 - weight S v :=
  eq_sub_of_add_eq' ((Finset.sum_add_sum_compl S (fun i => Complex.normSq (v i))).trans hv)

theorem bounds (v : StateVector n ℂ) (S : Finset (Fin n))
    (hv : weight Finset.univ v = 1) : 0 ≤ weight S v ∧ weight S v ≤ 1 := by
  have pos (T : Finset (Fin n)) : 0 ≤ weight T v :=
    Finset.sum_nonneg (fun _ _ => Complex.normSq_nonneg _)
  exact ⟨pos S, sub_nonneg.mp ((complement v S hv) ▸ pos Sᶜ)⟩

private theorem overlap (v : StateVector n ℂ) (S : Finset (Fin n))
    (c : ℝ × ℝ) (hv : weight Finset.univ v = 1) :
    dotProduct (star v) (flip S (scaled S v c)) =
      -c.1 * (weight S v : ℂ) + c.2 * (1 - (weight S v : ℂ)) := by
  have cast (T : Finset (Fin n)) :
      (weight T v : ℂ) = ∑ i ∈ T, star (v i) * v i := by
    refine (map_sum Complex.ofRealHom (fun i => Complex.normSq (v i)) T).trans ?_
    exact Finset.sum_congr rfl (fun _ _ => Complex.normSq_eq_conj_mul_self)
  have hc : 1 - (weight S v : ℂ) = (weight Sᶜ v : ℂ) := by
    rw [complement v S hv, Complex.ofReal_sub, Complex.ofReal_one]
  rw [hc, cast, cast, Finset.mul_sum, Finset.mul_sum, dotProduct,
    ← Finset.sum_add_sum_compl S]
  congr 1
  · refine Finset.sum_congr rfl fun i hi => ?_
    simp only [Pi.star_apply, flip, scaled, if_pos hi]
    ring
  · refine Finset.sum_congr rfl fun i hi => ?_
    have hi' := Finset.mem_compl.mp hi
    simp only [Pi.star_apply, flip, scaled, if_neg hi']
    ring

theorem trajectory (U : FiniteMatrix n n ℂ) (x : StateVector n ℂ)
    (S : Finset (Fin n)) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin n) ℂ)
    (hx : weight Finset.univ x = 1) (k : ℕ) :
    let v := applyVec U x
    run U x S k = scaled S v (coeff (weight S v) k) := by
  intro v
  induction k with
  | zero =>
    funext i
    simp [run, scaled, coeff, v]
  | succ k ih =>
    rw [run, reflection U x _ hu, ih]
    change mirror v _ = _
    rw [mirror, overlap v S _ (total U x hu hx)]
    funext i
    by_cases hi : i ∈ S <;> simp [flip, scaled, hi, coeff] <;> ring

end CoherentSignal
