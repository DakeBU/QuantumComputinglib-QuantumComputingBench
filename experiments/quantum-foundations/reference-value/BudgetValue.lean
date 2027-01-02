import ScoreTransport

namespace ChannelTesting
open Matrix FiniteChannel StateTesting QITMarginal
open scoped ComplexOrder

variable {d f r s : Nat}

private theorem change_reference (v : Fin d × Fin r → ℂ) (hv : star v ⬝ᵥ v = 1) :
    (∃ w : Fin d × Fin s → ℂ, star w ⬝ᵥ w = 1 ∧
      traceRight (vecMulVec w (star w)) = traceRight (vecMulVec v (star v))) ↔
      (traceRight (vecMulVec v (star v))).rank ≤ s := by
  exact purification_iff _ (positive_traceRight _ (posSemidef_vecMulVec_self_star v))
    (by rw [trace_traceRight, trace_vecMulVec, dotProduct_comm, hv])

private theorem marginal_rank (v : Fin d × Fin r → ℂ) (hv : star v ⬝ᵥ v = 1) :
    (traceRight (vecMulVec v (star v))).rank ≤ r :=
  (change_reference v hv).mp ⟨v, hv, rfl⟩

theorem rank_ceiling {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) (b : ℝ) :
    b ∈ upperBounds (outcomes Φ Ψ p r) ↔
      ∀ v : Fin d × Fin d → ℂ, star v ⬝ᵥ v = 1 →
        (traceRight (vecMulVec v (star v))).rank ≤ r → pureScore Φ Ψ p v ≤ b := by
  rw [pure_ceiling hc ht hk hu hp hq]
  constructor
  · intro all v hv rank
    obtain ⟨w, hw, he⟩ := (change_reference v hv).mpr rank
    rw [← same_value hc ht hk hu hp hq w v he]
    exact all w hw
  · intro all v hv
    obtain ⟨w, hw, he⟩ := (change_reference (s := d) v hv).mpr (rank_le_width _)
    rw [← same_value hc ht hk hu hp hq w v he]
    exact all w hw (by rw [he]; exact marginal_rank v hv)

theorem budget_values {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) (hd : 0 < d) (hr : 0 < r) (hrs : r ≤ s) :
    ∃ a b : ℝ, IsGreatest (outcomes Φ Ψ p r) a ∧ IsGreatest (outcomes Φ Ψ p s) b ∧
      a ≤ b ∧ (d ≤ r → a = b) := by
  obtain ⟨v, _, _, _, _, _, a⟩ := one_use_optimum hc ht hk hu hp hq hd hr
  obtain ⟨w, _, _, _, _, _, b⟩ := one_use_optimum hc ht hk hu hp hq hd (hr.trans_le hrs)
  have up := (rank_ceiling hc ht hk hu hp hq _).mp b.2
  have le := ((rank_ceiling (r := r) hc ht hk hu hp hq _).mpr
    (fun x hx rank => up x hx (rank.trans hrs))) a.1
  refine ⟨_, _, a, b, le, fun hdr => le_antisymm le ?_⟩
  have bound := (rank_ceiling hc ht hk hu hp hq _).mp a.2
  exact ((rank_ceiling (r := s) hc ht hk hu hp hq _).mpr
    (fun x hx _ => bound x hx ((rank_le_width _).trans hdr))) b.1

theorem saturation_witness {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) (hd : 0 < d) (hr : 0 < r)
    {b : ℝ} (hb : IsGreatest (outcomes Φ Ψ p d) b) :
    IsGreatest (outcomes Φ Ψ p r) b ↔
      ∃ v : Fin d × Fin d → ℂ, star v ⬝ᵥ v = 1 ∧
        (traceRight (vecMulVec v (star v))).rank ≤ r ∧ pureScore Φ Ψ p v = b := by
  constructor
  · intro h
    obtain ⟨v, _, hv, _, _, _, a⟩ := one_use_optimum hc ht hk hu hp hq hd hr
    obtain ⟨w, hw, he⟩ := (change_reference (s := d) v hv).mpr (rank_le_width _)
    exact ⟨w, hw, by rw [he]; exact marginal_rank v hv,
      (same_value hc ht hk hu hp hq w v he).trans (a.unique h)⟩
  · rintro ⟨v, hv, rank, hit⟩
    obtain ⟨w, hw, he⟩ := (change_reference v hv).mpr rank
    obtain ⟨E, he', _, eq⟩ := (pure_test hc ht hk hu hp hq hw).2
    refine ⟨⟨_, E, posSemidef_vecMulVec_self_star w,
      by rw [trace_vecMulVec, dotProduct_comm, hw], he',
      eq.trans ((same_value hc ht hk hu hp hq w v he).trans hit)⟩, ?_⟩
    exact (rank_ceiling hc ht hk hu hp hq _).mpr
      (fun x hx _ => (pure_ceiling hc ht hk hu hp hq _).mp hb.2 x hx)

end ChannelTesting
