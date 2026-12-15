import Statement

set_option autoImplicit false
namespace QuantumBlockEncoding.OneBitSupplier

private theorem left (b r : ℕ) :
    window (b+1) (2*r) =
      (2 * (window b r).1, if r % 2 = 0 then (window b r).1 + (window b r).2
        else 2 * (window b r).2) := by
  simp [window]

private theorem right (b r : ℕ) :
    window (b+1) (2*r+1) =
      (if r % 2 = 0 then (window b r).1 + (window b r).2
        else 2 * (window b r).2, 2 * (window b r).2) := by
  simp [window, show (2*r+1)/2 = r by omega, show (2*r+1)%2 = 1 by omega]

theorem window_ok (g : ℕ) : ∀ r : ℕ, (window g r).1 ≤ (window g r).2 ∧
    (window g r).2 ≤ 2^g ∧ (window g r).2 = (window g (r+1)).1 := by
  induction g with
  | zero =>
    intro r
    cases r <;> simp [window]
  | succ g ih =>
    intro j
    let r := j / 2
    obtain ⟨hl,hu,hnext⟩ := ih r
    rw [pow_succ]
    rcases show j = 2*r ∨ j = 2*r+1 by dsimp [r]; omega with he|he
    · rw [he, left g r, right g r]
      refine ⟨?_, ?_, rfl⟩ <;> dsimp only <;> split <;> omega
    · rw [he, show 2*r+1+1 = 2*(r+1) by omega, right, left]
      simp only
      split <;> omega

private theorem endpoints (g : ℕ) :
    (window g 0).1 = 0 ∧ (window g (2^g)).1 = 2^g := by
  induction g with
  | zero => decide
  | succ g ih =>
    constructor
    · simpa only [Nat.mul_zero, ih.1] using congrArg Prod.fst (left g 0)
    · rw [pow_succ', left]
      exact congrArg (2 * ·) ih.2

theorem cdf_ok (g : ℕ) : Monotone (cdf g) ∧ cdf g 0 = 0 ∧ cdf g (2^g) = 1 := by
  refine ⟨monotone_nat_of_le_succ ?_, by simp [cdf, (endpoints g).1], ?_⟩
  · intro r
    apply div_le_div_of_nonneg_right _ (by positivity)
    exact_mod_cast ((window_ok g r).1.trans_eq (window_ok g r).2.2)
  · simp [cdf, (endpoints g).2]

/-- Normalized weights transform without dividing by the parent.
The zero-mass case therefore requires no positivity assumption. -/
theorem child_law (b r : ℕ) (s : Fin 2) :
    cdf (b+1) (2*r+s.val+1) - cdf (b+1) (2*r+s.val) =
      if r % 2 = 0 then (cdf b (r+1) - cdf b r) / 2
      else if s = 0 then cdf b (r+1) - cdf b r else 0 := by
  have weight (n j : ℕ) : cdf n (j+1) - cdf n j =
      ((window n j).2 : ℚ) / 2^n - (window n j).1 / 2^n := by
    simp only [cdf, (window_ok n j).2.2]
  rw [weight, weight]
  fin_cases s
  · simp only [Nat.add_zero, left]
    by_cases h : r % 2 = 0 <;> simp [h, pow_succ] <;> field_simp
    ring
  · simp only [right]
    by_cases h : r % 2 = 0 <;> simp [h, pow_succ]
    field_simp
    ring

open RealAmplitudePreparation

private theorem counts (g : ℕ) :
    (chronological g).ryCount = g + (g-1) ∧
    (chronological g).cxCount = 2 * (g-1) ∧
    (chronological g).length = g + 3 * (g-1) := by
  induction g with
  | zero => exact ⟨rfl, rfl, rfl⟩
  | succ b ih =>
    simp only [chronological, PrimitiveCircuit.ryCount_append, liftCircuit_ryCount,
      PrimitiveCircuit.cxCount_append, liftCircuit_cxCount, List.length_append,
      List.length_map, ih.1, ih.2.1, ih.2.2]
    cases b with
    | zero => exact ⟨rfl, rfl, rfl⟩
    | succ b =>
      have hr : (stage (b+1)).ryCount = 2 := rfl
      have hc : (stage (b+1)).cxCount = 2 := rfl
      have hl : (stage (b+1)).length = 4 := rfl
      rw [hr,hc,hl]
      omega

theorem resources (g : ℕ) : (circuit g).ryCount = g + (g-1) ∧
    (circuit g).cxCount = 2 * (g-1) ∧ (circuit g).gateCount = g + 3 * (g-1) ∧
    (circuit g).resource.depth ≤ g + 3 * (g-1) ∧ (circuit g).resource.oracleCalls = 0 := by
  obtain ⟨hr,hc,hl⟩ := counts g
  have h : (circuit g).gateCount = g + 3 * (g-1) :=
    (PrimitiveWireRename.gateCount ..).trans hl
  exact ⟨(PrimitiveWireRename.ryCount ..).trans hr, (PrimitiveWireRename.cxCount ..).trans hc,
    h, (PrimitiveCircuit.resource_depth_le_gateCount _).trans_eq h, rfl⟩

end QuantumBlockEncoding.OneBitSupplier
