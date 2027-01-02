import CappedEstimate

namespace AmplifiedOutput

example (M : ℕ) (hit outcome : ℕ → ℝ) :
    reported M hit outcome 0 = 0 ∧ calls M hit 0 = 0 := by
  simp [reported, calls]

example (q : ℝ) (N : ℕ) :
    reported 1 (fun _ => 1) (fun _ => q) (N + 1) = q := by
  simp [reported, SignalWindow.mean]

example : tailRisk 1 (1 / 2) (1 / 2) (1 / 2) = 1 := by
  norm_num [tailRisk, countMean]

example : tailRisk 1 0 0 (1 / 2) = 0 := by
  norm_num [tailRisk, countMean]

end AmplifiedOutput
