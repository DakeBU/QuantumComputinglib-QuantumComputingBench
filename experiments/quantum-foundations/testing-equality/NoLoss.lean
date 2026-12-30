import Separation
import Decision

/-! Perfect discrimination and equality after applying a channel. -/

namespace StateTesting
open Matrix FiniteChannel
open scoped MatrixOrder ComplexOrder

variable {d f : Nat}

theorem perfect_iff {ρ σ : Mat d} (hρ : ρ.PosSemidef) (hσ : σ.PosSemidef)
    (tρ : ρ.trace = 1) (tσ : σ.trace = 1) {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) :
    (∃ E, IsTest E ∧ success p ρ σ E = 1) ↔ p = 0 ∨ p = 1 ∨ ρ * σ = 0 := by
  let P := p • ρ
  let N := (1 - p) • σ
  have hP : P.PosSemidef := hρ.smul hp
  have hN : N.PosSemidef := hσ.smul (sub_nonneg.mpr hq)
  have total : P.trace.re + N.trace.re = 1 := by
    simp [P, N, trace_smul, tρ, tσ, Complex.real_smul]
  have perfect : mass (P - N) = 1 ↔ p = 0 ∨ p = 1 ∨ ρ * σ = 0 := by
    calc
      _ ↔ P * N = 0 := by rw [← mass_add_iff hP hN, total]
      _ ↔ _ := by
        rw [show P * N = p • (1 - p) • (ρ * σ) by
          unfold P N
          rw [Matrix.smul_mul, Matrix.mul_smul], smul_eq_zero, smul_eq_zero, sub_eq_zero, eq_comm (a := (1 : ℝ))]
  obtain ⟨bound, E, he, _, best⟩ := binary_optimum hρ hσ tρ tσ hp hq
  constructor
  · rintro ⟨F, hf, hit⟩
    have h : success p ρ σ F ≤ (1 + mass (P - N)) / 2 := bound F hf
    exact perfect.mp (by linarith only [difference_le hP hN, h, total, hit])
  · intro h
    refine ⟨E, he, best.trans ?_⟩
    change (1 + mass (P - N)) / 2 = 1
    rw [perfect.mpr h]
    norm_num

theorem positive_equality {Φ : Process d f}
    (hp : ∀ X, X.PosSemidef → (Φ X).PosSemidef) (ht : TP Φ)
    {P N : Mat d} (hP : P.PosSemidef) (hN : N.PosSemidef) (orth : P * N = 0) :
    mass (Φ (P - N)) = mass (P - N) ↔ Φ P * Φ N = 0 := by
  rw [map_sub, (mass_add_iff hP hN).mpr orth, ← ht P, ← ht N]
  exact mass_add_iff (hp P hP) (hp N hN)

theorem channel_equality {Φ : Process d f} (hc : CP Φ) (ht : TP Φ)
    {ρ σ : Mat d} (hρ : ρ.IsHermitian) (hσ : σ.IsHermitian) :
    ∃ P N : Mat d, P.PosSemidef ∧ N.PosSemidef ∧ P * N = 0 ∧ ρ - σ = P - N ∧
      (gap (Φ ρ) (Φ σ) = gap ρ σ ↔ Φ P * Φ N = 0) := by
  obtain ⟨P,N,E,hP,hN,h,_,he,_,hit,miss⟩ := jordan (hρ.sub hσ)
  have orth := separated_product he hP hit miss
  refine ⟨P,N,hP,hN,orth,h,?_⟩
  rw [gap, gap, ← map_sub, h, div_left_inj' (by norm_num : (2 : ℝ) ≠ 0)]
  exact positive_equality (channel_positive hc ht) ht hP hN orth

end StateTesting
