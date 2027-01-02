import DisturbanceLayout

namespace ChannelTesting
open Matrix FiniteChannel StateTesting QITMarginal QITInstrument
open scoped ComplexOrder

variable {d f r : Nat}

private theorem unscaled (h : scaleError d ≠ 0) (ρ : Mat d) :
    Vanishes (fun _ : Fin 1 => (1 : Mat d)) (errors d) ρ ↔
      ∀ i j : Fin d, ∀ b, (ρ * displacement i j b).trace = 0 := by
  let e := Fintype.equivFin (ErrorIndex d)
  have at_pair (x : ErrorIndex d) :
      (ρ * ((1 : Mat d)ᴴ * errors d (e x))).trace = 0 ↔
      (ρ * displacement x.1.1 x.1.2 x.2).trace = 0 := by
    have ee : errors d (e x) = scaleError d • displacement x.1.1 x.1.2 x.2 := by
      simp only [errors, e, Equiv.symm_apply_apply]
    rw [conjTranspose_one, one_mul, ee, Matrix.mul_smul, trace_smul, smul_eq_mul,
      mul_eq_zero, or_iff_right h]
  constructor
  · intro hv i j b
    exact (at_pair ((i,j),b)).mp (hv 0 _)
  · intro hv _ a
    obtain ⟨x, rfl⟩ := e.surjective a
    exact (at_pair x).mpr (hv _ _ _)

theorem error_kernel (hd : 0 < d) (h : scaleError d ≠ 0) (ρ : Mat d) :
    ρ.trace = 1 ∧ Vanishes (fun _ : Fin 1 => (1 : Mat d)) (errors d) ρ ↔
      ρ = (d : ℂ)⁻¹ • (1 : Mat d) := by
  have nz : (d : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr hd.ne'
  rw [unscaled h ρ]
  constructor
  · rintro ⟨t, v⟩
    have diag (i j : Fin d) : ρ i i = ρ j j := by
      have eq := v i j true
      simpa [displacement, Matrix.mul_sub, trace_sub, trace_mul_single, sub_eq_zero] using eq
    ext i j
    by_cases e : i = j
    · subst j
      have tr : (d : ℂ) * ρ i i = 1 := by
        calc
          _ = ∑ _j : Fin d, ρ i i := by simp
          _ = ρ.trace := Finset.sum_congr rfl fun j _ => diag i j
          _ = 1 := t
      rw [Matrix.smul_apply, one_apply_eq, smul_eq_mul, mul_one]
      apply mul_left_cancel₀ nz
      rw [tr, mul_inv_cancel₀ nz]
    · have eq := v j i false
      rw [Matrix.smul_apply, one_apply_ne e, smul_zero]
      simpa [displacement, Ne.symm e, trace_mul_single] using eq
  · rintro rfl
    constructor
    · simp [trace_smul, trace_one, nz]
    intro i j b
    rw [Matrix.smul_mul, Matrix.one_mul, trace_smul]
    suffices (displacement i j b).trace = 0 by rw [this, smul_zero]
    cases b
    · by_cases e : i = j
      · simp [displacement, e]
      · simp [displacement, e]
    · simp [displacement, trace_sub]

end ChannelTesting
