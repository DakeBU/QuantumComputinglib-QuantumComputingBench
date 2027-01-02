import OneUseLayout

namespace ChannelTesting
open Matrix FiniteChannel StateTesting QITMarginal
open scoped ComplexOrder

variable {d f r s : Nat}

/-- The weights and columns are produced by the input itself. -/
theorem probe_ensemble {X : Joint d r} (hx : X.PosSemidef) (tx : X.trace = 1) :
    ∃ (w : Fin d × Fin r → ℝ) (v : Fin d × Fin r → Fin d × Fin r → ℂ),
      (∀ i, 0 ≤ w i) ∧ (∑ i, w i) = 1 ∧ (∀ i, star (v i) ⬝ᵥ v i = 1) ∧
      X = ∑ i, w i • vecMulVec (v i) (star (v i)) := by
  let H := hx.isHermitian
  let U : Joint d r := H.eigenvectorUnitary
  refine ⟨H.eigenvalues, U.col, hx.eigenvalues_nonneg, ?_, ?_, ?_⟩
  · apply Complex.ofReal_injective
    rw [Complex.ofReal_sum, Complex.ofReal_one, ← tx]
    exact H.trace_eq_sum_eigenvalues.symm
  · intro i
    have h : Uᴴ * U = 1 := Unitary.coe_star_mul_self H.eigenvectorUnitary
    simpa [Matrix.mul_apply, dotProduct, Matrix.col] using
      congrArg (fun M : Joint d r => M i i) h
  · conv_lhs => rw [H.spectral_theorem, Unitary.conjStarAlgAut_apply]
    ext a b
    rw [Matrix.sum_apply, Matrix.mul_apply]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Matrix.mul_diagonal, Matrix.star_eq_conjTranspose, Matrix.conjTranspose_apply,
      Matrix.smul_apply, Complex.real_smul, Matrix.vecMulVec_apply, Pi.star_apply]
    change U a i * (H.eigenvalues i : ℂ) * star (U b i) =
      (H.eigenvalues i : ℂ) * (U a i * star (U b i))
    rw [mul_comm (U a i), mul_assoc]

variable {ι : Type} [Fintype ι]

private theorem gain_ensemble (Φ : Process d f) (E : Mat (f * r))
    (w : ι → ℝ) (P : ι → Joint d r) :
    gain E (readout Φ (∑ i, w i • P i)) =
      ∑ i, w i * gain E (readout Φ (P i)) := by
  have h (a b : Fin r) :
      Matrix.of (fun j k => (∑ i, w i • P i) (j, a) (k, b)) =
        ∑ i, (w i : ℂ) • Matrix.of (fun j k => P i (j, a) (k, b)) := by
    ext j k
    simp only [of_apply, Matrix.sum_apply, Matrix.smul_apply, Complex.real_smul, smul_eq_mul]
  have out : readout Φ (∑ i, w i • P i) = ∑ i, w i • readout Φ (P i) := by
    ext a b
    simp only [readout, submatrix_apply, amplify, of_apply, h, map_sum, map_smul]
    simp only [Matrix.sum_apply, Matrix.smul_apply, Complex.real_smul, smul_eq_mul,
      submatrix_apply, of_apply]
  rw [out, gain, Matrix.mul_sum, trace_sum, Complex.re_sum]
  exact Finset.sum_congr rfl fun i _ => gain_smul E _ _

theorem score_ensemble (Φ Ψ : Process d f) (p : ℝ) (E : Mat (f * r))
    (w : ι → ℝ) (P : ι → Joint d r) :
    success p (readout Φ (∑ i, w i • P i)) (readout Ψ (∑ i, w i • P i)) E =
      ∑ i, w i * success p (readout Φ (P i)) (readout Ψ (P i)) E := by
  simp only [success, gain_ensemble, Finset.mul_sum, ← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl fun _ _ => by ring

theorem ensemble_equality {Φ Ψ : Process d f} {p b : ℝ}
    (hb : b ∈ upperBounds (outcomes Φ Ψ p r)) {E : Mat (f * r)} (he : IsTest E)
    {ι : Type} [Fintype ι] (w : ι → ℝ) (v : ι → Fin d × Fin r → ℂ)
    (hw : ∀ i, 0 ≤ w i) (tw : ∑ i, w i = 1) (hv : ∀ i, star (v i) ⬝ᵥ v i = 1) :
    let P := fun i => vecMulVec (v i) (star (v i))
    let X := ∑ i, w i • P i
    success p (readout Φ X) (readout Ψ X) E = b ↔
      ∀ i, 0 < w i → success p (readout Φ (P i)) (readout Ψ (P i)) E = b := by
  intro P X
  let g := fun i => success p (readout Φ (P i)) (readout Ψ (P i)) E
  have bd (i : ι) : g i ≤ b :=
    hb ⟨P i, E, posSemidef_vecMulVec_self_star _, by
      unfold P; rw [trace_vecMulVec, dotProduct_comm, hv], he, rfl⟩
  have zero : (∑ i, w i * (b - g i)) = b -
      success p (readout Φ X) (readout Ψ X) E := by
    simp only [X, score_ensemble, mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul, tw,
      one_mul, g]
  rw [eq_comm, ← sub_eq_zero, ← zero,
    Finset.sum_eq_zero_iff_of_nonneg (fun i _ => mul_nonneg (hw i) (sub_nonneg.mpr (bd i)))]
  constructor
  · intro all i hi
    exact (sub_eq_zero.mp ((mul_eq_zero.mp (all i (Finset.mem_univ i))).resolve_left hi.ne')).symm
  · intro all i _
    rcases (hw i).eq_or_lt with h | h
    · rw [← h, zero_mul]
    · rw [show g i = b from all i h, sub_self, mul_zero]

end ChannelTesting
