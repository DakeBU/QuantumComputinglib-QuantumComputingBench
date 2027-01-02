import OptimalProbe
import ReferenceBudget

namespace ChannelTesting
open Matrix FiniteChannel StateTesting QITMarginal QITInstrument
open scoped ComplexOrder

variable {d f r : Nat}

abbrev ErrorIndex (d : Nat) := (Fin d × Fin d) × Bool

noncomputable def displacement (i j : Fin d) (b : Bool) : Mat d :=
  if b then Matrix.single i i 1 - Matrix.single j j 1
  else if i = j then 0 else Matrix.single i j 1

noncomputable def scaleError (d : Nat) : ℂ :=
  ((Real.sqrt (3 * ((d : ℝ) - 1)))⁻¹ : ℝ)

noncomputable def errors (d : Nat) : Family d d (Fintype.card (ErrorIndex d)) :=
  fun a =>
    let x := (Fintype.equivFin (ErrorIndex d)).symm a
    scaleError d • displacement x.1.1 x.1.2 x.2

noncomputable def disturbance (d : Nat) : Process d d where
  toFun X := branch (fun _ : Unit => errors d) X ()
  map_add' X Y := by simp only [branch, Matrix.mul_add, Matrix.add_mul, Finset.sum_add_distrib]
  map_smul' c X := by simp only [branch, Matrix.mul_smul, Matrix.smul_mul,
    Finset.smul_sum, RingHom.id_apply]

end ChannelTesting
