import EstimatorLayout

namespace AmplifiedOutput
open FiniteChannel StateTesting SignalWindow
open QuantumBlockEncoding ConcreteSemantics BlockEncodingClassics QASCChapter9
open scoped BigOperators Matrix.Norms.L2Operator ComplexOrder

variable {d f s : Nat}

theorem first_report {M : ℕ} (hm : 0 < M) (hit outcome : ℕ → ℝ) (q : ℝ)
    (same : ∀ k, hit k * outcome k = hit k * q) (N : ℕ) :
    reported M hit outcome N = (1 - (1 - mean M hit) ^ N) * q := by
  have nz : (M : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hm.ne'
  induction N with
  | zero => simp [reported]
  | succ n ih =>
    rw [reported, ih, pow_succ]
    simp only [same, mean, Finset.sum_add_distrib, ← Finset.sum_mul,
      Finset.sum_sub_distrib, Finset.sum_const, Finset.card_range, nsmul_eq_mul, mul_one]
    field_simp
    ring

private theorem rescale {x : EuclideanSpace ℂ (Fin d)} (hx : x ≠ 0)
    (c : ℂ) (hc : c ≠ 0) : rayDensity (c • x) = rayDensity x := by
  have hy := smul_ne_zero hc hx
  symm
  apply (gap_zero_iff (ray_state hx).1.isHermitian (ray_state hy).1.isHermitian).mp
  rw [← sq_eq_zero_iff, pure_gap hx hy, fidelity,
    inner_smul_right, inner_self_eq_norm_sq_to_K, norm_mul, norm_pow,
    RCLike.norm_ofReal, abs_norm, norm_smul]
  have xn := norm_ne_zero_iff.mpr hx
  have cn := norm_ne_zero_iff.mpr hc
  field_simp
  ring

theorem ray_outcome (U : FiniteMatrix (s * d) (s * d) ℂ) (a : Fin s)
    (b : StateVector d ℂ) (hu : U ∈ _root_.Matrix.unitaryGroup (Fin (s * d)) ℂ)
    (hb : (∑ i, Complex.normSq (b i)) = 1) (Φ : Process d f) (E : Mat f) (k : ℕ) :
    let hit := ∑ i, Complex.normSq (branch U a b k i)
    let z := WithLp.toLp 2 (branch U a b k)
    let y := WithLp.toLp 2 (cleanOutput U a b)
    hit * gain E (Φ (rayDensity z)) = hit * gain E (Φ (rayDensity y)) := by
  intro hit z y
  by_cases hk : branch U a b k = 0
  · have vanish : hit = 0 := by simp [hit, hk]
    rw [vanish, zero_mul, zero_mul]
  obtain ⟨c, hc, eq⟩ := success_ray U a b hu hb k hk
  have scalar : z = (c : ℂ) • y := by
    dsimp [y, z]
    rw [eq]
    rfl
  have hy : y ≠ 0 := by
    intro h
    rw [h, smul_zero] at scalar
    exact hk (congrArg WithLp.ofLp scalar)
  rw [scalar, rescale hy _ (Complex.ofReal_ne_zero.mpr hc)]

end AmplifiedOutput
