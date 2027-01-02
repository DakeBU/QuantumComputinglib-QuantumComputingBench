import ProbeEnsemble
import PureMaximum
import ChannelReference

namespace ChannelTesting
open Matrix FiniteChannel StateTesting QITMarginal
open scoped ComplexOrder

variable {d f r s : Nat}

/-- Trace preservation applied also to off-diagonal blocks of the reference. -/
theorem output_state {Φ : Process d f} (hc : CP Φ) (ht : TP Φ)
    {X : Joint d r} (hx : X.PosSemidef) (tx : X.trace = 1) :
    (readout Φ X).PosSemidef ∧ (readout Φ X).trace = 1 := by
  have tr {n : Nat} (Z : Joint n r) :
      (traceRight (Z.submatrix Prod.swap Prod.swap)).trace = Z.trace := by
    rw [trace_traceRight]
    exact (Equiv.prodComm (Fin r) (Fin n)).sum_comp Z.diag
  refine ⟨(hc (Fin r) X hx).submatrix _, ?_⟩
  calc
    _ = (amplify Φ X).trace := finProdFinEquiv.symm.sum_comp (amplify Φ X).diag
    _ = X.trace := by rw [← tr, (tp_reference Φ).mp ht (Fin r) X, tr]
    _ = 1 := tx

theorem pure_test {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1)
    {v : Fin d × Fin r → ℂ} (hv : star v ⬝ᵥ v = 1) :
    let X := vecMulVec v (star v)
    (∀ E, IsTest E → success p (readout Φ X) (readout Ψ X) E ≤ pureScore Φ Ψ p v) ∧
    ∃ E, IsTest E ∧ E * E = E ∧
      success p (readout Φ X) (readout Ψ X) E = pureScore Φ Ψ p v := by
  intro X
  have hx := posSemidef_vecMulVec_self_star v
  have tx : X.trace = 1 := by unfold X; rw [trace_vecMulVec, dotProduct_comm, hv]
  obtain ⟨a, b⟩ := output_state hc ht hx tx
  obtain ⟨c, e⟩ := output_state hk hu hx tx
  exact binary_optimum a c b e hp hq

theorem pure_ceiling {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) (b : ℝ) :
    b ∈ upperBounds (outcomes Φ Ψ p r) ↔
      ∀ v : Fin d × Fin r → ℂ, star v ⬝ᵥ v = 1 → pureScore Φ Ψ p v ≤ b := by
  constructor
  · intro h v hv
    obtain ⟨E, he, _, hit⟩ := (pure_test hc ht hk hu hp hq hv).2
    exact h ⟨_, E, posSemidef_vecMulVec_self_star v,
      by rw [trace_vecMulVec, dotProduct_comm, hv], he, hit⟩
  · rintro h _ ⟨X, E, hx, tx, he, rfl⟩
    obtain ⟨w, v, hw, tw, hv, hX⟩ := probe_ensemble hx tx
    rw [hX, score_ensemble]
    refine (Finset.sum_le_sum (g := fun i => w i * b) ?_).trans_eq ?_
    · intro i _
      exact mul_le_mul_of_nonneg_left
        (((pure_test hc ht hk hu hp hq (hv i)).1 E he).trans (h (v i) (hv i))) (hw i)
    · rw [← Finset.sum_mul, tw, one_mul]

theorem one_use_optimum {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) (hd : 0 < d) (hr : 0 < r) :
    ∃ (v : Fin d × Fin r → ℂ) (E : Mat (f * r)), star v ⬝ᵥ v = 1 ∧
      IsTest E ∧ E * E = E ∧
      success p (readout Φ (vecMulVec v (star v))) (readout Ψ (vecMulVec v (star v))) E =
        pureScore Φ Ψ p v ∧ IsGreatest (outcomes Φ Ψ p r) (pureScore Φ Ψ p v) := by
  obtain ⟨v, hv, best⟩ := pure_maximum Φ Ψ p hd hr
  obtain ⟨E, he, sq, hit⟩ := (pure_test hc ht hk hu hp hq hv).2
  refine ⟨v, E, hv, he, sq, hit, ?_, (pure_ceiling hc ht hk hu hp hq _).mpr best⟩
  exact ⟨_, E, posSemidef_vecMulVec_self_star v,
    by rw [trace_vecMulVec, dotProduct_comm, hv], he, hit⟩

end ChannelTesting
