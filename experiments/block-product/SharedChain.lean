import SharedError

/-! Iterating the coherent bound with no padding. Lists are in matrix product order. -/

namespace SignalProduct
open Matrix QITInstrument
open scoped Matrix.Norms.L2Operator

variable {s d : Nat}

/-- One target, its full encoding and a bound on the error at unit scale. -/
structure Factor (s d : Nat) where
  gate : Matrix (Fin (s*d)) (Fin (s*d)) ℂ
  target : Matrix (Fin d) (Fin d) ℂ
  error : ℝ

def Factor.Valid (a : Fin s) (x : Factor s d) : Prop :=
  x.gate ∈ Matrix.unitaryGroup _ ℂ ∧ x.target ∈ Matrix.unitaryGroup _ ℂ ∧
  ‖x.target - signalKraus x.gate a a‖ ≤ x.error

/-- Empty products are allowed. The last factor in the list acts first. -/
theorem shared_chain (a : Fin s) (xs : List (Factor s d))
    (ok : ∀ x ∈ xs, x.Valid a) :
    (xs.map Factor.gate).prod ∈ Matrix.unitaryGroup _ ℂ ∧
    (xs.map Factor.target).prod ∈ Matrix.unitaryGroup _ ℂ ∧
    ‖(xs.map Factor.target).prod - signalKraus (xs.map Factor.gate).prod a a‖ ≤
      ((xs.map fun x => Real.sqrt x.error).sum) ^ 2 := by
  induction xs with
  | nil =>
    simp only [List.map_nil, List.prod_nil, List.sum_nil, selected_one, sub_self, norm_zero]
    exact ⟨(Matrix.unitaryGroup _ ℂ).one_mem, (Matrix.unitaryGroup _ ℂ).one_mem, by norm_num⟩
  | cons x xs ih =>
    obtain ⟨hu, ha, hx⟩ := ok x List.mem_cons_self
    obtain ⟨hv, hb, hy⟩ := ih (fun y h => ok y (List.mem_cons_of_mem x h))
    simp only [List.map_cons, List.prod_cons, List.sum_cons]
    refine ⟨(Matrix.unitaryGroup _ ℂ).mul_mem hu hv,
      (Matrix.unitaryGroup _ ℂ).mul_mem ha hb, ?_⟩
    have hd := (norm_nonneg _).trans hx
    have hp : 0 ≤ (xs.map fun y => Real.sqrt y.error).sum := by
      refine List.sum_nonneg ?_
      intro v hv'
      obtain ⟨y, _, rfl⟩ := List.mem_map.mp hv'
      exact Real.sqrt_nonneg _
    apply (shared_error a _ _ _ _ hu hv ha hb _ _ hx hy).trans
    rw [Real.sqrt_mul hd, Real.sqrt_sq hp, add_sq, Real.sq_sqrt hd]
    exact le_of_eq (by ring)

/-- For K unitary targets at a common tolerance, the bound is K² times that tolerance. -/
theorem shared_uniform (a : Fin s) (xs : List (Factor s d)) (ε : ℝ) (he : 0 ≤ ε)
    (ok : ∀ x ∈ xs, x.Valid a ∧ x.error ≤ ε) :
    ‖(xs.map Factor.target).prod - signalKraus (xs.map Factor.gate).prod a a‖ ≤
      (xs.length : ℝ) ^ 2 * ε := by
  have b : (xs.map fun x => Real.sqrt x.error).sum ≤ (xs.length : ℝ) * Real.sqrt ε := by
    induction xs with
    | nil => simp
    | cons x xs ih =>
      simp only [List.map_cons, List.sum_cons, List.length_cons, Nat.cast_add, Nat.cast_one,
        add_mul, one_mul]
      rw [add_comm ((xs.length : ℝ) * _)]
      exact add_le_add (Real.sqrt_le_sqrt (ok x List.mem_cons_self).2)
        (ih (fun y h => ok y (List.mem_cons_of_mem x h)))
  have hp : 0 ≤ (xs.map fun x => Real.sqrt x.error).sum := by
    refine List.sum_nonneg ?_
    intro v hv
    obtain ⟨x, _, rfl⟩ := List.mem_map.mp hv
    exact Real.sqrt_nonneg _
  apply (shared_chain a xs fun x h => (ok x h).1).2.2.trans
  simpa only [mul_pow, Real.sq_sqrt he] using pow_le_pow_left₀ hp b 2

end SignalProduct
