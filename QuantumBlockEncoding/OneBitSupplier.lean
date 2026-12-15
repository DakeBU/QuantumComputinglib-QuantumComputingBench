import QuantumBlockEncoding.LatticeCDF
import QuantumBlockEncoding.PrimitiveDepthBound

/-! # A one-bit conditional mass supplier

Local specialization of the rational CDF interface. Read the output from
most to least significant bit: toss a fair coin unless the preceding bit
was one, in which case write zero. This is not the uniform distribution
on valid strings. No classical endpoint table is used by the emitter.

The reference goal and address conversion follow the local LatticeCDF
adapter of anthropics/formal-math, lattices, revision
487d55985d80f85f6b749248c513ec43eae38336 (Anthropic, PBC, Apache-2.0;
see research-wiki/external-lean-libraries/anthropic-lattices/). The
integer law and one-predecessor circuit are local, not an upstream result. -/

set_option autoImplicit false
namespace QuantumBlockEncoding.OneBitSupplier

/-- Integer endpoints of prefix r with denominator 2^b, including empty intervals. -/
def window : ℕ → ℕ → ℕ × ℕ
  | 0, r => if r = 0 then (0, 1) else (1, 1)
  | b + 1, j =>
    let r := j / 2
    let w := window b r
    let mid := if r % 2 = 0 then w.1 + w.2 else 2 * w.2
    if j % 2 = 0 then (2 * w.1, mid) else (mid, 2 * w.2)

/-- Mass strictly before index r; the function stays at one beyond the last word. -/
def cdf (g r : ℕ) : ℚ := (window g r).1 / (2 : ℚ)^g

/-- On a fresh zero bit, split evenly after zero and write zero after one. The first bit splits evenly. -/
def stage : (b : ℕ) → PrimitiveCircuit (b+1)
  | 0 => [.ry 0 (.piRational (1/2))]
  | n + 1 =>
    compileUniformlyControlledRy 1 (fun _ => (Fin.last n).castSucc)
      (Fin.last (n+1)) (fun _ => Fin.castSucc_ne_last _)
      (fun y => if y 0 = 0 then .piRational (1/2) else .piRational 0)

/-- Build the primitive list in time order, before assigning public wire numbers. -/
def chronological : (g : ℕ) → PrimitiveCircuit g
  | 0 => []
  | b + 1 => (chronological b).map RealAmplitudePreparation.liftGate ++ stage b

/-- Emit the first bit on the highest wire and use only adjacent controls. Wire relabeling adds no gates. -/
def circuit (g : ℕ) : PrimitiveCircuit g :=
  PrimitiveWireRename.circuit Fin.revPerm (chronological g)

private theorem left (b r : ℕ) :
    window (b+1) (2*r) =
      (2 * (window b r).1, if r % 2 = 0 then (window b r).1 + (window b r).2
        else 2 * (window b r).2) := by
  simp [window]

private theorem right (b r : ℕ) :
    window (b+1) (2*r+1) =
      (if r % 2 = 0 then (window b r).1 + (window b r).2
        else 2 * (window b r).2, 2 * (window b r).2) := by
  simp [window, show (2*r+1)/2 = r by omega, show (2*r+1)%2 = 1 by omega]

/-- Endpoints fit in g+1 bits and each right endpoint is the next left endpoint. -/
theorem window_ok (g : ℕ) : ∀ r : ℕ, (window g r).1 ≤ (window g r).2 ∧
    (window g r).2 ≤ 2^g ∧ (window g r).2 = (window g (r+1)).1 := by
  induction g with
  | zero =>
    intro r
    cases r <;> simp [window]
  | succ g ih =>
    intro j
    let r := j / 2
    obtain ⟨hl,hu,hnext⟩ := ih r
    rw [pow_succ]
    rcases show j = 2*r ∨ j = 2*r+1 by dsimp [r]; omega with he|he
    · rw [he, left g r, right g r]
      refine ⟨?_, ?_, rfl⟩ <;> dsimp only <;> split <;> omega
    · rw [he, show 2*r+1+1 = 2*(r+1) by omega, right, left]
      simp only
      split <;> omega

