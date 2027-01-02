import SwapExpectation

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

theorem werner_readout (hd : 1 < d) (t s : ℂ) :
    (werner d t s).trace = t ∧ (exchange d * werner d t s).trace = s := by
  obtain ⟨square, tr⟩ := exchange_laws d
  have pos : (d : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
  have diff : (d : ℂ) ^ 2 - 1 ≠ 0 := by
    apply sub_ne_zero.mpr
    exact_mod_cast (one_lt_pow₀ hd (by decide : (2 : ℕ) ≠ 0)).ne'
  simp only [werner, Matrix.mul_add, Matrix.mul_smul, Matrix.mul_one, square,
    trace_add, trace_smul, trace_one, Fintype.card_fin, Nat.cast_mul, tr, smul_eq_mul]
  constructor <;> field_simp <;> ring

private theorem signs (d : Nat) :
    (1 + exchange d).PosSemidef ∧ (1 - exchange d).PosSemidef := by
  have sq := (exchange_laws d).1
  have reduce (M : Mat (d * d)) (h : Mᴴ * M = M + M) : M.PosSemidef := by
    have p := (posSemidef_conjTranspose_mul_self M).smul
      (by norm_num : (0 : ℝ) ≤ (2 : ℝ)⁻¹)
    rwa [h, ← two_smul ℝ M, inv_smul_smul₀ (by norm_num : (2 : ℝ) ≠ 0)] at p
  constructor <;> apply reduce
  · rw [conjTranspose_add, conjTranspose_one, exchange_adjoint, Matrix.add_mul,
      Matrix.mul_add (exchange d), sq, Matrix.one_mul, Matrix.mul_one, add_comm (exchange d)]
  · rw [conjTranspose_sub, conjTranspose_one, exchange_adjoint, Matrix.sub_mul,
      Matrix.mul_sub (exchange d), sq, Matrix.one_mul, Matrix.mul_one, ← neg_sub 1 (exchange d),
      sub_neg_eq_add]

theorem werner_positive (hd : 1 < d) (s : ℂ) :
    (werner d 1 s).PosSemidef ↔
      ∃ r : ℝ, r ∈ Set.Icc (-1 : ℝ) 1 ∧ s = (r : ℂ) := by
  obtain ⟨tr, sw⟩ := werner_readout hd 1 s
  constructor
  · intro hp
    rw [← sw]
    exact swap_expectation hp tr
  · rintro ⟨r, ⟨lo, hi⟩, rfl⟩
    let a : ℝ := (1 + r) / (2 * d * (d + (1 : ℝ)))
    let b : ℝ := (1 - r) / (2 * d * (d - (1 : ℝ)))
    have dr : (1 : ℝ) < d := by exact_mod_cast hd
    have ha : 0 ≤ a := div_nonneg (by linarith) (by positivity)
    have hb : 0 ≤ b := div_nonneg (by linarith)
      (mul_nonneg (by positivity) (by linarith))
    have dc : (d : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
    have plus : (d : ℂ) + 1 ≠ 0 := by exact_mod_cast Nat.succ_ne_zero d
    have minus : (d : ℂ) - 1 ≠ 0 := sub_ne_zero.mpr (by exact_mod_cast hd.ne')
    have h := ((signs d).1.smul ha).add ((signs d).2.smul hb)
    convert h using 1
    have factor : (d : ℂ) ^ 2 - 1 = (d + (1 : ℂ)) * (d - (1 : ℂ)) := by ring
    have coefI : ((d : ℂ) * 1 - r) / (d * ((d : ℂ) ^ 2 - 1)) = a + (b : ℂ) := by
      rw [factor]
      unfold a b
      push_cast
      field_simp
      ring
    have coefF : ((d : ℂ) * r - 1) / (d * ((d : ℂ) ^ 2 - 1)) = (a : ℂ) - b := by
      rw [factor]
      unfold a b
      push_cast
      field_simp
      ring
    rw [werner, coefI, coefF, ← Complex.coe_smul a, ← Complex.coe_smul b,
      add_smul, sub_smul, smul_add, smul_sub]
    abel

end FiniteTwirl
