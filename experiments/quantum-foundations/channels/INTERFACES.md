# Fixed declaration packet

Complex column action. Matrix.single i j 1 has its only nonzero entry
at row i and column j. The ordinary trace has no dimension divisor.
For any branch label b, branch K X b sums K b a * X * (K b a)ᴴ over
every alternative a. The function traceRight sums entries at equal
second indices. Superscript ᴴ takes the conjugate transpose.

```lean
import ExtendedInstrument
import Marginal

namespace FiniteChannel
open Matrix QITInstrument QITMarginal
open scoped ComplexOrder Kronecker

abbrev Mat (n : Nat) := Matrix (Fin n) (Fin n) ℂ
abbrev Process (d f : Nat) := Mat d →ₗ[ℂ] Mat f
abbrev Family (d f r : Nat) := Fin r → Matrix (Fin f) (Fin d) ℂ
abbrev Lift (d f r : Nat) := Matrix (Fin f × Fin r) (Fin d) ℂ

variable {d f r : Nat}

noncomputable def choi (Φ : Process d f) :
    Matrix (Fin f × Fin d) (Fin f × Fin d) ℂ :=
  Matrix.of fun p q => Φ (Matrix.single p.2 q.2 1) p.1 q.1

noncomputable def amplify (Φ : Process d f) {R : Type}
    (X : Matrix (Fin d × R) (Fin d × R) ℂ) :
    Matrix (Fin f × R) (Fin f × R) ℂ :=
  Matrix.of fun p q =>
    Φ (Matrix.of fun i j => X (i, p.2) (j, q.2)) p.1 q.1

def CP (Φ : Process d f) : Prop :=
  ∀ (R : Type) [Fintype R] (X : Matrix (Fin d × R) (Fin d × R) ℂ),
    X.PosSemidef → (amplify Φ X).PosSemidef

def TP (Φ : Process d f) : Prop := ∀ X, (Φ X).trace = X.trace

noncomputable def outputTrace (Φ : Process d f) : Mat d :=
  traceRight ((choi Φ).submatrix Prod.swap Prod.swap)

def Represents (Φ : Process d f) (K : Family d f r) : Prop :=
  ∀ X, Φ X = branch (fun _ : Unit => K) X ()

def Realizes (Φ : Process d f) (V : Lift d f r) : Prop :=
  ∀ X, Φ X = traceRight (V * X * Vᴴ)

theorem cp_iff (Φ : Process d f) :
    CP Φ ↔ (choi Φ).PosSemidef

theorem kraus_iff (Φ : Process d f) (r : Nat) :
    (∃ K : Family d f r, Represents Φ K) ↔ CP Φ ∧ (choi Φ).rank ≤ r

theorem tp_iff (Φ : Process d f) :
    TP Φ ↔ outputTrace Φ = 1

theorem channel_iff (Φ : Process d f) (r : Nat) :
    (∃ V : Lift d f r, Vᴴ * V = 1 ∧ Realizes Φ V) ↔
      (choi Φ).PosSemidef ∧ outputTrace Φ = 1 ∧ (choi Φ).rank ≤ r

end FiniteChannel
```
