import RayState
import CubicMass

namespace AmplifiedOutput
open Matrix FiniteChannel StateTesting

open scoped ComplexOrder

variable {d : Nat}

private theorem projector_cubic (P Q : Mat d) (c : ℝ)
    (p : P * P = P) (q : Q * Q = Q)
    (pq : P * Q * P = c • P) (qp : Q * P * Q = c • Q) :
    (P - Q) * (P - Q) * (P - Q) = (1 - c) • (P - Q) := by
  have left : P * Q * Q = P * Q := by rw [Matrix.mul_assoc, q]
  have right : Q * P * P = Q * P := by rw [Matrix.mul_assoc, p]
  simp only [Matrix.sub_mul, Matrix.mul_sub, p, q, pq, qp, left, right, sub_smul,
    one_smul, smul_sub]
  abel

theorem pure_gap {x z : EuclideanSpace ℂ (Fin d)} (hx : x ≠ 0) (hz : z ≠ 0) :
    gap (rayDensity x) (rayDensity z) ^ 2 = 1 - fidelity x z := by
  obtain ⟨px, tx, ix⟩ := ray_state hx
  obtain ⟨pz, tz, iz⟩ := ray_state hz
  obtain ⟨overlap, xzx⟩ := ray_overlap hx hz
  have zxz := (ray_overlap hz hx).2
  have symm : fidelity z x = fidelity x z := by
    rw [fidelity, fidelity, norm_inner_symm, mul_comm (‖z‖ ^ 2)]
  rw [symm] at zxz
  apply mass_of_cubic (px.isHermitian.sub pz.isHermitian) _
    (projector_cubic _ _ _ ix iz xzx zxz)
  rw [Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, ix, iz, trace_sub, trace_sub,
    trace_sub, trace_mul_comm (rayDensity z), overlap, tx, tz, Complex.ofReal_sub,
    Complex.ofReal_one]
  ring

end AmplifiedOutput
