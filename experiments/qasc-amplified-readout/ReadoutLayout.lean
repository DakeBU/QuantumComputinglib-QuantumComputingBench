import OutputQuality
import GapMetric

namespace AmplifiedOutput
open FiniteChannel StateTesting

variable {d f : Nat}

noncomputable def rayDensity (x : EuclideanSpace ℂ (Fin d)) : Mat d :=
  ((‖x‖ ^ 2)⁻¹ : ℝ) • Matrix.vecMulVec x.ofLp (star x.ofLp)

end AmplifiedOutput
