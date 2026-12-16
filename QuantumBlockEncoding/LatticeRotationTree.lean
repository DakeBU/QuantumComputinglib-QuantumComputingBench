/-
Copyright (c) 2026 Anthropic, PBC. All rights reserved.
Released under Apache 2.0 license; the upstream LICENSE and NOTICE are retained
in research-wiki/external-lean-libraries/anthropic-lattices/.
SPDX-License-Identifier: Apache-2.0

Modified for QuantumComputinglib: the amplitude-error mechanism of
QL.sum_amps_sub_sq_le is adapted to the existing actual PrimitiveCircuit,
PrimitiveBasis, liftGate and exact uniformly controlled RY compiler. The bound
is rescaled to the standard RY half-angle convention. This is an experimental
adapter, not an admission of the lattice algorithms or their cost theorems.
-/
import QuantumBlockEncoding.RealAmplitudePreparation
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds

set_option autoImplicit false

namespace QuantumBlockEncoding.LatticeRotationTree

open RealAmplitudePreparation
open Robin.ComplexLCU

/-- Same chronological, low-bit-first tree as the existing table preparation,
but its exact logical conditional angles are supplied explicitly. -/
noncomputable def rotationTree (n : ℕ)
    (θ : (b : ℕ) → PrimitiveBasis b → ExactAngle) : PrimitiveCircuit n :=
  match n with
  | 0 => []
  | b + 1 => (rotationTree b θ).map liftGate ++
      compileUniformlyControlledRy b Fin.castSucc (Fin.last b) Fin.castSucc_ne_last (θ b)

private noncomputable def column (n : ℕ)
    (θ : (b : ℕ) → PrimitiveBasis b → ExactAngle) (x : PrimitiveBasis n) : ℝ :=
  (evalPrimitiveCircuit (rotationTree n θ) x (fun _ => 0)).re

private theorem entry_succ (n : ℕ) (θ : (b : ℕ) → PrimitiveBasis b → ExactAngle)
    (x : PrimitiveBasis (n + 1)) :
    evalPrimitiveCircuit (rotationTree (n + 1) θ) x (fun _ => 0) =
      standardRyMatrix (θ n (Fin.init x)).eval (x (Fin.last n)) 0 *
        evalPrimitiveCircuit (rotationTree n θ) (Fin.init x) (fun _ => 0) := by
  simp only [rotationTree, evalPrimitiveCircuit_append, eval_liftCircuit,
    compileUniformlyControlledRy_eval_controlledRyBlockMatrix]
  exact controlledLast_mul_lift _ _ _

private theorem column_succ (n : ℕ) (θ : (b : ℕ) → PrimitiveBasis b → ExactAngle)
    (x : PrimitiveBasis (n + 1)) :
    column (n + 1) θ x =
      (if x (Fin.last n) = 0 then Real.cos ((θ n (Fin.init x)).eval / 2)
        else Real.sin ((θ n (Fin.init x)).eval / 2)) * column n θ (Fin.init x) := by
  unfold column
  rw [entry_succ]
  generalize hx : x (Fin.last n) = bit
  fin_cases bit <;>
    simp [standardRyMatrix, realRotation, realOrthogonalRotation, Complex.mul_re,
      -Complex.ofReal_div, -Complex.ofReal_cos, -Complex.ofReal_sin]

private theorem entry_real (n : ℕ) (θ : (b : ℕ) → PrimitiveBasis b → ExactAngle)
    (x : PrimitiveBasis n) :
    evalPrimitiveCircuit (rotationTree n θ) x (fun _ => 0) = (column n θ x : ℂ) := by
  induction n with
  | zero =>
      have hx : x = (fun _ => 0) := Subsingleton.elim _ _
      simp [rotationTree, evalPrimitiveCircuit, column, hx]
  | succ n ih =>
      rw [entry_succ, ih, column_succ]
      generalize hx : x (Fin.last n) = bit
      fin_cases bit <;>
        simp [standardRyMatrix, realRotation, realOrthogonalRotation]

private theorem sum_snoc (n : ℕ) (f : PrimitiveBasis (n + 1) → ℝ) :
    ∑ x, f x = ∑ x : PrimitiveBasis n, (f (Fin.snoc x 0) + f (Fin.snoc x 1)) := by
  rw [← (lastBasisEquiv n).symm.sum_comp]
  simp [Fintype.sum_prod_type, Fin.sum_univ_two]

