import OneUseLayout

/-! Compactness gives a maximizing pure input even for arbitrary linear maps. -/

namespace ChannelTesting
open Matrix FiniteChannel StateTesting QITMarginal
open scoped ComplexOrder MatrixOrder Matrix.Norms.L2Operator

variable {d f r : Nat}

private theorem continuous_readout (Φ : Process d f) :
    Continuous (readout Φ : Joint d r → Mat (f * r)) := by
  have h : Continuous (amplify Φ : Joint d r → Joint f r) := by
    refine continuous_matrix fun a b => ?_
    have hs : Continuous (fun X : Joint d r =>
        Matrix.of fun i j => X (i, a.2) (j, b.2)) :=
      continuous_matrix fun i j => continuous_id.matrix_elem (i, a.2) (j, b.2)
    exact (Φ.continuous_of_finiteDimensional.comp hs).matrix_elem a.1 b.1
  exact h.matrix_submatrix finProdFinEquiv.symm finProdFinEquiv.symm

private theorem continuous_pureScore (Φ Ψ : Process d f) (p : ℝ) :
    Continuous (pureScore Φ Ψ p : (Fin d × Fin r → ℂ) → ℝ) := by
  have hP : Continuous (fun v : Fin d × Fin r → ℂ => vecMulVec v (star v)) :=
    continuous_id.matrix_vecMulVec continuous_id.star
  have h := (((continuous_readout Φ).comp hP).const_smul p).sub
    (((continuous_readout Ψ).comp hP).const_smul (1 - p))
  have hm := Complex.continuous_re.comp (CFC.continuous_abs.comp h).matrix_trace
  exact (continuous_const.add hm).div_const 2

theorem pure_maximum (Φ Ψ : Process d f) (p : ℝ) (hd : 0 < d) (hr : 0 < r) :
    ∃ v : Fin d × Fin r → ℂ, star v ⬝ᵥ v = 1 ∧
      ∀ w : Fin d × Fin r → ℂ, star w ⬝ᵥ w = 1 → pureScore Φ Ψ p w ≤ pureScore Φ Ψ p v := by
  have := NeZero.of_pos hd
  have := NeZero.of_pos hr
  let V := EuclideanSpace ℂ (Fin d × Fin r)
  have unit (v : V) : v ∈ Metric.sphere (0 : V) 1 ↔ star v.ofLp ⬝ᵥ v.ofLp = 1 := by
    rw [Metric.mem_sphere, dist_zero_right, dotProduct_comm,
      ← EuclideanSpace.inner_eq_star_dotProduct]
    refine ⟨inner_self_eq_one_of_norm_eq_one, fun hv => ?_⟩
    rw [norm_eq_sqrt_re_inner (𝕜 := ℂ), hv, RCLike.one_re, Real.sqrt_one]
  have h : Continuous (fun v : V => pureScore Φ Ψ p v.ofLp) :=
    (continuous_pureScore Φ Ψ p).comp (PiLp.continuous_ofLp 2 _)
  obtain ⟨v, hv, hmax⟩ := (isCompact_sphere (0 : V) 1).exists_isMaxOn
    (NormedSpace.sphere_nonempty.mpr zero_le_one) h.continuousOn
  exact ⟨v.ofLp, (unit v).mp hv, fun w hw => hmax ((unit (WithLp.toLp 2 w)).mpr hw)⟩

end ChannelTesting
