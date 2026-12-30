import NormTransport
import DistinctSignals

/-! Independent signals and the role of target norm promises. -/

namespace SignalProduct
open Matrix QITInstrument QuantumBlockEncoding.BlockEncodingClassics
open scoped Matrix.Norms.L2Operator
open QuantumBlockEncoding.QASCChapter9

private theorem scaled_contract {s d : Nat} (U : Matrix (Fin (s*d)) (Fin (s*d)) ℂ)
    (a : Fin s) (hu : U ∈ Matrix.unitaryGroup _ ℂ) (α : ℝ) (hα : 0 < α) :
    ‖(α : ℂ) • signalKraus U a a‖ ≤ α := by
  rw [norm_smul, Complex.norm_of_nonneg hα.le]
  exact mul_le_of_le_one_right hα.le (selected_contraction U a hu)

theorem scaled_block {l r d : Nat}
    (U : Matrix (Fin (l*d)) (Fin (l*d)) ℂ) (V : Matrix (Fin (r*d)) (Fin (r*d)) ℂ)
    (a : Fin l) (b : Fin r) (α β : ℝ) :
    ((α * β : ℝ) : ℂ) • signalKraus (separate U V) (productIndex a b) (productIndex a b) =
      ((α : ℂ) • signalKraus U a a) * ((β : ℂ) • signalKraus V b b) := by
  rw [separate_block, Complex.ofReal_mul, Matrix.smul_mul, Matrix.mul_smul, smul_smul]

theorem separate_error {l r d : Nat}
    (U : Matrix (Fin (l*d)) (Fin (l*d)) ℂ) (V : Matrix (Fin (r*d)) (Fin (r*d)) ℂ)
    (a : Fin l) (b : Fin r) (A B : Matrix (Fin d) (Fin d) ℂ)
    (α β δ ε : ℝ) (hα : 0 < α) (hβ : 0 < β)
    (hu : U ∈ Matrix.unitaryGroup _ ℂ) (hv : V ∈ Matrix.unitaryGroup _ ℂ)
    (hA : ‖A - (α : ℂ) • signalKraus U a a‖ ≤ δ)
    (hB : ‖B - (β : ℂ) • signalKraus V b b‖ ≤ ε) :
    ‖A * B - ((α * β : ℝ) : ℂ) • signalKraus (separate U V)
      (productIndex a b) (productIndex a b)‖ ≤ α * ε + β * δ + δ * ε := by
  have hd := (norm_nonneg _).trans hA
  have he := (norm_nonneg _).trans hB
  have hnb := target_norm_le B V b β ε hβ hv hB
  rw [scaled_block]
  exact (two_estimates _ _ _ _ δ ε hA hB).1.trans ((add_le_add
    (mul_le_mul_of_nonneg_right (scaled_contract U a hu α hα) he)
    (mul_le_mul_of_nonneg_right hnb hd)).trans_eq (by ring))

/-- Either of the two norm promises is sufficient for the linear estimate. -/
theorem separate_linear {l r d : Nat}
    (U : Matrix (Fin (l*d)) (Fin (l*d)) ℂ) (V : Matrix (Fin (r*d)) (Fin (r*d)) ℂ)
    (a : Fin l) (b : Fin r) (A B : Matrix (Fin d) (Fin d) ℂ)
    (α β δ ε : ℝ) (hα : 0 < α) (hβ : 0 < β)
    (hu : U ∈ Matrix.unitaryGroup _ ℂ) (hv : V ∈ Matrix.unitaryGroup _ ℂ)
    (hA : ‖A - (α : ℂ) • signalKraus U a a‖ ≤ δ)
    (hB : ‖B - (β : ℂ) • signalKraus V b b‖ ≤ ε)
    (h : ‖A‖ ≤ α ∨ ‖B‖ ≤ β) :
    ‖A * B - ((α * β : ℝ) : ℂ) • signalKraus (separate U V)
      (productIndex a b) (productIndex a b)‖ ≤ α * ε + β * δ := by
  have hd := (norm_nonneg _).trans hA
  have he := (norm_nonneg _).trans hB
  rw [scaled_block]
  obtain ⟨h₁, h₂⟩ := two_estimates _ _ _ _ δ ε hA hB
  rcases h with ha | hb
  · exact h₂.trans (add_le_add (mul_le_mul_of_nonneg_right ha he)
      (mul_le_mul_of_nonneg_right (scaled_contract V b hv β hβ) hd))
  · exact h₁.trans (add_le_add (mul_le_mul_of_nonneg_right (scaled_contract U a hu α hα) he)
      (mul_le_mul_of_nonneg_right hb hd))

end SignalProduct
