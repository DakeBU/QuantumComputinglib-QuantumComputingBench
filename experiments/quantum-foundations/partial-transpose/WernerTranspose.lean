import PptWitness
import TwinGram

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {d : Nat}

private theorem right_combination (a b : ℂ) (X Y : Mat (d * d)) :
    rightTranspose d (a • X + b • Y) =
      a • rightTranspose d X + b • rightTranspose d Y := by
  ext i j
  rfl

theorem werner_ppt_iff (hd : 1 < d) {s : ℝ} (hs : s ∈ Set.Icc (-1 : ℝ) 1) :
    (rightTranspose d (werner d 1 (s : ℂ))).PosSemidef ↔ 0 ≤ s := by
  constructor
  · intro hp
    have h := ppt_swap_nonneg hp
    rwa [(werner_readout hd 1 (s : ℂ)).2, Complex.ofReal_re] at h
  · intro hs0
    let a : ℝ := ((d : ℝ) - s) / ((d : ℝ) ^ 2 * ((d : ℝ) ^ 2 - 1))
    let b : ℝ := s / (d : ℝ) ^ 2
    have dr : (1 : ℝ) < d := by exact_mod_cast hd
    have ha : 0 ≤ a := div_nonneg (sub_nonneg.mpr (hs.2.trans dr.le))
      (mul_nonneg (sq_nonneg _) (sub_nonneg.mpr (one_lt_pow₀ dr (by decide : (2 : ℕ) ≠ 0)).le))
    have hb : 0 ≤ b := div_nonneg hs0 (sq_nonneg _)
    have dc : (d : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
    have diff : (d : ℂ) ^ 2 - 1 ≠ 0 := by
      apply sub_ne_zero.mpr
      exact_mod_cast (one_lt_pow₀ hd (by decide : (2 : ℕ) ≠ 0)).ne'
    have ht : (twinMatrix d).PosSemidef := posSemidef_vecMulVec_self_star _
    have h := ((twin_complement hd).smul ha).add (ht.smul hb)
    convert h using 1
    have coefI : ((d : ℂ) * 1 - s) / (d * ((d : ℂ) ^ 2 - 1)) = (a : ℂ) * d := by
      unfold a
      push_cast
      field_simp
    have coefF : ((d : ℂ) * s - 1) / (d * ((d : ℂ) ^ 2 - 1)) = (b : ℂ) - a := by
      unfold a b
      push_cast
      field_simp
      ring
    rw [werner, right_combination, right_one, transpose_exchange, coefI, coefF,
      ← Complex.coe_smul a, ← Complex.coe_smul b, smul_sub, sub_smul, mul_smul]
    abel

end FiniteTwirl