private theorem column_mass (n : ℕ) (θ : (b : ℕ) → PrimitiveBasis b → ExactAngle) :
    ∑ x : PrimitiveBasis n, column n θ x ^ 2 = 1 := by
  induction n with
  | zero =>
      have hcol (x : PrimitiveBasis 0) : column 0 θ x = 1 := by
        have hx : x = (fun _ => 0) := Subsingleton.elim _ _
        simp [column, rotationTree, evalPrimitiveCircuit, hx]
      simp only [hcol, one_pow, Finset.sum_const, Finset.card_univ]
      norm_num [PrimitiveBasis]
  | succ n ih =>
      rw [sum_snoc]
      simp only [column_succ, Fin.init_snoc, Fin.snoc_last, if_true,
        show (1 : Fin 2) ≠ 0 from by decide, if_false]
      calc
        _ = ∑ x : PrimitiveBasis n, column n θ x ^ 2 := by
          apply Finset.sum_congr rfl
          intro x _
          linear_combination column n θ x ^ 2 * Real.cos_sq_add_sin_sq ((θ n x).eval / 2)
        _ = 1 := ih

private theorem split_error (A B a b δ : ℝ) (near : |a - b| ≤ δ) :
    (Real.cos a * A - Real.cos b * B) ^ 2 +
        (Real.sin a * A - Real.sin b * B) ^ 2 ≤
      (A - B) ^ 2 + δ ^ 2 / 2 * (A ^ 2 + B ^ 2) := by
  have bounds := abs_le.1 near
  have cos_near : 1 - Real.cos (a - b) ≤ δ ^ 2 / 2 := by
    linarith [sq_le_sq' bounds.1 bounds.2, Real.one_sub_sq_div_two_le_cos (x := a - b)]
  calc
    _ = (A - B) ^ 2 + 2 * A * B * (1 - Real.cos (a - b)) := by
      rw [Real.cos_sub]
      linear_combination A ^ 2 * Real.cos_sq_add_sin_sq a + B ^ 2 * Real.cos_sq_add_sin_sq b
    _ ≤ (A - B) ^ 2 + (A ^ 2 + B ^ 2) * (δ ^ 2 / 2) := by
      gcongr _ + ?_
      exact mul_le_mul (two_mul_le_add_sq A B) cos_near
        (sub_nonneg.2 (Real.cos_le_one _)) (by positivity)
    _ = _ := by ring

private theorem column_error_sq_le {n : ℕ}
    {θ φ : (b : ℕ) → PrimitiveBasis b → ExactAngle} {δ : ℝ}
    (near : ∀ b < n, ∀ x, |(θ b x).eval - (φ b x).eval| ≤ δ) :
    (∑ x : PrimitiveBasis n, (column n θ x - column n φ x) ^ 2) ≤
      (n : ℝ) * δ ^ 2 / 4 := by
  induction n with
  | zero => simp [column, rotationTree, evalPrimitiveCircuit]
  | succ n ih =>
      have ih' := ih fun b hb => near b (by omega)
      rw [sum_snoc]
      have split (x : PrimitiveBasis n) :
          (column (n + 1) θ (Fin.snoc x 0) - column (n + 1) φ (Fin.snoc x 0)) ^ 2 +
            (column (n + 1) θ (Fin.snoc x 1) - column (n + 1) φ (Fin.snoc x 1)) ^ 2 ≤
          (column n θ x - column n φ x) ^ 2 +
            (δ / 2) ^ 2 / 2 * (column n θ x ^ 2 + column n φ x ^ 2) := by
        simp only [column_succ, Fin.init_snoc, Fin.snoc_last, if_true,
          show (1 : Fin 2) ≠ 0 from by decide, if_false]
        apply split_error
        have h := near n n.lt_succ_self x
        rw [← sub_div, abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 2)]
        exact div_le_div_of_nonneg_right h (by norm_num)
      calc
        _ ≤ ∑ x : PrimitiveBasis n, ((column n θ x - column n φ x) ^ 2 +
              (δ / 2) ^ 2 / 2 * (column n θ x ^ 2 + column n φ x ^ 2)) :=
          Finset.sum_le_sum fun x _ => split x
        _ = (∑ x : PrimitiveBasis n, (column n θ x - column n φ x) ^ 2) + δ ^ 2 / 4 := by
          rw [Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_add_distrib,
            column_mass, column_mass]
          ring
        _ ≤ (n : ℝ) * δ ^ 2 / 4 + δ ^ 2 / 4 := add_le_add ih' le_rfl
        _ = _ := by push_cast; ring

