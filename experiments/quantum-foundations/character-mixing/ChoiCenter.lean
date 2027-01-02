import CharacterLayout

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {d : Nat}

private theorem trace_choi {Φ : Process d d} (ht : TP Φ) :
    (choi Φ).trace = (d : ℂ) := by
  rw [Matrix.trace, Fintype.sum_prod_type, Finset.sum_comm]
  change ∑ i, (Φ (Matrix.single i i 1)).trace = (d : ℂ)
  unfold TP at ht
  simp [ht, trace_single_eq_same]

theorem centered_trace (hd : 0 < d) {Φ : Process d d} (ht : TP Φ) :
    ((residual Φ)ᴴ * residual Φ).trace = ((choi Φ)ᴴ * choi Φ).trace - 1 := by
  have nz : (d : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr hd.ne'
  simp only [residual, conjTranspose_sub, conjTranspose_smul, star_inv₀, star_natCast,
    conjTranspose_one, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_smul, Matrix.smul_mul,
    Matrix.one_mul, Matrix.mul_one, trace_sub, trace_smul, trace_conjTranspose, trace_choi ht,
    trace_one, smul_eq_mul, Fintype.card_prod, Fintype.card_fin, Nat.cast_mul]
  simp [nz]

private theorem unit_formula (Φ : Process d d) :
    residual Φ = 0 ↔ ∀ i j : Fin d,
      Φ (Matrix.single i j 1) = ((Matrix.single i j (1 : ℂ)).trace / (d : ℂ)) • (1 : Mat d) := by
  rw [residual, sub_eq_zero, ← Matrix.ext_iff]
  simp only [Prod.forall, choi, of_apply, ← Matrix.ext_iff, Matrix.smul_apply, smul_eq_mul,
    one_apply, Prod.mk.injEq]
  conv_lhs => rw [forall_comm]
  refine forall_congr' fun i => ?_
  conv_lhs => rw [forall_congr' fun _ => forall_comm, forall_comm]
  refine forall_congr' fun j => forall_congr' fun a => forall_congr' fun b => ?_
  by_cases h : i = j
  · subst j
    simp [trace_single_eq_same]
  · simp [h, trace_single_eq_of_ne i j _ h]

theorem zero_residual (Φ : Process d d) :
    residual Φ = 0 ↔ uniform Φ := by
  rw [unit_formula]
  constructor
  · intro h X
    rw [units X]
    simp only [map_sum, map_smul, h, trace_sum, trace_smul, smul_eq_mul, Finset.sum_div,
      Finset.sum_smul, smul_smul, mul_div_assoc]
  · exact fun h i j => h (Matrix.single i j 1)

end FiniteTwirl
