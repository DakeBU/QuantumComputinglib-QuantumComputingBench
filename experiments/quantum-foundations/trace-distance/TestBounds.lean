import TestLayout
import SpectralParts

/-! Optimization over all binary effects, including indefinite inputs. -/

namespace StateTesting
open Matrix FiniteChannel
open scoped ComplexOrder

variable {d f : Nat}

open scoped MatrixOrder

theorem jordan {H : Mat d} (h : H.IsHermitian) :
    ∃ P N E : Mat d, P.PosSemidef ∧ N.PosSemidef ∧ H = P - N ∧
      mass H = P.trace.re + N.trace.re ∧
      IsTest E ∧ E * E = E ∧ E * P = P ∧ E * N = 0 := by
  obtain ⟨P, N, E, hp, hn, sub, total, he, he', idem, hit, miss⟩ := separate h
  refine ⟨P, N, E, hp, hn, sub, ?_, ⟨he, he'⟩, idem, hit, miss⟩
  have hsum : CFC.abs H = P + N := by
    rw [CFC.abs_eq_cfc_norm H, h.cfc_eq, IsHermitian.cfc]
    simp only [Function.comp_def, Real.norm_eq_abs]
    exact total
  rw [mass, hsum, trace_add, Complex.add_re]

theorem gain_nonneg {E P : Mat d} (he : E.PosSemidef) (hp : P.PosSemidef) :
    0 ≤ gain E P := by
  obtain ⟨V,hv⟩ := psd_columns P P.rank hp le_rfl
  rw [gain, ← hv, ← Matrix.mul_assoc, trace_mul_cycle]
  exact (Complex.nonneg_iff.mp (he.conjTranspose_mul_mul_same V).trace_nonneg).1

theorem gain_complement (E H : Mat d) : gain (1 - E) H = H.trace.re - gain E H := by
  rw [gain, Matrix.sub_mul, one_mul, trace_sub, Complex.sub_re, gain]

theorem gain_sub (E P N : Mat d) : gain E (P - N) = gain E P - gain E N := by
  rw [gain, Matrix.mul_sub, trace_sub, Complex.sub_re, gain, gain]

theorem gain_le {E P : Mat d} (he : IsTest E) (hp : P.PosSemidef) :
    gain E P ≤ P.trace.re := by
  have h := gain_nonneg he.2 hp
  rw [gain_complement] at h
  exact sub_nonneg.mp h

theorem split_bound {E P N : Mat d} (he : IsTest E) (hp : P.PosSemidef)
    (hn : N.PosSemidef) : gain E (P - N) ≤ P.trace.re := by
  rw [gain_sub]
  exact (sub_le_self _ (gain_nonneg he.1 hn)).trans (gain_le he hp)

theorem variational {H : Mat d} (hH : H.IsHermitian) :
    (∀ E, IsTest E → gain E H ≤ (mass H + H.trace.re) / 2) ∧
    ∃ E, IsTest E ∧ E * E = E ∧ gain E H = (mass H + H.trace.re) / 2 := by
  obtain ⟨P, N, E, hp, hn, h, total, he, idem, hit, miss⟩ := jordan hH
  have opt : (mass H + H.trace.re) / 2 = P.trace.re := by
    rw [total, h, trace_sub, Complex.sub_re]
    ring
  rw [opt, h]
  refine ⟨fun _ ht => split_bound ht hp hn, E, he, idem, ?_⟩
  rw [gain, Matrix.mul_sub, hit, miss, sub_zero]

theorem gap_test {ρ σ : Mat d} (hρ : ρ.IsHermitian) (hσ : σ.IsHermitian)
    (t : ρ.trace = σ.trace) :
    (∀ E, IsTest E → gain E ρ - gain E σ ≤ gap ρ σ) ∧
    ∃ E, IsTest E ∧ E * E = E ∧ gain E ρ - gain E σ = gap ρ σ := by
  have h := variational (hρ.sub hσ)
  rw [trace_sub, t, sub_self, Complex.zero_re, add_zero] at h
  simpa only [gain_sub, gap] using h

end StateTesting
