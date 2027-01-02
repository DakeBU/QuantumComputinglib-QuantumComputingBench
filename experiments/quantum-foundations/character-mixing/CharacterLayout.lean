import OrbitSpan

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

noncomputable def characterMass (U : G →* Mat d) : ℝ :=
  ∑ g : G, ‖(U g).trace‖ ^ 2

noncomputable def residual (Φ : Process d d) :
    Matrix (Fin d × Fin d) (Fin d × Fin d) ℂ :=
  choi Φ - (d : ℂ)⁻¹ • 1

end FiniteTwirl
