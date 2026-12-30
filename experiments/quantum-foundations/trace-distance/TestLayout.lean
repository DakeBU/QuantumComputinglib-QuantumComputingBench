import ChannelLift
import Mathlib.Analysis.Matrix.Order
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace StateTesting
open Matrix FiniteChannel
open scoped MatrixOrder ComplexOrder

variable {d f : Nat}

def IsTest (E : Mat d) : Prop := E.PosSemidef ∧ (1 - E).PosSemidef

noncomputable def mass (H : Mat d) : ℝ := (CFC.abs H).trace.re

noncomputable def gap (ρ σ : Mat d) : ℝ := mass (ρ - σ) / 2

noncomputable def gain (E H : Mat d) : ℝ := (E * H).trace.re

noncomputable def success (p : ℝ) (ρ σ E : Mat d) : ℝ :=
  p * gain E ρ + (1 - p) * gain (1 - E) σ

end StateTesting
