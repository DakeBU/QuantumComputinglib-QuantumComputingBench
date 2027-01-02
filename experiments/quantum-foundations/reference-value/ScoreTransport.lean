import ReferenceLift
import OptimalProbe

namespace ChannelTesting
open Matrix FiniteChannel StateTesting QITMarginal
open scoped ComplexOrder

variable {d f r s : Nat}

/-- The isometry preserves both traces *and* orthogonality of the Jordan parts. -/
theorem mass_isometry {a b : Nat} {B : Matrix (Fin b) (Fin a) ℂ}
    (hB : Bᴴ * B = 1) {H : Mat a} (hh : H.IsHermitian) :
    mass (B * H * Bᴴ) = mass H := by
  have tr (X : Mat a) : (B * X * Bᴴ).trace = X.trace := by
    rw [trace_mul_cycle, hB, one_mul]
  obtain ⟨P, N, E, hP, hN, h, total, he, _, hit, miss⟩ := jordan hh
  have z := separated_product he hP hit miss
  have orth : B * P * Bᴴ * (B * N * Bᴴ) = 0 := by
    rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, Matrix.mul_assoc (B * P),
      hB, Matrix.mul_one, Matrix.mul_assoc B P, z, Matrix.mul_zero, Matrix.zero_mul]
  rw [total, h, Matrix.mul_sub, Matrix.sub_mul,
    (mass_add_iff (hP.mul_mul_conjTranspose_same B) (hN.mul_mul_conjTranspose_same B)).mpr orth,
    tr, tr]

private theorem transport_up {Φ Ψ : Process d f}
    (first : CP Φ ∧ TP Φ) (second : CP Ψ ∧ TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1)
    (v : Fin d × Fin r → ℂ) (w : Fin d × Fin s → ℂ) (hrs : r ≤ s)
    (hsame : traceRight (vecMulVec v (star v)) = traceRight (vecMulVec w (star w))) :
    pureScore Φ Ψ p v = pureScore Φ Ψ p w := by
  -- Only the positivity halves of the channel contracts are needed here.
  have hc := first.1
  have hk := second.1
  obtain ⟨B, hB, carry⟩ := shared_isometry (f := f) v w hrs hsame
  have hX := posSemidef_vecMulVec_self_star v
  have hA : (readout Φ (vecMulVec v (star v))).PosSemidef :=
    (hc (Fin r) _ hX).submatrix _
  have hC : (readout Ψ (vecMulVec v (star v))).PosSemidef :=
    (hk (Fin r) _ hX).submatrix _
  have herm := (hA.smul hp).isHermitian.sub (hC.smul (sub_nonneg.mpr hq)).isHermitian
  unfold pureScore
  dsimp only
  rw [carry Φ hc, carry Ψ hk, ← mass_isometry hB herm, Matrix.mul_sub, Matrix.sub_mul,
    Matrix.mul_smul, Matrix.mul_smul, Matrix.smul_mul, Matrix.smul_mul]

theorem same_value {Φ Ψ : Process d f} (hc : CP Φ) (ht : TP Φ) (hk : CP Ψ) (hu : TP Ψ)
    {p : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1)
    (v : Fin d × Fin r → ℂ) (w : Fin d × Fin s → ℂ)
    (hsame : traceRight (vecMulVec v (star v)) = traceRight (vecMulVec w (star w))) :
    pureScore Φ Ψ p v = pureScore Φ Ψ p w := by
  rcases le_total r s with hrs | hsr
  · exact transport_up ⟨hc, ht⟩ ⟨hk, hu⟩ hp hq v w hrs hsame
  · exact (transport_up ⟨hc, ht⟩ ⟨hk, hu⟩ hp hq w v hsr hsame.symm).symm

end ChannelTesting