/-- Squared Euclidean error of the ACTUAL compiled first columns. The input
bound is on logical conditional RY angles, before exact UCRY decomposition;
this is not an arbitrary physical-gate rounding or whole-operator bound. -/
theorem firstColumn_error_sq_le {n : ℕ}
    {θ φ : (b : ℕ) → PrimitiveBasis b → ExactAngle} {δ : ℝ}
    (near : ∀ b < n, ∀ x, |(θ b x).eval - (φ b x).eval| ≤ δ) :
    (∑ x : PrimitiveBasis n, ‖evalPrimitiveCircuit (rotationTree n θ) x (fun _ => 0) -
      evalPrimitiveCircuit (rotationTree n φ) x (fun _ => 0)‖ ^ 2) ≤ (n : ℝ) * δ ^ 2 / 4 := by
  simpa only [entry_real, ← Complex.ofReal_sub, Complex.norm_real, Real.norm_eq_abs, sq_abs]
    using column_error_sq_le near

/-- The existing table preparer's split angles. Unused levels default to zero;
used levels take the split angle, which may also be zero. No table evaluation cost is asserted. -/
noncomputable def tableAngles : (n : ℕ) → (PrimitiveBasis n → ℝ) →
    (b : ℕ) → PrimitiveBasis b → ExactAngle
  | 0, _ => fun _ _ => .rational 0
  | n + 1, f => fun b x =>
      if h : b = n then
        splitAngle (f (Fin.snoc (h ▸ x) 0)) (f (Fin.snoc (h ▸ x) 1))
      else tableAngles n (marginal f) b x

private theorem rotationTree_congr {n : ℕ}
    {θ φ : (b : ℕ) → PrimitiveBasis b → ExactAngle}
    (same : ∀ b < n, θ b = φ b) : rotationTree n θ = rotationTree n φ := by
  induction n with
  | zero => rfl
  | succ n ih =>
      simp only [rotationTree]
      rw [ih (fun b hb => same b (by omega)), same n n.lt_succ_self]

/-- A real existing consumer: this is precisely the original table circuit,
not an unrelated recurrence with a similar name. Its exponential gate count
is unchanged. -/
theorem rotationTree_tableAngles (n : ℕ) (f : PrimitiveBasis n → ℝ) :
    rotationTree n (tableAngles n f) = prepareCircuit n f := by
  induction n with
  | zero => rfl
  | succ n ih =>
      have lower : rotationTree n (tableAngles (n + 1) f) =
          rotationTree n (tableAngles n (marginal f)) :=
        rotationTree_congr fun b hb => by
          funext x
          simp only [tableAngles, dif_neg (Nat.ne_of_lt hb)]
      simp only [rotationTree, prepareCircuit]
      rw [lower, ih]
      congr 1
      congr 1
      funext x
      simp [tableAngles]

/-- Conditional logical-angle approximation of the actual normalized target
in the existing real-amplitude preparer. This preserves the existing mass and
nonnegative-table premises; no polynomial-time mass or angle supplier is added. -/
theorem normalized_target_error_sq_le {n : ℕ} (f : PrimitiveBasis n → ℝ)
    (nonneg : ∀ x, 0 ≤ f x) (positive : 0 < normSq f)
    {φ : (b : ℕ) → PrimitiveBasis b → ExactAngle} {δ : ℝ}
    (near : ∀ b < n, ∀ x, |(tableAngles n f b x).eval - (φ b x).eval| ≤ δ) :
    (∑ x : PrimitiveBasis n, ‖(f x / Real.sqrt (normSq f) : ℂ) -
      evalPrimitiveCircuit (rotationTree n φ) x (fun _ => 0)‖ ^ 2) ≤ (n : ℝ) * δ ^ 2 / 4 := by
  have result := firstColumn_error_sq_le near
  simpa only [rotationTree_tableAngles, prepareCircuit_firstColumn f nonneg positive,
    Complex.ofReal_div] using result

end QuantumBlockEncoding.LatticeRotationTree
