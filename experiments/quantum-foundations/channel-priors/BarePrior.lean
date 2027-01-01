import QubitResidual

namespace ChannelTesting
open Matrix FiniteChannel StateTesting
open scoped ComplexOrder

private noncomputable def residual (ρ E : Mat 2) : ℝ :=
  16/25 * gain E (1 - ρ) + 1/25 * gain E (signZ * ρ * signZᴴ)

private theorem residual_test {ρ E : Mat 2} (hρ : ρ.PosSemidef) (tρ : ρ.trace = 1)
    (he : IsTest E) :
    0 ≤ residual ρ E ∧
    (residual ρ E = 0 ↔ E * (1 - ρ) = 0 ∧ E * (signZ * ρ * signZᴴ) = 0) := by
  have hc := complement_positive hρ tρ
  have hz := hρ.mul_mul_conjTranspose_same signZ
  have a := gain_nonneg he.1 hc
  have b := gain_nonneg he.1 hz
  rw [residual, ← gain_zero_iff he.1 hc, ← gain_zero_iff he.1 hz]
  refine ⟨by linarith, ?_⟩
  constructor
  · intro h
    constructor <;> linarith
  · rintro ⟨ha, hb⟩
    rw [ha, hb]
    ring

private theorem score_formula {ρ : Mat 2} (tρ : ρ.trace = 1) (E : Mat 2) (p : ℝ) :
    success p ρ (qubitNoise ρ) E =
      1 - p + (p - (1 - p) * (8/25)) * gain E ρ - (1 - p) * residual ρ E := by
  have add (A B : Mat 2) : gain E (A + B) = gain E A + gain E B := by
    rw [gain, Matrix.mul_add, trace_add, Complex.add_re, gain, gain]
  rw [success, gain_complement, qubit_threshold.2.2.2.1 ρ, tρ, Complex.one_re,
    qubit_split tρ, add, add, gain_smul, gain_smul, gain_smul, residual]
  ring

private theorem gain_one {ρ E : Mat 2} (hρ : ρ.PosSemidef) (tρ : ρ.trace = 1)
    (he : IsTest E) : gain E ρ = 1 ↔ E * ρ = ρ := by
  have h := gain_zero_iff he.2 hρ
  rw [gain_complement, tρ, Complex.one_re, sub_eq_zero, Matrix.sub_mul, one_mul,
    sub_eq_zero] at h
  exact eq_comm.trans (h.trans eq_comm)

theorem bare_bound {ρ E : Mat 2} (hρ : ρ.PosSemidef) (tρ : ρ.trace = 1)
    (he : IsTest E) {p : ℝ} (hq : p ≤ 1) :
    success p ρ (qubitNoise ρ) E ≤ bareValue p := by
  have cost := mul_nonneg (sub_nonneg.mpr hq) (residual_test hρ tρ he).1
  rw [bareValue, score_formula tρ]
  rcases le_total p (8/33) with lo | hi
  · have slope : p - (1 - p) * (8/25) ≤ 0 := by linarith
    apply le_max_of_le_left
    linarith only [cost, mul_nonpos_of_nonpos_of_nonneg slope (gain_nonneg he.1 hρ)]
  · have slope : 0 ≤ p - (1 - p) * (8/25) := by linarith
    have a := gain_le he hρ
    rw [tρ, Complex.one_re] at a
    apply le_max_of_le_right
    linarith only [cost, mul_le_mul_of_nonneg_left a slope]

theorem bare_equality {ρ E : Mat 2} (hρ : ρ.PosSemidef) (tρ : ρ.trace = 1)
    (he : IsTest E) {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1) :
    success p ρ (qubitNoise ρ) E = bareValue p ↔
      if p < 8/33 then E = 0
      else if p = 8/33 then E * (1 - ρ) = 0 ∧ E * (signZ * ρ * signZᴴ) = 0
      else if p < 1 then E = ρ ∧ ρ * ρ = ρ ∧ ρ * (signZ * ρ * signZᴴ) = 0
      else E * ρ = ρ := by
  have hz := gain_zero_iff he.1 hρ
  have ho := gain_one hρ tρ he
  obtain ⟨hr, hr0⟩ := residual_test hρ tρ he
  have cost := mul_nonneg (sub_nonneg.mpr hq) hr
  have drop (lt : p < 1) (h : (1-p) * residual ρ E = 0) :=
    hr0.mp ((mul_eq_zero.mp h).resolve_left (sub_pos.mpr lt).ne')
  rw [score_formula tρ, bareValue]
  split
  · next lo =>
    rw [max_eq_left (by linarith)]
    constructor
    · intro hit
      have slope : 0 < (1 - p) * (8/25) - p := by linarith
      have a := mul_nonneg slope.le (gain_nonneg he.1 hρ)
      have z : ((1 - p) * (8/25) - p) * gain E ρ = 0 := by linarith only [cost, hit, a]
      have miss := hz.mp ((mul_eq_zero.mp z).resolve_left slope.ne')
      have c := (drop (by linarith) (by linarith only [a, hit, cost])).1
      rwa [Matrix.mul_sub, mul_one, miss, sub_zero] at c
    · intro h
      simp [h, residual, gain]
  · next ge =>
    split
    · next tie =>
      subst p
      norm_num
      rw [← hr0]
    · next ne =>
      have gt := (not_lt.mp ge).lt_of_ne (Ne.symm ne)
      have slope : 0 < p - (1 - p) * (8/25) := by linarith
      rw [max_eq_right (by linarith)]
      split
      · next lt =>
        constructor
        · intro hit
          have a := gain_le he hρ
          rw [tρ, Complex.one_re] at a
          have b := mul_nonneg slope.le (sub_nonneg.mpr a)
          have z : (p - (1 - p) * (8/25)) * (1 - gain E ρ) = 0 := by
            linarith only [cost, b, hit]
          have fix := ho.mp (sub_eq_zero.mp ((mul_eq_zero.mp z).resolve_left slope.ne')).symm
          obtain ⟨c, d⟩ := drop lt (by linarith only [b, cost, hit])
          rw [Matrix.mul_sub, mul_one, fix, sub_eq_zero] at c
          exact ⟨c, c ▸ fix, c ▸ d⟩
        · rintro ⟨rfl, sq, z⟩
          rw [ho.mpr sq, hr0.mpr ⟨by rw [Matrix.mul_sub, mul_one, sq, sub_self], z⟩]
          ring
      · next last =>
        have last' : p = 1 := by linarith
        rw [last', ← ho]
        ring_nf

end ChannelTesting
