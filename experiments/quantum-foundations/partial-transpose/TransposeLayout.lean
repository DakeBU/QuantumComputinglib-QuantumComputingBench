import MixtureLayout

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder Kronecker

variable {d : Nat}

noncomputable def rightTranspose (d : ℕ) (X : Mat (d * d)) : Mat (d * d) :=
  Matrix.of fun p q =>
    let e : Fin d × Fin d ≃ Fin (d * d) := finProdFinEquiv
    X (e ((e.symm p).1, (e.symm q).2)) (e ((e.symm q).1, (e.symm p).2))

noncomputable def twinKet (d : ℕ) : Fin (d * d) → ℂ := fun p =>
  let e : Fin d × Fin d ≃ Fin (d * d) := finProdFinEquiv
  if (e.symm p).1 = (e.symm p).2 then 1 else 0

noncomputable def twinMatrix (d : ℕ) : Mat (d * d) :=
  vecMulVec (twinKet d) (star (twinKet d))

end FiniteTwirl
