import Endpoints

set_option autoImplicit false
namespace QuantumBlockEncoding.OneBitSupplier
open RealAmplitudePreparation TensorTrainWord Robin.ComplexLCU

private def index {n : ℕ} (x : PrimitiveBasis n) : ℕ :=
  (primitiveBasisLEEquiv n (reverseBasis n x)).val

private theorem index_step {n : ℕ} (x : PrimitiveBasis (n+1)) :
    index x = 2 * index (Fin.init x) + (x (Fin.last n)).val := by
  have h (y : PrimitiveBasis n) (s : Fin 2) :
      index (Fin.snoc y s) = 2 * index y + s.val := by
    change (primitiveBasisLEEquiv (n+1) (Fin.snoc y s ∘ Fin.rev)).val = _
    rw [Fin.snoc_comp_rev, primitiveBasisLEEquiv_succ_value]
    simp [index, reverseBasis, Nat.add_comm]
  simpa only [Fin.snoc_init_self] using h (Fin.init x) (x (Fin.last n))

private def angle (r : ℕ) : ExactAngle :=
  if r % 2 = 0 then .piRational (1/2) else .piRational 0

private theorem stage_action (b : ℕ) :
    evalPrimitiveCircuit (stage b) =
      controlledRyBlockMatrix Fin.castSucc (Fin.last b) Fin.castSucc_ne_last
        (fun x => angle (index x)) := by
  cases b with
  | zero =>
    have he : (fun x : PrimitiveBasis 0 => angle (index x)) =
        (fun _ => ExactAngle.piRational (1/2)) := by
      funext x
      have hi : index x = 0 := Nat.lt_one_iff.mp (by simp [index])
      simp [hi, angle]
    rw [he]
    exact compileUniformlyControlledRy_eval_controlledRyBlockMatrix Fin.castSucc
      (Fin.last 0) Fin.castSucc_ne_last (fun _ => .piRational (1/2))
  | succ n =>
    have prev (x : PrimitiveBasis (n+1)) :
        angle (index x) =
          (if x (Fin.last n) = 0 then ExactAngle.piRational (1/2) else .piRational 0) := by
      unfold angle
      rw [index_step]
      have he : (2 * index (Fin.init x) + (x (Fin.last n)).val) % 2 = 0 ↔
          x (Fin.last n) = 0 := by omega
      rw [if_congr he rfl rfl]
    rw [stage, compileUniformlyControlledRy_eval_controlledRyBlockMatrix]
    ext x y
    simp only [controlledRyBlockMatrix_apply, prev]
    rfl

private theorem fair (s : Fin 2) : standardRyMatrix (Real.pi / 2) s 0 =
    (Real.sqrt (1/2) : ℂ) := by
  have hf : Real.sqrt (1/2) = Real.sqrt 2 / 2 := by
    rw [Real.sqrt_div (by norm_num : (0 : ℝ) ≤ 1), Real.sqrt_one]
    have h := Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 2)
    field_simp
    nlinarith
  rw [standardRyMatrix, show Real.pi / 2 / 2 = Real.pi / 4 by ring, hf]
  fin_cases s
  · change realRotation (Real.pi / 4) 0 0 = _
    rw [realRotation_zero_zero, Real.cos_pi_div_four]
  · change realRotation (Real.pi / 4) 1 0 = _
    rw [realRotation_one_zero, Real.sin_pi_div_four]

private noncomputable def amp (b r : ℕ) : ℂ :=
  Real.sqrt ((cdf b (r+1) - cdf b r : ℚ) : ℝ)

private theorem branch (b r : ℕ) (s : Fin 2) :
    standardRyMatrix (angle r).eval s 0 * amp b r = amp (b+1) (2*r+s.val) := by
  unfold amp
  rw [child_law]
  by_cases hp : r % 2 = 0
  · rw [if_pos hp]
    have e : (angle r).eval = Real.pi / 2 := by
      simp [angle, hp, ExactAngle.eval]
      ring
    rw [e, fair, ← Complex.ofReal_mul, ← Real.sqrt_mul (by norm_num : (0:ℝ) ≤ 1/2)]
    push_cast
    congr 2
    ring
  · fin_cases s <;> simp [angle, hp, ExactAngle.eval]

private theorem prefixes (g : ℕ) (x : PrimitiveBasis g) :
    evalPrimitiveCircuit (chronological g) x (fun _ => 0) = amp g (index x) := by
  induction g with
  | zero =>
    have hx : x = (fun _ => 0) := Subsingleton.elim _ _
    have hi : index x = 0 := Nat.lt_one_iff.mp (by simp [index])
    rw [hi]
    simp [chronological, evalPrimitiveCircuit, hx, amp, cdf, window]
  | succ b ih =>
    rw [chronological, evalPrimitiveCircuit_append, eval_liftCircuit, stage_action,
      controlledLast_mul_lift, ih, index_step x]
    exact branch b (index (Fin.init x)) (x (Fin.last b))

theorem column (g : ℕ) : ∀ x : PrimitiveBasis g, let j := (primitiveBasisLEEquiv g x).val
    evalPrimitiveCircuit (circuit g) x (fun _ => 0) =
      ((Real.sqrt ((cdf g (j+1) - cdf g j : ℚ) : ℝ)) : ℂ) ∧
    evalPrimitiveCircuit (circuit g) x (fun _ => 0) =
      evalPrimitiveCircuit (LatticeCDF.circuit g (cdf g)) x (fun _ => 0) := by
  intro x
  obtain ⟨hm,h0,h1⟩ := cdf_ok g
  have hp : cdf g 0 < cdf g (2^g) := by rw [h0,h1]; norm_num
  have rev : reverseBasis g (reverseBasis g x) = x := (reverseBasis g).left_inv x
  rw [circuit, PrimitiveWireRename.eval_circuit, PrimitiveWireRename.matrix_apply,
      LatticeCDF.ideal_firstColumn g _ hm hp x]
  have h := prefixes g (reverseBasis g x)
  unfold index at h
  rw [rev] at h
  constructor
  · exact h
  · simp only [h1, h0, sub_zero, div_one]
    exact h

end QuantumBlockEncoding.OneBitSupplier
