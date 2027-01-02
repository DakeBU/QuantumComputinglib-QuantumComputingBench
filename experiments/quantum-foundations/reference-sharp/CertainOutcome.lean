import DisturbanceLayout

namespace ChannelTesting
open Matrix FiniteChannel StateTesting QITMarginal QITInstrument
open scoped ComplexOrder

variable {d f r : Nat}

theorem score_le_one {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) :
    (1 : ℝ) ∈ upperBounds (outcomes Φ Ψ p r) := by
  rintro _ ⟨X, E, hx, tx, he, rfl⟩
  obtain ⟨a, ta⟩ := output_state hc ht hx tx
  obtain ⟨b, tb⟩ := output_state hk hu hx tx
  have ha := gain_le he a
  have hb := gain_nonneg he.1 b
  rw [ta, Complex.one_re] at ha
  rw [success, gain_complement, tb, Complex.one_re]
  linarith only [mul_le_mul_of_nonneg_left ha hp, mul_nonneg (sub_nonneg.mpr hq) hb]

private theorem certainty {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1)
    {X : Joint d r} (hx : X.PosSemidef) (tx : X.trace = 1) :
    (∃ E, IsTest E ∧ success p (readout Φ X) (readout Ψ X) E = 1) ↔
      p = 0 ∨ p = 1 ∨ Perfect Φ Ψ X := by
  obtain ⟨a, ta⟩ := output_state hc ht hx tx
  obtain ⟨b, tb⟩ := output_state hk hu hx tx
  rw [perfect_iff a b ta tb hp hq, Perfect, perfect_iff a b ta tb (by norm_num) (by norm_num)]
  norm_num

theorem perfect_value {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) (hd : 0 < d) (hr : 0 < r) :
    IsGreatest (outcomes Φ Ψ p r) 1 ↔ p = 0 ∨ p = 1 ∨ Feasible Φ Ψ r := by
  constructor
  · intro h
    obtain ⟨X, E, hx, tx, he, hit⟩ := h.1
    exact ((certainty hc ht hk hu hp hq hx tx).mp ⟨E, he, hit⟩).imp_right
      (fun h' => h'.imp_right fun h'' => ⟨X, hx, tx, h''⟩)
  · intro h
    refine ⟨?_, score_le_one hc ht hk hu hp hq⟩
    have use (X : Joint d r) (hx : X.PosSemidef) (tx : X.trace = 1)
        (hit : p = 0 ∨ p = 1 ∨ Perfect Φ Ψ X) :
        (1 : ℝ) ∈ outcomes Φ Ψ p r := by
      obtain ⟨E, he, eq⟩ := (certainty hc ht hk hu hp hq hx tx).mpr hit
      exact ⟨X, E, hx, tx, he, eq⟩
    by_cases edge : p = 0 ∨ p = 1
    · obtain ⟨v, _, hv, _⟩ := one_use_optimum hc ht hk hu hp hq hd hr
      exact use _ (posSemidef_vecMulVec_self_star v)
        (by rw [trace_vecMulVec, dotProduct_comm, hv]) (edge.elim Or.inl (Or.inr ∘ Or.inl))
    · obtain ⟨X, hx, tx, perfect⟩ := h.resolve_left (fun e => edge (.inl e))
        |>.resolve_left (fun e => edge (.inr e))
      exact use X hx tx (.inr (.inr perfect))

end ChannelTesting
