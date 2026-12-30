import TestBounds

/-! The images of two orthogonal positive parts need not stay orthogonal. -/

namespace StateTesting
open Matrix FiniteChannel
open scoped ComplexOrder

variable {d f : Nat}

open QITInstrument

theorem difference_le {P N : Mat d} (hp : P.PosSemidef) (hn : N.PosSemidef) :
    mass (P - N) ≤ P.trace.re + N.trace.re := by
  obtain ⟨E, he, _, opt⟩ := (variational (hp.isHermitian.sub hn.isHermitian)).2
  rw [trace_sub, Complex.sub_re] at opt
  linarith only [opt, split_bound he hp hn]

theorem positive_contraction {Φ : Process d f}
    (hp : ∀ X, X.PosSemidef → (Φ X).PosSemidef) (ht : TP Φ)
    {H : Mat d} (hH : H.IsHermitian) : mass (Φ H) ≤ mass H := by
  obtain ⟨P, N, _, hP, hN, h, total, _⟩ := jordan hH
  rw [total, h, map_sub]
  simpa only [ht P, ht N] using difference_le (hp P hP) (hp N hN)

theorem channel_positive {Φ : Process d f} (hc : CP Φ) (ht : TP Φ) :
    ∀ X, X.PosSemidef → (Φ X).PosSemidef := by
  obtain ⟨K, _, rep⟩ := (normalized_kraus_iff Φ (choi Φ).rank).mpr ⟨hc, ht, le_rfl⟩
  intro X hx
  rw [rep X]
  exact branch_positive _ _ hx _

theorem channel_contraction {Φ : Process d f} (hc : CP Φ) (ht : TP Φ)
    {ρ σ : Mat d} (hρ : ρ.IsHermitian) (hσ : σ.IsHermitian) :
    gap (Φ ρ) (Φ σ) ≤ gap ρ σ := by
  rw [gap, gap, ← map_sub]
  exact div_le_div_of_nonneg_right
    (positive_contraction (channel_positive hc ht) ht (hρ.sub hσ)) (by norm_num)

end StateTesting
