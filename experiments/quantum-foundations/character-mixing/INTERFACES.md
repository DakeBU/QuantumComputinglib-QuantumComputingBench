# Character and mixing statements

The upstream import supplies the finite action and channel definitions.

```lean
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

theorem average_purity (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    ((choi (average U))ᴴ * choi (average U)).trace =
      (characterMass U : ℂ) / (Fintype.card G : ℂ)

theorem centered_trace (hd : 0 < d) {Φ : Process d d} (ht : TP Φ) :
    ((residual Φ)ᴴ * residual Φ).trace = ((choi Φ)ᴴ * choi Φ).trace - 1

theorem zero_residual (Φ : Process d d) :
    residual Φ = 0 ↔ uniform Φ

theorem mixing_defect (hd : 0 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    ((residual (average U))ᴴ * residual (average U)).trace =
      (characterMass U : ℂ) / (Fintype.card G : ℂ) - 1

theorem character_criterion (hd : 0 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    orbitSpans U ↔ characterMass U = (Fintype.card G : ℝ)

theorem strict_group_bound (hd : 1 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (hs : orbitSpans U) : d ^ 2 < Fintype.card G

end FiniteTwirl
```
