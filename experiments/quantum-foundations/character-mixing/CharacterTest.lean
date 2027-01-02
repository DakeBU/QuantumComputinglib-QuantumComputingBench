import CharacterPurity
import ChoiCenter

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

theorem mixing_defect (hd : 0 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    ((residual (average U))ᴴ * residual (average U)).trace =
      (characterMass U : ℂ) / (Fintype.card G : ℂ) - 1 := by
  rw [centered_trace hd (average_channel U hu).2.1, average_purity U hu]

theorem character_criterion (hd : 0 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    orbitSpans U ↔ characterMass U = (Fintype.card G : ℝ) := by
  have nz : (Fintype.card G : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_pos.ne'
  rw [← orbit_criterion hd U hu, ← zero_residual,
    ← Matrix.trace_conjTranspose_mul_self_eq_zero_iff, mixing_defect hd U hu,
    sub_eq_zero, div_eq_iff nz, one_mul, ← Complex.ofReal_natCast, Complex.ofReal_inj]

end FiniteTwirl
