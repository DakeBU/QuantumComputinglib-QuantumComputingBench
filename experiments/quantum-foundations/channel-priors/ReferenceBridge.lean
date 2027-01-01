import PriorLayout

namespace ChannelTesting
open Matrix FiniteChannel StateTesting
open scoped ComplexOrder

/-- With a singleton reference, flattening leaves the two system coordinates in order. -/
private theorem readout_single (Φ : Process 2 2) (X : Joint 2 1) :
    readout Φ X = Φ (X.submatrix (fun i => (i, 0)) (fun i => (i, 0))) := by
  have idx (i : Fin 2) : (finProdFinEquiv (m := 2) (n := 1)).symm i = (i, 0) := by
    fin_cases i <;> rfl
  ext i j
  rw [readout, submatrix_apply, idx, idx]
  rfl

theorem single_scores (p : ℝ) :
    scores p 1 = {s | ∃ ρ E : Mat 2, ρ.PosSemidef ∧ ρ.trace = 1 ∧ IsTest E ∧
      success p ρ (qubitNoise ρ) E = s} := by
  let e := Equiv.prodUnique (Fin 2) (Fin 1)
  ext s
  constructor
  · rintro ⟨X, E, hx, tx, he, hs⟩
    rw [readout_single, readout_single] at hs
    exact ⟨X.submatrix e.symm e.symm, E, hx.submatrix _, (e.symm.sum_comp X.diag).trans tx, he, hs⟩
  · rintro ⟨ρ, E, hρ, tρ, he, hs⟩
    refine ⟨ρ.submatrix e e, E, hρ.submatrix _, (e.sum_comp ρ.diag).trans tρ, he, ?_⟩
    rw [readout_single, readout_single]
    exact hs

/-- Trace preservation on each system block preserves the reference marginal. -/
private theorem output_gain {r : Nat} {Φ : Process 2 2} (hc : CP Φ) (ht : TP Φ)
    {X : Joint 2 r} (hx : X.PosSemidef) (tx : X.trace = 1)
    {E : Mat (2 * r)} (he : IsTest E) : gain E (readout Φ X) ≤ 1 := by
  let e := Equiv.prodComm (Fin r) (Fin 2)
  have tr (Y : Joint 2 r) : Y.trace = (QITMarginal.traceRight (Y.submatrix e e)).trace := by
    rw [QITMarginal.trace_traceRight]
    exact (e.sum_comp Y.diag).symm
  have same : QITMarginal.traceRight ((amplify Φ X).submatrix e e) =
      QITMarginal.traceRight (X.submatrix e e) := by
    ext a b
    exact ht (X.submatrix (fun i => (i, a)) (fun j => (j, b)))
  have flat : (readout Φ X).trace = (amplify Φ X).trace :=
    finProdFinEquiv.symm.sum_comp (amplify Φ X).diag
  refine (gain_le he ((hc (Fin r) X hx).submatrix finProdFinEquiv.symm)).trans_eq ?_
  change (readout Φ X).trace.re = 1
  rw [flat, tr, same, ← tr, tx, Complex.one_re]

/-- Both conditional gains must be one for a perfect balanced test. -/
theorem assisted_scores {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) {r : Nat} (hr : 2 ≤ r) :
    IsGreatest (scores p r) 1 := by
  obtain ⟨hc, ht, hn, hu, threshold⟩ := qubit_threshold
  have bounds {X : Joint 2 r} {E : Mat (2 * r)} (hx : X.PosSemidef) (tx : X.trace = 1)
      (he : IsTest E) :
      gain E (readout LinearMap.id X) ≤ 1 ∧ gain (1 - E) (readout qubitNoise X) ≤ 1 :=
    ⟨output_gain hc ht hx tx he, output_gain hn hu hx tx ⟨he.2, by simpa using he.1⟩⟩
  constructor
  · obtain ⟨X, hx, tx, E, he, hit⟩ := (threshold r).mpr hr
    obtain ⟨a, b⟩ := bounds hx tx he
    refine ⟨X, E, hx, tx, he, ?_⟩
    unfold success at hit ⊢
    have ha := a.antisymm (by linarith only [hit, b])
    have hb := b.antisymm (by linarith only [hit, a])
    rw [ha, hb, mul_one, mul_one, add_sub_cancel]
  · rintro _ ⟨X, E, hx, tx, he, rfl⟩
    obtain ⟨a, b⟩ := bounds hx tx he
    unfold success
    exact (add_le_add (mul_le_of_le_one_right hp a)
      (mul_le_of_le_one_right (sub_nonneg.mpr hq) b)).trans_eq (add_sub_cancel _ _)

end ChannelTesting
