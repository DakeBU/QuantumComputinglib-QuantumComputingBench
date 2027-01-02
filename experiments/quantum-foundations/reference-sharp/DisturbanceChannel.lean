import DisturbanceLayout

namespace ChannelTesting
open Matrix FiniteChannel StateTesting QITMarginal QITInstrument
open scoped ComplexOrder

variable {d f r : Nat}

private theorem scale_normalizes (hd : 2 ≤ d) :
    scaleError d * star (scaleError d) * (3 * ((d : ℂ) - 1)) = 1 := by
  have h : (1 : ℝ) < d := by exact_mod_cast (show 1 < d from hd)
  have hp : 0 < 3 * ((d : ℝ) - 1) := mul_pos (by norm_num) (sub_pos.mpr h)
  rw [scaleError, Complex.star_def, Complex.conj_ofReal, ← Complex.ofReal_mul, ← sq,
    inv_pow, Real.sq_sqrt hp.le,
    show (3 : ℂ) * (d - 1) = ((3 * ((d : ℝ) - 1) : ℝ) : ℂ) by simp,
    ← Complex.ofReal_mul, inv_mul_cancel₀ hp.ne', Complex.ofReal_one]

theorem scale_nonzero (hd : 2 ≤ d) : scaleError d ≠ 0 := by
  intro h
  have hn := scale_normalizes hd
  simp [h] at hn

/-- The two terms for a distinct pair contribute one copy at i and two at j.
Subtracting the coincident case keeps the uniform indexing. -/
private theorem pair_effect (i j : Fin d) :
    (∑ b, (displacement i j b)ᴴ * displacement i j b) =
      Matrix.single i i 1 + Matrix.single j j 1 + Matrix.single j j 1 -
        (if i = j then Matrix.single i i 1 + Matrix.single i i 1 + Matrix.single i i 1
          else 0) := by
  rw [Fintype.sum_bool]
  by_cases h : i = j
  · subst j
    simp [displacement]
  · simp [displacement, h, Ne.symm h, Matrix.sub_mul, Matrix.mul_sub]

private theorem total_effect (d : Nat) :
    (∑ x : ErrorIndex d,
      (displacement x.1.1 x.1.2 x.2)ᴴ * displacement x.1.1 x.1.2 x.2) =
      (3 * ((d : ℂ) - 1)) • (1 : Mat d) := by
  simp only [Fintype.sum_prod_type, pair_effect, Finset.sum_sub_distrib,
    Finset.sum_add_distrib, Finset.sum_ite_eq, Finset.mem_univ, if_true,
    Finset.sum_const, Finset.card_univ, Fintype.card_fin, Finset.sum_nsmul,
    Matrix.sum_single_one]
  rw [← Nat.cast_smul_eq_nsmul ℂ,
    show 3 * ((d : ℂ) - 1) = d + d + d - (1 + 1 + 1) by ring]
  simp only [sub_smul, add_smul, one_smul]

theorem disturbance_channel (hd : 2 ≤ d) :
    CP (disturbance d) ∧ TP (disturbance d) := by
  have hk : Represents (disturbance d) (errors d) := fun _ => rfl
  refine ⟨represents_cp hk, (tp_effect hk).mpr ?_⟩
  simp only [effect, errors, conjTranspose_smul, Matrix.smul_mul, Matrix.mul_smul,
    smul_smul, ← Finset.smul_sum]
  rw [(Fintype.equivFin (ErrorIndex d)).symm.sum_comp
    (fun x => (displacement x.1.1 x.1.2 x.2)ᴴ * displacement x.1.1 x.1.2 x.2),
    total_effect, smul_smul, scale_normalizes hd, one_smul]

end ChannelTesting