private theorem endpoints (g : ℕ) :
    (window g 0).1 = 0 ∧ (window g (2^g)).1 = 2^g := by
  induction g with
  | zero => decide
  | succ g ih =>
    constructor
    · simpa only [Nat.mul_zero, ih.1] using congrArg Prod.fst (left g 0)
    · rw [pow_succ', left]
      exact congrArg (2 * ·) ih.2

/-- The integer rule yields a nondecreasing rational cumulative weight with total mass one. -/
theorem cdf_ok (g : ℕ) : Monotone (cdf g) ∧ cdf g 0 = 0 ∧ cdf g (2^g) = 1 := by
  refine ⟨monotone_nat_of_le_succ ?_, by simp [cdf, (endpoints g).1], ?_⟩
  · intro r
    apply div_le_div_of_nonneg_right _ (by positivity)
    exact_mod_cast ((window_ok g r).1.trans_eq (window_ok g r).2.2)
  · simp [cdf, (endpoints g).2]

/-- Normalized weights transform without dividing by the parent.
The zero-mass case therefore requires no positivity assumption. -/
theorem child_law (b r : ℕ) (s : Fin 2) :
    cdf (b+1) (2*r+s.val+1) - cdf (b+1) (2*r+s.val) =
      if r % 2 = 0 then (cdf b (r+1) - cdf b r) / 2
      else if s = 0 then cdf b (r+1) - cdf b r else 0 := by
  have weight (n j : ℕ) : cdf n (j+1) - cdf n j =
      ((window n j).2 : ℚ) / 2^n - (window n j).1 / 2^n := by
    simp only [cdf, (window_ok n j).2.2]
  rw [weight, weight]
  fin_cases s
  · simp only [Nat.add_zero, left]
    by_cases h : r % 2 = 0 <;> simp [h, pow_succ] <;> field_simp
    ring
  · simp only [right]
    by_cases h : r % 2 = 0 <;> simp [h, pow_succ]
    field_simp
    ring

open RealAmplitudePreparation

private theorem counts (g : ℕ) :
    (chronological g).ryCount = g + (g-1) ∧
    (chronological g).cxCount = 2 * (g-1) ∧
    (chronological g).length = g + 3 * (g-1) := by
  induction g with
  | zero => exact ⟨rfl, rfl, rfl⟩
  | succ b ih =>
    simp only [chronological, PrimitiveCircuit.ryCount_append, liftCircuit_ryCount,
      PrimitiveCircuit.cxCount_append, liftCircuit_cxCount, List.length_append,
      List.length_map, ih.1, ih.2.1, ih.2.2]
    cases b with
    | zero => exact ⟨rfl, rfl, rfl⟩
    | succ b =>
      have hr : (stage (b+1)).ryCount = 2 := rfl
      have hc : (stage (b+1)).cxCount = 2 := rfl
      have hl : (stage (b+1)).length = 4 := rfl
      rw [hr,hc,hl]
      omega

/-- Count all logical RY and CX gates and bound scheduled depth, including the empty circuit at width zero. -/
theorem resources (g : ℕ) : (circuit g).ryCount = g + (g-1) ∧
    (circuit g).cxCount = 2 * (g-1) ∧ (circuit g).gateCount = g + 3 * (g-1) ∧
    (circuit g).resource.depth ≤ g + 3 * (g-1) ∧ (circuit g).resource.oracleCalls = 0 := by
  obtain ⟨hr,hc,hl⟩ := counts g
  have h : (circuit g).gateCount = g + 3 * (g-1) :=
    (PrimitiveWireRename.gateCount ..).trans hl
  exact ⟨(PrimitiveWireRename.ryCount ..).trans hr, (PrimitiveWireRename.cxCount ..).trans hc,
    h, (PrimitiveCircuit.resource_depth_le_gateCount _).trans_eq h, rfl⟩

open TensorTrainWord Robin.ComplexLCU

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

/-- On zero input the complex amplitudes are the nonnegative square roots of the masses. They match the full CDF reference on this input only. -/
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
