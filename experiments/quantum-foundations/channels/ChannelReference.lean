import ChannelLift

/-! Preservation of the other marginal characterizes trace preservation. -/

namespace FiniteChannel
open Matrix QITInstrument QITMarginal
open scoped ComplexOrder Kronecker

variable {d f r : Nat}

theorem tp_lift {Φ : Process d f} {V : Lift d f r} (h : Realizes Φ V) :
    TP Φ ↔ Vᴴ * V = 1 := by
  have k : Represents Φ (slices V) := (stack_action Φ _).mp h
  rw [tp_effect k, ← stack_gram]
  rfl

/-- Even without positivity, this test includes off-diagonal reference coherences. -/
theorem tp_reference (Φ : Process d f) :
    TP Φ ↔ ∀ (R : Type) (X : Matrix (Fin d × R) (Fin d × R) ℂ),
      traceRight ((amplify Φ X).submatrix Prod.swap Prod.swap) =
        traceRight (X.submatrix Prod.swap Prod.swap) := by
  constructor
  · intro h R X
    ext p q
    exact h (Matrix.of fun i j => X (i,p) (j,q))
  · intro h X
    let Z : Matrix (Fin d × Unit) (Fin d × Unit) ℂ :=
      Matrix.of fun i j => X i.1 j.1
    exact congrArg (fun M : Matrix Unit Unit ℂ => M () ()) (h Unit Z)

end FiniteChannel
