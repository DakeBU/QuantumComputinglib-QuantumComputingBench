import TestBounds

/-! Priors include the deterministic endpoints. -/

namespace StateTesting
open Matrix FiniteChannel
open scoped ComplexOrder

variable {d f : Nat}

theorem gain_smul (E H : Mat d) (p : ℝ) : gain E (p • H) = p * gain E H := by
  simp [gain, Matrix.trace_smul, Complex.real_smul]

theorem binary_optimum {ρ σ : Mat d} (hρ : ρ.PosSemidef) (hσ : σ.PosSemidef)
    (tρ : ρ.trace = 1) (tσ : σ.trace = 1) {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) :
    let b := (1 + mass (p • ρ - (1 - p) • σ)) / 2
    (∀ E, IsTest E → success p ρ σ E ≤ b) ∧
    ∃ E, IsTest E ∧ E * E = E ∧ success p ρ σ E = b := by
  intro b
  let H := p • ρ - (1 - p) • σ
  have herm : H.IsHermitian :=
    (hρ.smul hp).isHermitian.sub (hσ.smul (sub_nonneg.mpr hq)).isHermitian
  have tr : H.trace.re = p - (1 - p) := by
    simp [H, trace_sub, trace_smul, tρ, tσ, Complex.real_smul]
  have offset (E : Mat d) : success p ρ σ E = 1 - p + gain E H := by
    rw [success, gain_complement, tσ, Complex.one_re]
    unfold H
    rw [gain_sub, gain_smul, gain_smul]
    ring
  have best : b = 1 - p + (mass H + H.trace.re) / 2 := by
    change (1 + mass H) / 2 = _
    rw [tr]
    ring
  obtain ⟨bound, E, he, idem, witness⟩ := variational herm
  constructor
  · intro F hf
    rw [offset, best]
    exact add_le_add_right (bound F hf) _
  · exact ⟨E, he, idem, by rw [offset, best, witness]⟩

theorem balanced {ρ σ : Mat d} (hρ : ρ.PosSemidef) (hσ : σ.PosSemidef)
    (tρ : ρ.trace = 1) (tσ : σ.trace = 1) :
    (∀ E, IsTest E → success (1/2) ρ σ E ≤ (1 + gap ρ σ) / 2) ∧
    ∃ E, IsTest E ∧ E * E = E ∧ success (1/2) ρ σ E = (1 + gap ρ σ) / 2 := by
  obtain ⟨bound, E, he, idem, witness⟩ :=
    gap_test hρ.isHermitian hσ.isHermitian (tρ.trans tσ.symm)
  constructor
  · intro F hf
    rw [success, gain_complement, tσ, Complex.one_re]
    linarith only [bound F hf]
  · refine ⟨E, he, idem, ?_⟩
    rw [success, gain_complement, tσ, Complex.one_re]
    linarith only [witness]

theorem binary_projections {E : Mat d} (he : IsTest E) (idem : E * E = E) :
    (1 - E).IsHermitian ∧ (1 - E) * (1 - E) = 1 - E ∧
    E * (1 - E) = 0 ∧ (1 - E) * E = 0 := by
  have right : E * (1 - E) = 0 := by rw [Matrix.mul_sub, mul_one, idem, sub_self]
  exact ⟨he.2.isHermitian, by rw [Matrix.sub_mul, one_mul, right, sub_zero],
    right, by rw [Matrix.sub_mul, one_mul, idem, sub_self]⟩

end StateTesting
