import Lean
import QuantumBlockEncoding.AdjacentGivens
import QuantumBlockEncoding.BandedSparseAccessPrimitive
import QuantumBlockEncoding.ConcreteSemantics
import QuantumBlockEncoding.GHLHamiltonian
import QuantumBlockEncoding.HermiteBernstein
import QuantumBlockEncoding.HermiteBinaryCutoff
import QuantumBlockEncoding.HermiteCutRank
import QuantumBlockEncoding.HermiteIntervalMass
import QuantumBlockEncoding.HermitePolynomial
import QuantumBlockEncoding.PrimitiveWireRename
import QuantumBlockEncoding.RealAmplitudePreparation
import QuantumBlockEncoding.RealIsometryCompletion
import QuantumBlockEncoding.ReversibleClassical
import QuantumBlockEncoding.Robin.ComplexLCU
import QuantumBlockEncoding.SequentialBondPreparation
import QuantumBlockEncoding.TensorTrainCanonical
open scoped BigOperators
universe u v w

namespace QCBCompatPreflight.Case0.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_be105_gram : ∀ (c s : ℝ), star (QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation c s) * (QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation c s) = (fun row column : Fin 2 => if row = column then ((c * c + s * s : ℝ) : ℂ) else 0) :=
by
  intro c s
  ext row column
  fin_cases row <;> fin_cases column <;>
    simp [QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation,
      Matrix.mul_apply, Fin.sum_univ_two] <;> ring

set_option maxHeartbeats 400000 in
theorem qcb_step_be105_root : ∀ (c s : ℝ), (QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation c s) ∈ Matrix.unitaryGroup (Fin 2) ℂ ↔ c ^ 2 + s ^ 2 = 1 :=
by
  intro c s
  constructor
  · intro unitary
    have gram_eq := Matrix.mem_unitaryGroup_iff'.mp unitary
    rw [qcb_step_be105_gram c s] at gram_eq
    have entry := congrArg (fun (M : Matrix (Fin 2) (Fin 2) ℂ) => M 0 0) gram_eq
    simp at entry
    have real_entry : c * c + s * s = 1 := by exact_mod_cast entry
    nlinarith [real_entry]
  · intro normalization
    apply QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation_unitary
    nlinarith [normalization]

end QCBCompatPreflight.Case0.DAG

namespace QCBCompatPreflight.Case0.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ (c s : ℝ), (QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation c s) ∈ Matrix.unitaryGroup (Fin 2) ℂ ↔ c ^ 2 + s ^ 2 = 1 :=
by
  have gram : ∀ (c s : ℝ), star (QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation c s) * (QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation c s) = (fun row column : Fin 2 => if row = column then ((c * c + s * s : ℝ) : ℂ) else 0) :=
  by
    intro c s
    ext row column
    fin_cases row <;> fin_cases column <;>
      simp [QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation,
        Matrix.mul_apply, Fin.sum_univ_two] <;> ring

  intro c s
  constructor
  · intro unitary
    have gram_eq := Matrix.mem_unitaryGroup_iff'.mp unitary
    rw [gram c s] at gram_eq
    have entry := congrArg (fun (M : Matrix (Fin 2) (Fin 2) ℂ) => M 0 0) gram_eq
    simp at entry
    have real_entry : c * c + s * s = 1 := by exact_mod_cast entry
    nlinarith [real_entry]
  · intro normalization
    apply QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation_unitary
    nlinarith [normalization]

end QCBCompatPreflight.Case0.Control0

namespace QCBCompatPreflight.Case0.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ (c s : ℝ), (QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation c s) ∈ Matrix.unitaryGroup (Fin 2) ℂ ↔ c ^ 2 + s ^ 2 = 1 :=
by
  have gram : ∀ (c s : ℝ), star (QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation c s) * (QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation c s) = (fun row column : Fin 2 => if row = column then ((c * c + s * s : ℝ) : ℂ) else 0) :=
  by
    intro c s
    ext row column
    fin_cases row <;> fin_cases column <;>
      simp [QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation,
        Matrix.mul_apply, Fin.sum_univ_two] <;> ring

  intro c s
  constructor
  · intro unitary
    have gram_eq := Matrix.mem_unitaryGroup_iff'.mp unitary
    rw [gram c s] at gram_eq
    have entry := congrArg (fun (M : Matrix (Fin 2) (Fin 2) ℂ) => M 0 0) gram_eq
    simp at entry
    have real_entry : c * c + s * s = 1 := by exact_mod_cast entry
    nlinarith [real_entry]
  · intro normalization
    apply QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation_unitary
    nlinarith [normalization]

end QCBCompatPreflight.Case0.Control1

namespace QCBCompatPreflight.Case1.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_be107_star : ∀ {ι : Type u} {κ : Type v} [Fintype ι] [DecidableEq ι] [Fintype κ] [DecidableEq κ] (blocks : κ → Matrix ι ι ℂ), star (Matrix.blockDiagonal blocks) = Matrix.blockDiagonal (fun k => star (blocks k)) :=
by
  intro ι κ _ _ _ _ blocks
  ext ⟨row, blockRow⟩ ⟨column, blockColumn⟩
  by_cases h : blockRow = blockColumn
  · subst blockColumn
    simp [Matrix.blockDiagonal_apply]
  · have h' : blockColumn ≠ blockRow := Ne.symm h
    simp [Matrix.blockDiagonal_apply, h, h']

set_option maxHeartbeats 400000 in
theorem qcb_step_be107_gram : ∀ {ι : Type u} {κ : Type v} [Fintype ι] [DecidableEq ι] [Fintype κ] [DecidableEq κ] (blocks : κ → Matrix ι ι ℂ), star (Matrix.blockDiagonal blocks) * Matrix.blockDiagonal blocks = Matrix.blockDiagonal (fun k => star (blocks k) * blocks k) :=
by
  intro ι κ _ _ _ _ blocks
  rw [qcb_step_be107_star blocks, ← Matrix.blockDiagonal_mul]

set_option maxHeartbeats 400000 in
theorem qcb_step_be107_root : ∀ {ι : Type u} {κ : Type v} [Fintype ι] [DecidableEq ι] [Fintype κ] [DecidableEq κ] (blocks : κ → Matrix ι ι ℂ), (∀ k, blocks k ∈ Matrix.unitaryGroup ι ℂ) → Matrix.blockDiagonal blocks ∈ Matrix.unitaryGroup (ι × κ) ℂ :=
by
  intro ι κ _ _ _ _ blocks unitary
  rw [Matrix.mem_unitaryGroup_iff', qcb_step_be107_gram blocks]
  have pointwise : (fun k => star (blocks k) * blocks k) = (1 : κ → Matrix ι ι ℂ) := by
    funext k
    exact Matrix.mem_unitaryGroup_iff'.mp (unitary k)
  rw [pointwise, Matrix.blockDiagonal_one]

end QCBCompatPreflight.Case1.DAG

namespace QCBCompatPreflight.Case1.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ {ι : Type u} {κ : Type v} [Fintype ι] [DecidableEq ι] [Fintype κ] [DecidableEq κ] (blocks : κ → Matrix ι ι ℂ), (∀ k, blocks k ∈ Matrix.unitaryGroup ι ℂ) → Matrix.blockDiagonal blocks ∈ Matrix.unitaryGroup (ι × κ) ℂ :=
by
  have star_diagonal : ∀ {ι : Type u} {κ : Type v} [Fintype ι] [DecidableEq ι] [Fintype κ] [DecidableEq κ] (blocks : κ → Matrix ι ι ℂ), star (Matrix.blockDiagonal blocks) = Matrix.blockDiagonal (fun k => star (blocks k)) :=
  by
    intro ι κ _ _ _ _ blocks
    ext ⟨row, blockRow⟩ ⟨column, blockColumn⟩
    by_cases h : blockRow = blockColumn
    · subst blockColumn
      simp [Matrix.blockDiagonal_apply]
    · have h' : blockColumn ≠ blockRow := Ne.symm h
      simp [Matrix.blockDiagonal_apply, h, h']
  have gram : ∀ {ι : Type u} {κ : Type v} [Fintype ι] [DecidableEq ι] [Fintype κ] [DecidableEq κ] (blocks : κ → Matrix ι ι ℂ), star (Matrix.blockDiagonal blocks) * Matrix.blockDiagonal blocks = Matrix.blockDiagonal (fun k => star (blocks k) * blocks k) := by
    intro ι κ _ _ _ _ blocks
    rw [star_diagonal blocks, ← Matrix.blockDiagonal_mul]

  intro ι κ _ _ _ _ blocks unitary
  rw [Matrix.mem_unitaryGroup_iff', gram blocks]
  have pointwise : (fun k => star (blocks k) * blocks k) = (1 : κ → Matrix ι ι ℂ) := by
    funext k
    exact Matrix.mem_unitaryGroup_iff'.mp (unitary k)
  rw [pointwise, Matrix.blockDiagonal_one]

end QCBCompatPreflight.Case1.Control0

namespace QCBCompatPreflight.Case1.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ {ι : Type u} {κ : Type v} [Fintype ι] [DecidableEq ι] [Fintype κ] [DecidableEq κ] (blocks : κ → Matrix ι ι ℂ), (∀ k, blocks k ∈ Matrix.unitaryGroup ι ℂ) → Matrix.blockDiagonal blocks ∈ Matrix.unitaryGroup (ι × κ) ℂ :=
by
  intro ι κ _ _ _ _ blocks unitary
  exact QuantumBlockEncoding.Robin.ComplexLCU.blockDiagonal_unitary blocks unitary

end QCBCompatPreflight.Case1.Control1

namespace QCBCompatPreflight.Case2.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_be109_tensor : ∀ {ι : Type u} {κ : Type v} [Fintype ι] [DecidableEq ι] [Fintype κ] [DecidableEq κ] (left : Matrix ι ι ℂ) (right : Matrix κ κ ℂ), left ∈ Matrix.unitaryGroup ι ℂ → right ∈ Matrix.unitaryGroup κ ℂ → Matrix.kronecker left right ∈ Matrix.unitaryGroup (ι × κ) ℂ :=
by
  intro ι κ _ _ _ _ left right hleft hright
  exact Matrix.kronecker_mem_unitary hleft hright

set_option maxHeartbeats 400000 in
theorem qcb_step_be109_inner : ∀ {selector : Type v} {system : Type w} [Fintype selector] [DecidableEq selector] [Fintype system] [DecidableEq system] (prepare : Matrix selector selector ℂ), prepare ∈ Matrix.unitaryGroup selector ℂ → Matrix.kronecker prepare (1 : Matrix system system ℂ) ∈ Matrix.unitaryGroup (selector × system) ℂ :=
by
  intro selector system _ _ _ _ prepare unitary
  exact qcb_step_be109_tensor prepare (1 : Matrix system system ℂ)
    unitary (Matrix.unitaryGroup system ℂ).one_mem

set_option maxHeartbeats 400000 in
theorem qcb_step_be109_root : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (prepare : Matrix selector selector ℂ), prepare ∈ Matrix.unitaryGroup selector ℂ → (@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt prepare) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
by
  intro coefficient selector system _ _ _ _ _ _ prepare unitary
  exact qcb_step_be109_tensor (1 : Matrix coefficient coefficient ℂ)
    (Matrix.kronecker prepare (1 : Matrix system system ℂ))
    (Matrix.unitaryGroup coefficient ℂ).one_mem
    (qcb_step_be109_inner prepare unitary)

end QCBCompatPreflight.Case2.DAG

namespace QCBCompatPreflight.Case2.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (prepare : Matrix selector selector ℂ), prepare ∈ Matrix.unitaryGroup selector ℂ → (@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt prepare) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
by
  intro coefficient selector system _ _ _ _ _ _ prepare unitary
  apply Matrix.kronecker_mem_unitary
  · exact (Matrix.unitaryGroup coefficient ℂ).one_mem
  · apply Matrix.kronecker_mem_unitary
    · exact unitary
    · exact (Matrix.unitaryGroup system ℂ).one_mem

end QCBCompatPreflight.Case2.Control0

namespace QCBCompatPreflight.Case2.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (prepare : Matrix selector selector ℂ), prepare ∈ Matrix.unitaryGroup selector ℂ → (@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt prepare) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
by
  intro coefficient selector system _ _ _ _ _ _ prepare unitary
  exact QuantumBlockEncoding.Robin.ComplexLCU.selectorLift_unitary prepare unitary

end QCBCompatPreflight.Case2.Control1

namespace QCBCompatPreflight.Case3.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_expansion : ∀ {α : Type u} {β : Type v} (p : Polynomial ℝ) (d : ℕ) (hd : p.natDegree ≤ d) (row : α → ℝ) (col : β → ℝ), ∀ x y, p.eval (row x + col y) = ∑ i : Fin (d + 1), (Polynomial.taylor (row x) p).coeff (i : ℕ) * col y ^ (i : ℕ) :=
by
  intro α β p d hd row col x y
  have hdegree : (Polynomial.taylor (row x) p).natDegree < d + 1 := by
    rw [Polynomial.natDegree_taylor]
    omega
  have he := Polynomial.eval_eq_sum_range' hdegree (col y)
  rw [Polynomial.taylor_eval, ← Fin.sum_univ_eq_sum_range] at he
  simpa only [add_comm] using he

set_option maxHeartbeats 400000 in
theorem qcb_step_rank_bridge : ∀ {α : Type u} {β : Type v} [Fintype β] (d : ℕ) {F : Matrix α β ℝ}, @QuantumBlockEncoding.HermiteCutRank.FactorsThrough α β (Fin (d + 1)) inferInstance F → F.rank ≤ d + 1 :=
by
  intro α β inst d F h
  obtain ⟨A, B, hAB⟩ := h
  have hmul : F = A * B := by
    ext x y
    rw [Matrix.mul_apply]
    exact hAB x y
  rw [hmul]
  simpa using (Matrix.rank_mul_le_left A B).trans (Matrix.rank_le_card_width A)

set_option maxHeartbeats 400000 in
theorem qcb_step_factorization : ∀ {α : Type u} {β : Type v} (p : Polynomial ℝ) (d : ℕ) (hd : p.natDegree ≤ d) (row : α → ℝ) (col : β → ℝ), @QuantumBlockEncoding.HermiteCutRank.FactorsThrough α β (Fin (d + 1)) inferInstance (fun x y => p.eval (row x + col y)) :=
by
  intro α β p d hd row col
  refine ⟨(fun x i => (Polynomial.taylor (row x) p).coeff (i : ℕ)),
    (fun i y => col y ^ (i : ℕ)), ?_⟩
  intro x y
  exact qcb_step_expansion p d hd row col x y

set_option maxHeartbeats 400000 in
theorem qcb_step_root : ∀ {α : Type u} {β : Type v} [Fintype β] (p : Polynomial ℝ) (d : ℕ) (hd : p.natDegree ≤ d) (row : α → ℝ) (col : β → ℝ), (∀ x y, p.eval (row x + col y) = ∑ i : Fin (d + 1), (Polynomial.taylor (row x) p).coeff (i : ℕ) * col y ^ (i : ℕ)) ∧ @QuantumBlockEncoding.HermiteCutRank.FactorsThrough α β (Fin (d + 1)) inferInstance (fun x y => p.eval (row x + col y)) ∧ (Matrix.rank (fun x y => p.eval (row x + col y) : Matrix α β ℝ) ≤ d + 1) :=
by
  intro α β inst p d hd row col
  refine ⟨qcb_step_expansion p d hd row col,
    qcb_step_factorization p d hd row col, ?_⟩
  exact qcb_step_rank_bridge d (qcb_step_factorization p d hd row col)

end QCBCompatPreflight.Case3.DAG

namespace QCBCompatPreflight.Case3.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ {α : Type u} {β : Type v} [Fintype β] (p : Polynomial ℝ) (d : ℕ) (hd : p.natDegree ≤ d) (row : α → ℝ) (col : β → ℝ), (∀ x y, p.eval (row x + col y) = ∑ i : Fin (d + 1), (Polynomial.taylor (row x) p).coeff (i : ℕ) * col y ^ (i : ℕ)) ∧ @QuantumBlockEncoding.HermiteCutRank.FactorsThrough α β (Fin (d + 1)) inferInstance (fun x y => p.eval (row x + col y)) ∧ (Matrix.rank (fun x y => p.eval (row x + col y) : Matrix α β ℝ) ≤ d + 1) :=
by
  intro α β inst p d hd row col
  have he : ∀ x y, p.eval (row x + col y) =
      ∑ i : Fin (d + 1), (Polynomial.taylor (row x) p).coeff (i : ℕ) * col y ^ (i : ℕ) := by
    intro x y
    have hdegree : (Polynomial.taylor (row x) p).natDegree < d + 1 := by
      rw [Polynomial.natDegree_taylor]
      omega
    have hexpand := Polynomial.eval_eq_sum_range' hdegree (col y)
    rw [Polynomial.taylor_eval, ← Fin.sum_univ_eq_sum_range] at hexpand
    simpa only [add_comm] using hexpand
  let A : Matrix α (Fin (d + 1)) ℝ := fun x i => (Polynomial.taylor (row x) p).coeff (i : ℕ)
  let B : Matrix (Fin (d + 1)) β ℝ := fun i y => col y ^ (i : ℕ)
  have hF : (fun x y => p.eval (row x + col y) : Matrix α β ℝ) = A * B := by
    ext x y
    simpa only [Matrix.mul_apply, A, B] using (he x y)
  refine ⟨he, ⟨A, B, ?_⟩, ?_⟩
  · intro x y
    simpa only [A, B] using he x y
  · rw [hF]
    simpa using (Matrix.rank_mul_le_left A B).trans (Matrix.rank_le_card_width A)

end QCBCompatPreflight.Case3.Control0

namespace QCBCompatPreflight.Case3.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ {α : Type u} {β : Type v} [Fintype β] (p : Polynomial ℝ) (d : ℕ) (hd : p.natDegree ≤ d) (row : α → ℝ) (col : β → ℝ), (∀ x y, p.eval (row x + col y) = ∑ i : Fin (d + 1), (Polynomial.taylor (row x) p).coeff (i : ℕ) * col y ^ (i : ℕ)) ∧ @QuantumBlockEncoding.HermiteCutRank.FactorsThrough α β (Fin (d + 1)) inferInstance (fun x y => p.eval (row x + col y)) ∧ (Matrix.rank (fun x y => p.eval (row x + col y) : Matrix α β ℝ) ≤ d + 1) :=
by
  intro α β inst p d hd row col
  refine ⟨?_, QuantumBlockEncoding.HermiteCutRank.polynomial_add_factorization p d hd row col,
    QuantumBlockEncoding.HermiteCutRank.polynomial_add_rank_le p d hd row col⟩
  intro x y
  have hdegree : (Polynomial.taylor (row x) p).natDegree < d + 1 := by
    rw [Polynomial.natDegree_taylor]
    omega
  have he := Polynomial.eval_eq_sum_range' hdegree (col y)
  rw [Polynomial.taylor_eval, ← Fin.sum_univ_eq_sum_range] at he
  simpa only [add_comm] using he

end QCBCompatPreflight.Case3.Control1

namespace QCBCompatPreflight.Case4.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_sp009_isometry : ∀ {l r : ℕ} (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → (QuantumBlockEncoding.TensorTrainCanonical.complexCore A).conjTranspose * QuantumBlockEncoding.TensorTrainCanonical.complexCore A = 1 :=
by exact QuantumBlockEncoding.TensorTrainCanonical.complexCore_isometry

end QCBCompatPreflight.Case4.DAG

namespace QCBCompatPreflight.Case4.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ {l r : ℕ} (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → (QuantumBlockEncoding.TensorTrainCanonical.complexCore A).conjTranspose * QuantumBlockEncoding.TensorTrainCanonical.complexCore A = 1 :=
by exact QuantumBlockEncoding.TensorTrainCanonical.complexCore_isometry

end QCBCompatPreflight.Case4.Control0

namespace QCBCompatPreflight.Case5.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_be106_angle_unitary : ∀ (angle : ℝ), QuantumBlockEncoding.Robin.ComplexLCU.realRotation angle ∈ Matrix.unitaryGroup (Fin 2) ℂ :=
by
  intro angle
  unfold QuantumBlockEncoding.Robin.ComplexLCU.realRotation
  apply QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation_unitary
  nlinarith [Real.sin_sq_add_cos_sq angle]

set_option maxHeartbeats 400000 in
theorem qcb_step_be106_readout_range : ∀ (angle coefficient : ℝ), QuantumBlockEncoding.Robin.ComplexLCU.realRotation angle 0 0 = (coefficient : ℂ) → -1 ≤ coefficient ∧ coefficient ≤ 1 :=
by
  intro angle coefficient entry
  change (Real.cos angle : ℂ) = (coefficient : ℂ) at entry
  have cosine_eq : Real.cos angle = coefficient := by exact_mod_cast entry
  constructor
  · rw [← cosine_eq]
    exact Real.neg_one_le_cos angle
  · rw [← cosine_eq]
    exact Real.cos_le_one angle

set_option maxHeartbeats 400000 in
theorem qcb_step_be106_root : ∀ (angle : ℝ → ℝ), (∀ x : ℝ, -1 ≤ x → x ≤ 1 → Real.cos (angle x) = x) → ∀ x : ℝ, QuantumBlockEncoding.Robin.ComplexLCU.realRotation (angle x) ∈ Matrix.unitaryGroup (Fin 2) ℂ ∧ (QuantumBlockEncoding.Robin.ComplexLCU.realRotation (angle x) 0 0 = (x : ℂ) ↔ -1 ≤ x ∧ x ≤ 1) ∧ (1 < |x| → QuantumBlockEncoding.Robin.ComplexLCU.realRotation (angle x) 0 0 ≠ (x : ℂ)) :=
by
  intro angle onDomain x
  have readout : QuantumBlockEncoding.Robin.ComplexLCU.realRotation (angle x) 0 0 = (x : ℂ) ↔ -1 ≤ x ∧ x ≤ 1 := by
    constructor
    · exact qcb_step_be106_readout_range (angle x) x
    · intro bounds
      change (Real.cos (angle x) : ℂ) = (x : ℂ)
      exact_mod_cast onDomain x bounds.1 bounds.2
  refine ⟨qcb_step_be106_angle_unitary (angle x), readout, ?_⟩
  intro outside hit
  have bounds := readout.mp hit
  have absBound : |x| ≤ 1 := abs_le.mpr bounds
  exact (not_le_of_gt outside) absBound

end QCBCompatPreflight.Case5.DAG

namespace QCBCompatPreflight.Case5.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ (angle : ℝ → ℝ), (∀ x : ℝ, -1 ≤ x → x ≤ 1 → Real.cos (angle x) = x) → ∀ x : ℝ, QuantumBlockEncoding.Robin.ComplexLCU.realRotation (angle x) ∈ Matrix.unitaryGroup (Fin 2) ℂ ∧ (QuantumBlockEncoding.Robin.ComplexLCU.realRotation (angle x) 0 0 = (x : ℂ) ↔ -1 ≤ x ∧ x ≤ 1) ∧ (1 < |x| → QuantumBlockEncoding.Robin.ComplexLCU.realRotation (angle x) 0 0 ≠ (x : ℂ)) :=
by
  have qcb_step_be106_angle_unitary : ∀ (angle : ℝ), QuantumBlockEncoding.Robin.ComplexLCU.realRotation angle ∈ Matrix.unitaryGroup (Fin 2) ℂ :=
    by
      intro angle
      unfold QuantumBlockEncoding.Robin.ComplexLCU.realRotation
      apply QuantumBlockEncoding.Robin.ComplexLCU.realOrthogonalRotation_unitary
      nlinarith [Real.sin_sq_add_cos_sq angle]
  have qcb_step_be106_readout_range : ∀ (angle coefficient : ℝ), QuantumBlockEncoding.Robin.ComplexLCU.realRotation angle 0 0 = (coefficient : ℂ) → -1 ≤ coefficient ∧ coefficient ≤ 1 :=
    by
      intro angle coefficient entry
      change (Real.cos angle : ℂ) = (coefficient : ℂ) at entry
      have cosine_eq : Real.cos angle = coefficient := by exact_mod_cast entry
      constructor
      · rw [← cosine_eq]
        exact Real.neg_one_le_cos angle
      · rw [← cosine_eq]
        exact Real.cos_le_one angle
  intro angle onDomain x
  have readout : QuantumBlockEncoding.Robin.ComplexLCU.realRotation (angle x) 0 0 = (x : ℂ) ↔ -1 ≤ x ∧ x ≤ 1 := by
    constructor
    · exact qcb_step_be106_readout_range (angle x) x
    · intro bounds
      change (Real.cos (angle x) : ℂ) = (x : ℂ)
      exact_mod_cast onDomain x bounds.1 bounds.2
  refine ⟨qcb_step_be106_angle_unitary (angle x), readout, ?_⟩
  intro outside hit
  have bounds := readout.mp hit
  have absBound : |x| ≤ 1 := abs_le.mpr bounds
  exact (not_le_of_gt outside) absBound

end QCBCompatPreflight.Case5.Control0

namespace QCBCompatPreflight.Case5.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ (angle : ℝ → ℝ), (∀ x : ℝ, -1 ≤ x → x ≤ 1 → Real.cos (angle x) = x) → ∀ x : ℝ, QuantumBlockEncoding.Robin.ComplexLCU.realRotation (angle x) ∈ Matrix.unitaryGroup (Fin 2) ℂ ∧ (QuantumBlockEncoding.Robin.ComplexLCU.realRotation (angle x) 0 0 = (x : ℂ) ↔ -1 ≤ x ∧ x ≤ 1) ∧ (1 < |x| → QuantumBlockEncoding.Robin.ComplexLCU.realRotation (angle x) 0 0 ≠ (x : ℂ)) :=
by
  have qcb_step_be106_angle_unitary : ∀ (angle : ℝ), QuantumBlockEncoding.Robin.ComplexLCU.realRotation angle ∈ Matrix.unitaryGroup (Fin 2) ℂ :=
    by
      exact QuantumBlockEncoding.Robin.ComplexLCU.realRotation_unitary
  have qcb_step_be106_readout_range : ∀ (angle coefficient : ℝ), QuantumBlockEncoding.Robin.ComplexLCU.realRotation angle 0 0 = (coefficient : ℂ) → -1 ≤ coefficient ∧ coefficient ≤ 1 :=
    by
      intro angle coefficient entry
      change (Real.cos angle : ℂ) = (coefficient : ℂ) at entry
      have cosine_eq : Real.cos angle = coefficient := by exact_mod_cast entry
      constructor
      · rw [← cosine_eq]
        exact Real.neg_one_le_cos angle
      · rw [← cosine_eq]
        exact Real.cos_le_one angle
  intro angle onDomain x
  have readout : QuantumBlockEncoding.Robin.ComplexLCU.realRotation (angle x) 0 0 = (x : ℂ) ↔ -1 ≤ x ∧ x ≤ 1 := by
    constructor
    · exact qcb_step_be106_readout_range (angle x) x
    · intro bounds
      change (Real.cos (angle x) : ℂ) = (x : ℂ)
      exact_mod_cast onDomain x bounds.1 bounds.2
  refine ⟨qcb_step_be106_angle_unitary (angle x), readout, ?_⟩
  intro outside hit
  have bounds := readout.mp hit
  have absBound : |x| ≤ 1 := abs_le.mpr bounds
  exact (not_le_of_gt outside) absBound

end QCBCompatPreflight.Case5.Control1

namespace QCBCompatPreflight.Case6.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_be112_selector : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (prepare : Matrix selector selector ℂ), prepare ∈ Matrix.unitaryGroup selector ℂ → (@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt prepare) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
by
  intro coefficient selector system fc dc fs ds ft dt prepare unitary
  unfold QuantumBlockEncoding.Robin.ComplexLCU.selectorLift
  apply Matrix.kronecker_mem_unitary
  · exact (Matrix.unitaryGroup coefficient ℂ).one_mem
  · apply Matrix.kronecker_mem_unitary
    · exact unitary
    · exact (Matrix.unitaryGroup system ℂ).one_mem

set_option maxHeartbeats 400000 in
theorem qcb_step_be112_amplitude : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (rotation : selector → system → Matrix coefficient coefficient ℂ), (∀ s x, rotation s x ∈ Matrix.unitaryGroup coefficient ℂ) → (@QuantumBlockEncoding.Robin.ComplexLCU.amplitudeLift coefficient selector system fc dc fs ds ft dt rotation) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
by
  intro coefficient selector system fc dc fs ds ft dt rotation unitary
  unfold QuantumBlockEncoding.Robin.ComplexLCU.amplitudeLift
  apply QuantumBlockEncoding.Robin.ComplexLCU.blockDiagonal_unitary
  intro context
  exact unitary context.1 context.2

set_option maxHeartbeats 400000 in
theorem qcb_step_be112_select : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (permutation : selector → system ≃ system), (@QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dt permutation) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
by
  intro coefficient selector system fc dc fs ds ft dt permutation
  unfold QuantumBlockEncoding.Robin.ComplexLCU.selectLift
  exact QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_unitary _

set_option maxHeartbeats 400000 in
theorem qcb_step_be112_inverse_unique : ∀ {selector : Type v} [fs : Fintype selector] [ds : DecidableEq selector] (prepare : Matrix selector selector ℂ), prepare ∈ Matrix.unitaryGroup selector ℂ → ∀ (other : Matrix selector selector ℂ), other * prepare = 1 → other = star prepare :=
by
  intro selector fs ds prepare unitary other inverse
  have rightInverse : prepare * star prepare = 1 := Matrix.mem_unitaryGroup_iff.mp unitary
  calc
    other = other * 1 := (mul_one other).symm
    _ = other * (prepare * star prepare) := by rw [rightInverse]
    _ = (other * prepare) * star prepare := (mul_assoc _ _ _).symm
    _ = star prepare := by rw [inverse, one_mul]

set_option maxHeartbeats 400000 in
theorem qcb_step_be112_root : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (prepare : Matrix selector selector ℂ) (rotation : selector → system → Matrix coefficient coefficient ℂ) (permutation : selector → system ≃ system), prepare ∈ Matrix.unitaryGroup selector ℂ → (∀ s x, rotation s x ∈ Matrix.unitaryGroup coefficient ℂ) → (@QuantumBlockEncoding.Robin.ComplexLCU.prepareAmplitudeSelectUnprepare coefficient selector system fc dc fs ds ft dt prepare rotation permutation) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ ∧ (∀ (other : Matrix selector selector ℂ), other ∈ Matrix.unitaryGroup selector ℂ → ((@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt other) * ((@QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dt permutation) * ((@QuantumBlockEncoding.Robin.ComplexLCU.amplitudeLift coefficient selector system fc dc fs ds ft dt rotation) * (@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt prepare)))) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ) ∧ (∀ (other : Matrix selector selector ℂ), other * prepare = 1 → other = star prepare) :=
by
  intro coefficient selector system fc dc fs ds ft dt prepare rotation permutation prepareUnitary rotationUnitary
  have pU := @qcb_step_be112_selector coefficient selector system fc dc fs ds ft dt prepare prepareUnitary
  have aU := @qcb_step_be112_amplitude coefficient selector system fc dc fs ds ft dt rotation rotationUnitary
  have sU := @qcb_step_be112_select coefficient selector system fc dc fs ds ft dt permutation
  have suffixU := (Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ).mul_mem sU
    ((Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ).mul_mem aU pU)
  constructor
  · change star (@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt prepare) * _ ∈ _
    exact (Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ).mul_mem
      (Unitary.star_mem pU) suffixU
  · constructor
    · intro other otherUnitary
      exact (Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ).mul_mem
        (@qcb_step_be112_selector coefficient selector system fc dc fs ds ft dt other otherUnitary) suffixU
    · exact qcb_step_be112_inverse_unique prepare prepareUnitary

end QCBCompatPreflight.Case6.DAG

namespace QCBCompatPreflight.Case6.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (prepare : Matrix selector selector ℂ) (rotation : selector → system → Matrix coefficient coefficient ℂ) (permutation : selector → system ≃ system), prepare ∈ Matrix.unitaryGroup selector ℂ → (∀ s x, rotation s x ∈ Matrix.unitaryGroup coefficient ℂ) → (@QuantumBlockEncoding.Robin.ComplexLCU.prepareAmplitudeSelectUnprepare coefficient selector system fc dc fs ds ft dt prepare rotation permutation) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ ∧ (∀ (other : Matrix selector selector ℂ), other ∈ Matrix.unitaryGroup selector ℂ → ((@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt other) * ((@QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dt permutation) * ((@QuantumBlockEncoding.Robin.ComplexLCU.amplitudeLift coefficient selector system fc dc fs ds ft dt rotation) * (@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt prepare)))) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ) ∧ (∀ (other : Matrix selector selector ℂ), other * prepare = 1 → other = star prepare) :=
by
  have qcb_step_be112_selector : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (prepare : Matrix selector selector ℂ), prepare ∈ Matrix.unitaryGroup selector ℂ → (@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt prepare) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
    by
      intro coefficient selector system fc dc fs ds ft dt prepare unitary
      unfold QuantumBlockEncoding.Robin.ComplexLCU.selectorLift
      apply Matrix.kronecker_mem_unitary
      · exact (Matrix.unitaryGroup coefficient ℂ).one_mem
      · apply Matrix.kronecker_mem_unitary
        · exact unitary
        · exact (Matrix.unitaryGroup system ℂ).one_mem
  have qcb_step_be112_amplitude : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (rotation : selector → system → Matrix coefficient coefficient ℂ), (∀ s x, rotation s x ∈ Matrix.unitaryGroup coefficient ℂ) → (@QuantumBlockEncoding.Robin.ComplexLCU.amplitudeLift coefficient selector system fc dc fs ds ft dt rotation) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
    by
      intro coefficient selector system fc dc fs ds ft dt rotation unitary
      unfold QuantumBlockEncoding.Robin.ComplexLCU.amplitudeLift
      apply QuantumBlockEncoding.Robin.ComplexLCU.blockDiagonal_unitary
      intro context
      exact unitary context.1 context.2
  have qcb_step_be112_select : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (permutation : selector → system ≃ system), (@QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dt permutation) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
    by
      intro coefficient selector system fc dc fs ds ft dt permutation
      unfold QuantumBlockEncoding.Robin.ComplexLCU.selectLift
      exact QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_unitary _
  have qcb_step_be112_inverse_unique : ∀ {selector : Type v} [fs : Fintype selector] [ds : DecidableEq selector] (prepare : Matrix selector selector ℂ), prepare ∈ Matrix.unitaryGroup selector ℂ → ∀ (other : Matrix selector selector ℂ), other * prepare = 1 → other = star prepare :=
    by
      intro selector fs ds prepare unitary other inverse
      have rightInverse : prepare * star prepare = 1 := Matrix.mem_unitaryGroup_iff.mp unitary
      calc
        other = other * 1 := (mul_one other).symm
        _ = other * (prepare * star prepare) := by rw [rightInverse]
        _ = (other * prepare) * star prepare := (mul_assoc _ _ _).symm
        _ = star prepare := by rw [inverse, one_mul]
  intro coefficient selector system fc dc fs ds ft dt prepare rotation permutation prepareUnitary rotationUnitary
  have pU := @qcb_step_be112_selector coefficient selector system fc dc fs ds ft dt prepare prepareUnitary
  have aU := @qcb_step_be112_amplitude coefficient selector system fc dc fs ds ft dt rotation rotationUnitary
  have sU := @qcb_step_be112_select coefficient selector system fc dc fs ds ft dt permutation
  have suffixU := (Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ).mul_mem sU
    ((Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ).mul_mem aU pU)
  constructor
  · change star (@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt prepare) * _ ∈ _
    exact (Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ).mul_mem
      (Unitary.star_mem pU) suffixU
  · constructor
    · intro other otherUnitary
      exact (Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ).mul_mem
        (@qcb_step_be112_selector coefficient selector system fc dc fs ds ft dt other otherUnitary) suffixU
    · exact qcb_step_be112_inverse_unique prepare prepareUnitary

end QCBCompatPreflight.Case6.Control0

namespace QCBCompatPreflight.Case6.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (prepare : Matrix selector selector ℂ) (rotation : selector → system → Matrix coefficient coefficient ℂ) (permutation : selector → system ≃ system), prepare ∈ Matrix.unitaryGroup selector ℂ → (∀ s x, rotation s x ∈ Matrix.unitaryGroup coefficient ℂ) → (@QuantumBlockEncoding.Robin.ComplexLCU.prepareAmplitudeSelectUnprepare coefficient selector system fc dc fs ds ft dt prepare rotation permutation) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ ∧ (∀ (other : Matrix selector selector ℂ), other ∈ Matrix.unitaryGroup selector ℂ → ((@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt other) * ((@QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dt permutation) * ((@QuantumBlockEncoding.Robin.ComplexLCU.amplitudeLift coefficient selector system fc dc fs ds ft dt rotation) * (@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt prepare)))) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ) ∧ (∀ (other : Matrix selector selector ℂ), other * prepare = 1 → other = star prepare) :=
by
  have qcb_step_be112_selector : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (prepare : Matrix selector selector ℂ), prepare ∈ Matrix.unitaryGroup selector ℂ → (@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt prepare) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
    by
      exact @QuantumBlockEncoding.Robin.ComplexLCU.selectorLift_unitary
  have qcb_step_be112_amplitude : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (rotation : selector → system → Matrix coefficient coefficient ℂ), (∀ s x, rotation s x ∈ Matrix.unitaryGroup coefficient ℂ) → (@QuantumBlockEncoding.Robin.ComplexLCU.amplitudeLift coefficient selector system fc dc fs ds ft dt rotation) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
    by
      exact @QuantumBlockEncoding.Robin.ComplexLCU.amplitudeLift_unitary
  have qcb_step_be112_select : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (permutation : selector → system ≃ system), (@QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dt permutation) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
    by
      exact @QuantumBlockEncoding.Robin.ComplexLCU.selectLift_unitary
  have qcb_step_be112_inverse_unique : ∀ {selector : Type v} [fs : Fintype selector] [ds : DecidableEq selector] (prepare : Matrix selector selector ℂ), prepare ∈ Matrix.unitaryGroup selector ℂ → ∀ (other : Matrix selector selector ℂ), other * prepare = 1 → other = star prepare :=
    by
      intro selector fs ds prepare unitary other inverse
      have rightInverse : prepare * star prepare = 1 := Matrix.mem_unitaryGroup_iff.mp unitary
      calc
        other = other * 1 := (mul_one other).symm
        _ = other * (prepare * star prepare) := by rw [rightInverse]
        _ = (other * prepare) * star prepare := (mul_assoc _ _ _).symm
        _ = star prepare := by rw [inverse, one_mul]
  intro coefficient selector system fc dc fs ds ft dt prepare rotation permutation prepareUnitary rotationUnitary
  have pU := @qcb_step_be112_selector coefficient selector system fc dc fs ds ft dt prepare prepareUnitary
  have aU := @qcb_step_be112_amplitude coefficient selector system fc dc fs ds ft dt rotation rotationUnitary
  have sU := @qcb_step_be112_select coefficient selector system fc dc fs ds ft dt permutation
  have suffixU := (Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ).mul_mem sU
    ((Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ).mul_mem aU pU)
  constructor
  · change star (@QuantumBlockEncoding.Robin.ComplexLCU.selectorLift coefficient selector system fc dc fs ds ft dt prepare) * _ ∈ _
    exact @QuantumBlockEncoding.Robin.ComplexLCU.prepareAmplitudeSelectUnprepare_unitary coefficient selector system fc dc fs ds ft dt prepare rotation permutation prepareUnitary rotationUnitary
  · constructor
    · intro other otherUnitary
      exact (Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ).mul_mem
        (@qcb_step_be112_selector coefficient selector system fc dc fs ds ft dt other otherUnitary) suffixU
    · exact qcb_step_be112_inverse_unique prepare prepareUnitary

end QCBCompatPreflight.Case6.Control1

namespace QCBCompatPreflight.Case7.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_grid_anchor : ∀ (n : ℕ) (L : ℝ), QuantumBlockEncoding.HermiteStatePreparation.gridPoint (n + 1) L (QuantumBlockEncoding.HermiteIntervalMass.centralIndex n) = 0 :=
by
  intro n L
  simp only [QuantumBlockEncoding.HermiteStatePreparation.gridPoint,
    QuantumBlockEncoding.HermiteIntervalMass.centralIndex,
    QuantumBlockEncoding.gridSize, Nat.cast_pow, Nat.cast_ofNat, pow_succ]
  have hn : (2 : ℝ) ^ n ≠ 0 := pow_ne_zero n (by norm_num)
  field_simp
  push_cast
  ring

set_option maxHeartbeats 400000 in
theorem qcb_step_positive_counterexample : ∃ a : Fin 2 → ℝ, (∀ j, 0 < a j) ∧ (∑ j : Fin 2, (a j) ^ 2) < 1 ∧ (∀ j, a j ≠ 1) :=
by
  refine ⟨(fun _ => (1 / 2 : ℝ)), ?_, ?_, ?_⟩
  · intro j
    norm_num
  · norm_num [Fin.sum_univ_succ]
  · intro j
    norm_num

set_option maxHeartbeats 400000 in
theorem qcb_step_unit_sample : ∀ (k n : ℕ) (L : ℝ), QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude k (n + 1) L (QuantumBlockEncoding.HermiteIntervalMass.centralIndex n) = 1 :=
by
  intro k n L
  rw [QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude,
    qcb_step_grid_anchor]
  rw [QuantumBlockEncoding.HermitePolynomial.smoothInitial_middle k 0
    (by constructor <;> norm_num)]
  simpa using QuantumBlockEncoding.HermitePolynomial.sourceInterpolant_right_jet k 0 (Nat.zero_le k)

set_option maxHeartbeats 400000 in
theorem qcb_step_mass : ∀ (k n : ℕ) (L : ℝ), 1 ≤ ∑ j : Fin (QuantumBlockEncoding.gridSize (n + 1)), (QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude k (n + 1) L j) ^ 2 :=
by
  intro k n L
  have hc := qcb_step_unit_sample k n L
  have h : (QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude k (n + 1) L
      (QuantumBlockEncoding.HermiteIntervalMass.centralIndex n)) ^ 2 ≤
      ∑ j : Fin (QuantumBlockEncoding.gridSize (n + 1)),
        (QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude k (n + 1) L j) ^ 2 :=
    Finset.single_le_sum (fun j _ => sq_nonneg _)
      (Finset.mem_univ (QuantumBlockEncoding.HermiteIntervalMass.centralIndex n))
  simpa only [hc, one_pow] using h

set_option maxHeartbeats 400000 in
theorem qcb_step_normalizer : ∀ (k n : ℕ) (L : ℝ), 0 < QuantumBlockEncoding.HermiteStatePreparation.sampleNorm k (n + 1) L :=
by
  intro k n L
  unfold QuantumBlockEncoding.HermiteStatePreparation.sampleNorm
  apply Real.sqrt_pos.mpr
  have h := qcb_step_mass k n L
  linarith

set_option maxHeartbeats 400000 in
theorem qcb_step_root : ∀ (k n : ℕ) (L : ℝ) (hL : 0 < L), (QuantumBlockEncoding.HermiteStatePreparation.gridPoint (n + 1) L (QuantumBlockEncoding.HermiteIntervalMass.centralIndex n) = 0) ∧ (QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude k (n + 1) L (QuantumBlockEncoding.HermiteIntervalMass.centralIndex n) = 1) ∧ (1 ≤ ∑ j : Fin (QuantumBlockEncoding.gridSize (n + 1)), (QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude k (n + 1) L j) ^ 2) ∧ (0 < QuantumBlockEncoding.HermiteStatePreparation.sampleNorm k (n + 1) L) ∧ (∃ a : Fin 2 → ℝ, (∀ j, 0 < a j) ∧ (∑ j : Fin 2, (a j) ^ 2) < 1 ∧ (∀ j, a j ≠ 1)) :=
by
  intro k n L hL
  exact ⟨qcb_step_grid_anchor n L, qcb_step_unit_sample k n L,
    qcb_step_mass k n L, qcb_step_normalizer k n L, qcb_step_positive_counterexample⟩

end QCBCompatPreflight.Case7.DAG

namespace QCBCompatPreflight.Case7.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ (k n : ℕ) (L : ℝ) (hL : 0 < L), (QuantumBlockEncoding.HermiteStatePreparation.gridPoint (n + 1) L (QuantumBlockEncoding.HermiteIntervalMass.centralIndex n) = 0) ∧ (QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude k (n + 1) L (QuantumBlockEncoding.HermiteIntervalMass.centralIndex n) = 1) ∧ (1 ≤ ∑ j : Fin (QuantumBlockEncoding.gridSize (n + 1)), (QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude k (n + 1) L j) ^ 2) ∧ (0 < QuantumBlockEncoding.HermiteStatePreparation.sampleNorm k (n + 1) L) ∧ (∃ a : Fin 2 → ℝ, (∀ j, 0 < a j) ∧ (∑ j : Fin 2, (a j) ^ 2) < 1 ∧ (∀ j, a j ≠ 1)) :=
by
  have qcb_step_grid_anchor : ∀ (n : ℕ) (L : ℝ), QuantumBlockEncoding.HermiteStatePreparation.gridPoint (n + 1) L (QuantumBlockEncoding.HermiteIntervalMass.centralIndex n) = 0 :=
    by
      intro n L
      simp only [QuantumBlockEncoding.HermiteStatePreparation.gridPoint,
        QuantumBlockEncoding.HermiteIntervalMass.centralIndex,
        QuantumBlockEncoding.gridSize, Nat.cast_pow, Nat.cast_ofNat, pow_succ]
      have hn : (2 : ℝ) ^ n ≠ 0 := pow_ne_zero n (by norm_num)
      field_simp
      push_cast
      ring
  have qcb_step_unit_sample : ∀ (k n : ℕ) (L : ℝ), QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude k (n + 1) L (QuantumBlockEncoding.HermiteIntervalMass.centralIndex n) = 1 :=
    by
      intro k n L
      rw [QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude,
        qcb_step_grid_anchor]
      rw [QuantumBlockEncoding.HermitePolynomial.smoothInitial_middle k 0
        (by constructor <;> norm_num)]
      simpa using QuantumBlockEncoding.HermitePolynomial.sourceInterpolant_right_jet k 0 (Nat.zero_le k)
  have qcb_step_mass : ∀ (k n : ℕ) (L : ℝ), 1 ≤ ∑ j : Fin (QuantumBlockEncoding.gridSize (n + 1)), (QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude k (n + 1) L j) ^ 2 :=
    by
      intro k n L
      have hc := qcb_step_unit_sample k n L
      have h : (QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude k (n + 1) L
          (QuantumBlockEncoding.HermiteIntervalMass.centralIndex n)) ^ 2 ≤
          ∑ j : Fin (QuantumBlockEncoding.gridSize (n + 1)),
            (QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude k (n + 1) L j) ^ 2 :=
        Finset.single_le_sum (fun j _ => sq_nonneg _)
          (Finset.mem_univ (QuantumBlockEncoding.HermiteIntervalMass.centralIndex n))
      simpa only [hc, one_pow] using h
  have qcb_step_normalizer : ∀ (k n : ℕ) (L : ℝ), 0 < QuantumBlockEncoding.HermiteStatePreparation.sampleNorm k (n + 1) L :=
    by
      intro k n L
      unfold QuantumBlockEncoding.HermiteStatePreparation.sampleNorm
      apply Real.sqrt_pos.mpr
      have h := qcb_step_mass k n L
      linarith
  have qcb_step_positive_counterexample : ∃ a : Fin 2 → ℝ, (∀ j, 0 < a j) ∧ (∑ j : Fin 2, (a j) ^ 2) < 1 ∧ (∀ j, a j ≠ 1) :=
    by
      refine ⟨(fun _ => (1 / 2 : ℝ)), ?_, ?_, ?_⟩
      · intro j
        norm_num
      · norm_num [Fin.sum_univ_succ]
      · intro j
        norm_num
  intro k n L hL
  exact ⟨qcb_step_grid_anchor n L, qcb_step_unit_sample k n L,
    qcb_step_mass k n L, qcb_step_normalizer k n L, qcb_step_positive_counterexample⟩

end QCBCompatPreflight.Case7.Control0

namespace QCBCompatPreflight.Case7.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ (k n : ℕ) (L : ℝ) (hL : 0 < L), (QuantumBlockEncoding.HermiteStatePreparation.gridPoint (n + 1) L (QuantumBlockEncoding.HermiteIntervalMass.centralIndex n) = 0) ∧ (QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude k (n + 1) L (QuantumBlockEncoding.HermiteIntervalMass.centralIndex n) = 1) ∧ (1 ≤ ∑ j : Fin (QuantumBlockEncoding.gridSize (n + 1)), (QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude k (n + 1) L j) ^ 2) ∧ (0 < QuantumBlockEncoding.HermiteStatePreparation.sampleNorm k (n + 1) L) ∧ (∃ a : Fin 2 → ℝ, (∀ j, 0 < a j) ∧ (∑ j : Fin 2, (a j) ^ 2) < 1 ∧ (∀ j, a j ≠ 1)) :=
by
  intro k n L hL
  refine ⟨QuantumBlockEncoding.HermiteIntervalMass.gridPoint_central n L, ?_,
    QuantumBlockEncoding.HermiteIntervalMass.sampled_mass_ge_one k n L,
    QuantumBlockEncoding.HermiteStatePreparation.sampleNorm_pos k (n + 1) L, ?_⟩
  · rw [QuantumBlockEncoding.HermiteStatePreparation.sampledAmplitude,
      QuantumBlockEncoding.HermiteIntervalMass.gridPoint_central,
      QuantumBlockEncoding.HermiteIntervalMass.smoothInitial_zero]
  · refine ⟨(fun _ => (1 / 2 : ℝ)), ?_, ?_, ?_⟩
    · intro j; norm_num
    · norm_num [Fin.sum_univ_succ]
    · intro j; norm_num

end QCBCompatPreflight.Case7.Control1

namespace QCBCompatPreflight.Case8.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_interval_value : ∀ (n remaining start : ℕ) (L : ℝ) (hL : 0 < L) (hlo : start ≤ QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L) (hhi : QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L ≤ start + 2 ^ remaining), (QuantumBlockEncoding.HermiteBinaryCutoff.search remaining start (QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat n L start) (QuantumBlockEncoding.HermiteBoundaryInjection.gridStep n L * (2 : ℝ) ^ remaining)).value = QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L :=
by
  intro n remaining start L hL hlo hhi
  have half_span (step : ℝ) (r : ℕ) :
      (step * (2 : ℝ) ^ (r + 1)) / 2 = step * (2 : ℝ) ^ r := by
    rw [pow_succ]
    ring
  have middle_point (r s : ℕ) :
      QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat n L s +
          QuantumBlockEncoding.HermiteBoundaryInjection.gridStep n L * (2 : ℝ) ^ r =
        QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat n L (s + 2 ^ r) := by
    simp only [QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat,
      QuantumBlockEncoding.HermiteBoundaryInjection.affinePoint,
      Nat.cast_add, Nat.cast_pow, Nat.cast_ofNat]
    ring
  induction remaining generalizing start with
  | zero =>
      simp only [QuantumBlockEncoding.HermiteBinaryCutoff.search,
        QuantumBlockEncoding.HermiteBinaryCutoff.below,
        QuantumBlockEncoding.StoredGivens.charge, bind, pure,
        QuantumBlockEncoding.StoredGivens.Run.bind, QuantumBlockEncoding.StoredGivens.Run.pure]
      by_cases h : QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat n L start < -1
      · have hc := (QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat_lt_neg_one_iff n L hL start).mp h
        simp [h]
        norm_num at hhi
        omega
      · have hc : ¬ start < QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L := by
          intro hc
          exact h ((QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat_lt_neg_one_iff n L hL start).mpr hc)
        simp [h]
        omega
  | succ remaining ih =>
      simp only [QuantumBlockEncoding.HermiteBinaryCutoff.search,
        QuantumBlockEncoding.StoredGivens.div, QuantumBlockEncoding.StoredGivens.add,
        QuantumBlockEncoding.HermiteBinaryCutoff.below, QuantumBlockEncoding.StoredGivens.charge,
        bind, QuantumBlockEncoding.StoredGivens.Run.bind, half_span, middle_point]
      by_cases h : QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat n L (start + 2 ^ remaining) < -1
      · simp only [h, decide_true, if_true]
        apply ih
        · have := (QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat_lt_neg_one_iff n L hL _).mp h
          omega
        · rw [pow_succ] at hhi
          omega
      · simp only [h, decide_false, Bool.false_eq_true, if_false]
        apply ih start hlo
        have hc : ¬ start + 2 ^ remaining < QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L := by
          intro hc
          exact h ((QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat_lt_neg_one_iff n L hL _).mpr hc)
        omega

set_option maxHeartbeats 400000 in
theorem qcb_step_search_ledger : ∀ (remaining start : ℕ) (lower span : ℝ) (op : QuantumBlockEncoding.StoredGivens.Op), (QuantumBlockEncoding.HermiteBinaryCutoff.search remaining start lower span).cost op = 2 * remaining * QuantumBlockEncoding.StoredGivens.tick .field op + (remaining + 1) * QuantumBlockEncoding.StoredGivens.tick .compare op :=
by
  intro remaining start lower span op
  induction remaining generalizing start lower span with
  | zero =>
      simp [QuantumBlockEncoding.HermiteBinaryCutoff.search,
        QuantumBlockEncoding.HermiteBinaryCutoff.below,
        QuantumBlockEncoding.StoredGivens.charge, bind, pure,
        QuantumBlockEncoding.StoredGivens.Run.bind, QuantumBlockEncoding.StoredGivens.Run.pure]
  | succ remaining ih =>
      simp only [QuantumBlockEncoding.HermiteBinaryCutoff.search,
        QuantumBlockEncoding.StoredGivens.div, QuantumBlockEncoding.StoredGivens.add,
        QuantumBlockEncoding.HermiteBinaryCutoff.below,
        QuantumBlockEncoding.StoredGivens.charge, bind, QuantumBlockEncoding.StoredGivens.Run.bind]
      by_cases h : lower + span / 2 < -1 <;> simp [h, ih] <;> ring

set_option maxHeartbeats 400000 in
theorem qcb_step_producer_value : ∀ (n : ℕ) (L : ℝ) (hL : 0 < L), (QuantumBlockEncoding.HermiteBinaryCutoff.compute n L).value = QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L :=
by
  intro n L hL
  have root_span : QuantumBlockEncoding.HermiteBoundaryInjection.gridStep n L * (2 : ℝ) ^ n = Real.pi * L := by
    simp only [QuantumBlockEncoding.HermiteBoundaryInjection.gridStep,
      QuantumBlockEncoding.gridSize, pow_succ]
    have hp : (2 : ℝ) ^ n ≠ 0 := pow_ne_zero _ (by norm_num)
    field_simp
    push_cast
    ring
  have h := qcb_step_interval_value n n 0 L hL (Nat.zero_le _) (by
    simpa using QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex_le_midpoint n L hL)
  simpa [QuantumBlockEncoding.HermiteBinaryCutoff.compute,
    QuantumBlockEncoding.StoredGivens.mul, QuantumBlockEncoding.StoredGivens.sub,
    QuantumBlockEncoding.StoredGivens.charge, bind, QuantumBlockEncoding.StoredGivens.Run.bind,
    QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat,
    QuantumBlockEncoding.HermiteBoundaryInjection.affinePoint, root_span] using h

set_option maxHeartbeats 400000 in
theorem qcb_step_producer_ledger : ∀ (n : ℕ) (L : ℝ) (op : QuantumBlockEncoding.StoredGivens.Op), (QuantumBlockEncoding.HermiteBinaryCutoff.compute n L).cost op = (2 * n + 2) * QuantumBlockEncoding.StoredGivens.tick .field op + (n + 1) * QuantumBlockEncoding.StoredGivens.tick .compare op :=
by
  intro n L op
  simp [QuantumBlockEncoding.HermiteBinaryCutoff.compute,
    QuantumBlockEncoding.StoredGivens.mul, QuantumBlockEncoding.StoredGivens.sub,
    QuantumBlockEncoding.StoredGivens.charge, bind, QuantumBlockEncoding.StoredGivens.Run.bind,
    qcb_step_search_ledger]
  ring

set_option maxHeartbeats 400000 in
theorem qcb_step_root : ∀ (n : ℕ) (L : ℝ) (hL : 0 < L), ((QuantumBlockEncoding.HermiteBinaryCutoff.compute n L).value = QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L) ∧ ((QuantumBlockEncoding.HermiteBinaryCutoff.search n 0 (-Real.pi * L) (Real.pi * L)).cost .field = 2 * n) ∧ ((QuantumBlockEncoding.HermiteBinaryCutoff.search n 0 (-Real.pi * L) (Real.pi * L)).cost .compare = n + 1) ∧ ((QuantumBlockEncoding.HermiteBinaryCutoff.compute n L).cost .field = 2 * n + 2) ∧ ((QuantumBlockEncoding.HermiteBinaryCutoff.compute n L).cost .compare = n + 1) :=
by
  intro n L hL
  refine ⟨qcb_step_producer_value n L hL, ?_, ?_, ?_, ?_⟩
  · simp [qcb_step_search_ledger, QuantumBlockEncoding.StoredGivens.tick]
  · simp [qcb_step_search_ledger, QuantumBlockEncoding.StoredGivens.tick]
  · simp [qcb_step_producer_ledger, QuantumBlockEncoding.StoredGivens.tick]
  · simp [qcb_step_producer_ledger, QuantumBlockEncoding.StoredGivens.tick]

end QCBCompatPreflight.Case8.DAG

namespace QCBCompatPreflight.Case8.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ (n : ℕ) (L : ℝ) (hL : 0 < L), ((QuantumBlockEncoding.HermiteBinaryCutoff.compute n L).value = QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L) ∧ ((QuantumBlockEncoding.HermiteBinaryCutoff.search n 0 (-Real.pi * L) (Real.pi * L)).cost .field = 2 * n) ∧ ((QuantumBlockEncoding.HermiteBinaryCutoff.search n 0 (-Real.pi * L) (Real.pi * L)).cost .compare = n + 1) ∧ ((QuantumBlockEncoding.HermiteBinaryCutoff.compute n L).cost .field = 2 * n + 2) ∧ ((QuantumBlockEncoding.HermiteBinaryCutoff.compute n L).cost .compare = n + 1) :=
by
  have qcb_step_interval_value : ∀ (n remaining start : ℕ) (L : ℝ) (hL : 0 < L) (hlo : start ≤ QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L) (hhi : QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L ≤ start + 2 ^ remaining), (QuantumBlockEncoding.HermiteBinaryCutoff.search remaining start (QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat n L start) (QuantumBlockEncoding.HermiteBoundaryInjection.gridStep n L * (2 : ℝ) ^ remaining)).value = QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L :=
    by
      intro n remaining start L hL hlo hhi
      have half_span (step : ℝ) (r : ℕ) :
          (step * (2 : ℝ) ^ (r + 1)) / 2 = step * (2 : ℝ) ^ r := by
        rw [pow_succ]
        ring
      have middle_point (r s : ℕ) :
          QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat n L s +
              QuantumBlockEncoding.HermiteBoundaryInjection.gridStep n L * (2 : ℝ) ^ r =
            QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat n L (s + 2 ^ r) := by
        simp only [QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat,
          QuantumBlockEncoding.HermiteBoundaryInjection.affinePoint,
          Nat.cast_add, Nat.cast_pow, Nat.cast_ofNat]
        ring
      induction remaining generalizing start with
      | zero =>
          simp only [QuantumBlockEncoding.HermiteBinaryCutoff.search,
            QuantumBlockEncoding.HermiteBinaryCutoff.below,
            QuantumBlockEncoding.StoredGivens.charge, bind, pure,
            QuantumBlockEncoding.StoredGivens.Run.bind, QuantumBlockEncoding.StoredGivens.Run.pure]
          by_cases h : QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat n L start < -1
          · have hc := (QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat_lt_neg_one_iff n L hL start).mp h
            simp [h]
            norm_num at hhi
            omega
          · have hc : ¬ start < QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L := by
              intro hc
              exact h ((QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat_lt_neg_one_iff n L hL start).mpr hc)
            simp [h]
            omega
      | succ remaining ih =>
          simp only [QuantumBlockEncoding.HermiteBinaryCutoff.search,
            QuantumBlockEncoding.StoredGivens.div, QuantumBlockEncoding.StoredGivens.add,
            QuantumBlockEncoding.HermiteBinaryCutoff.below, QuantumBlockEncoding.StoredGivens.charge,
            bind, QuantumBlockEncoding.StoredGivens.Run.bind, half_span, middle_point]
          by_cases h : QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat n L (start + 2 ^ remaining) < -1
          · simp only [h, decide_true, if_true]
            apply ih
            · have := (QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat_lt_neg_one_iff n L hL _).mp h
              omega
            · rw [pow_succ] at hhi
              omega
          · simp only [h, decide_false, Bool.false_eq_true, if_false]
            apply ih start hlo
            have hc : ¬ start + 2 ^ remaining < QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L := by
              intro hc
              exact h ((QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat_lt_neg_one_iff n L hL _).mpr hc)
            omega
  have qcb_step_search_ledger : ∀ (remaining start : ℕ) (lower span : ℝ) (op : QuantumBlockEncoding.StoredGivens.Op), (QuantumBlockEncoding.HermiteBinaryCutoff.search remaining start lower span).cost op = 2 * remaining * QuantumBlockEncoding.StoredGivens.tick .field op + (remaining + 1) * QuantumBlockEncoding.StoredGivens.tick .compare op :=
    by
      intro remaining start lower span op
      induction remaining generalizing start lower span with
      | zero =>
          simp [QuantumBlockEncoding.HermiteBinaryCutoff.search,
            QuantumBlockEncoding.HermiteBinaryCutoff.below,
            QuantumBlockEncoding.StoredGivens.charge, bind, pure,
            QuantumBlockEncoding.StoredGivens.Run.bind, QuantumBlockEncoding.StoredGivens.Run.pure]
      | succ remaining ih =>
          simp only [QuantumBlockEncoding.HermiteBinaryCutoff.search,
            QuantumBlockEncoding.StoredGivens.div, QuantumBlockEncoding.StoredGivens.add,
            QuantumBlockEncoding.HermiteBinaryCutoff.below,
            QuantumBlockEncoding.StoredGivens.charge, bind, QuantumBlockEncoding.StoredGivens.Run.bind]
          by_cases h : lower + span / 2 < -1 <;> simp [h, ih] <;> ring
  have qcb_step_producer_value : ∀ (n : ℕ) (L : ℝ) (hL : 0 < L), (QuantumBlockEncoding.HermiteBinaryCutoff.compute n L).value = QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L :=
    by
      intro n L hL
      have root_span : QuantumBlockEncoding.HermiteBoundaryInjection.gridStep n L * (2 : ℝ) ^ n = Real.pi * L := by
        simp only [QuantumBlockEncoding.HermiteBoundaryInjection.gridStep,
          QuantumBlockEncoding.gridSize, pow_succ]
        have hp : (2 : ℝ) ^ n ≠ 0 := pow_ne_zero _ (by norm_num)
        field_simp
        push_cast
        ring
      have h := qcb_step_interval_value n n 0 L hL (Nat.zero_le _) (by
        simpa using QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex_le_midpoint n L hL)
      simpa [QuantumBlockEncoding.HermiteBinaryCutoff.compute,
        QuantumBlockEncoding.StoredGivens.mul, QuantumBlockEncoding.StoredGivens.sub,
        QuantumBlockEncoding.StoredGivens.charge, bind, QuantumBlockEncoding.StoredGivens.Run.bind,
        QuantumBlockEncoding.HermiteBoundaryInjection.gridPointNat,
        QuantumBlockEncoding.HermiteBoundaryInjection.affinePoint, root_span] using h
  have qcb_step_producer_ledger : ∀ (n : ℕ) (L : ℝ) (op : QuantumBlockEncoding.StoredGivens.Op), (QuantumBlockEncoding.HermiteBinaryCutoff.compute n L).cost op = (2 * n + 2) * QuantumBlockEncoding.StoredGivens.tick .field op + (n + 1) * QuantumBlockEncoding.StoredGivens.tick .compare op :=
    by
      intro n L op
      simp [QuantumBlockEncoding.HermiteBinaryCutoff.compute,
        QuantumBlockEncoding.StoredGivens.mul, QuantumBlockEncoding.StoredGivens.sub,
        QuantumBlockEncoding.StoredGivens.charge, bind, QuantumBlockEncoding.StoredGivens.Run.bind,
        qcb_step_search_ledger]
      ring
  intro n L hL
  refine ⟨qcb_step_producer_value n L hL, ?_, ?_, ?_, ?_⟩
  · simp [qcb_step_search_ledger, QuantumBlockEncoding.StoredGivens.tick]
  · simp [qcb_step_search_ledger, QuantumBlockEncoding.StoredGivens.tick]
  · simp [qcb_step_producer_ledger, QuantumBlockEncoding.StoredGivens.tick]
  · simp [qcb_step_producer_ledger, QuantumBlockEncoding.StoredGivens.tick]

end QCBCompatPreflight.Case8.Control0

namespace QCBCompatPreflight.Case8.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ (n : ℕ) (L : ℝ) (hL : 0 < L), ((QuantumBlockEncoding.HermiteBinaryCutoff.compute n L).value = QuantumBlockEncoding.HermiteBoundaryInjection.cutIndex n L) ∧ ((QuantumBlockEncoding.HermiteBinaryCutoff.search n 0 (-Real.pi * L) (Real.pi * L)).cost .field = 2 * n) ∧ ((QuantumBlockEncoding.HermiteBinaryCutoff.search n 0 (-Real.pi * L) (Real.pi * L)).cost .compare = n + 1) ∧ ((QuantumBlockEncoding.HermiteBinaryCutoff.compute n L).cost .field = 2 * n + 2) ∧ ((QuantumBlockEncoding.HermiteBinaryCutoff.compute n L).cost .compare = n + 1) :=
by
  intro n L hL
  refine ⟨QuantumBlockEncoding.HermiteBinaryCutoff.compute_value n L hL, ?_, ?_,
    QuantumBlockEncoding.HermiteBinaryCutoff.compute_field_operations n L,
    QuantumBlockEncoding.HermiteBinaryCutoff.compute_comparisons n L⟩
  · simp [QuantumBlockEncoding.HermiteBinaryCutoff.search_cost,
      QuantumBlockEncoding.StoredGivens.tick]
  · simp [QuantumBlockEncoding.HermiteBinaryCutoff.search_cost,
      QuantumBlockEncoding.StoredGivens.tick]

end QCBCompatPreflight.Case8.Control1

namespace QCBCompatPreflight.Case9.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_be110_same_selector_inverse : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} (permutation : selector → system ≃ system), ((∀ index : QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system, (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation) index = (index.1, (index.2.1, permutation index.2.1 index.2.2)) ∧ (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation).symm index = (index.1, (index.2.1, (permutation index.2.1).symm index.2.2))) ∧ (∀ index : QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system, (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation) (index.1, (index.2.1, (permutation index.2.1).symm index.2.2)) = index ∧ (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation).symm (index.1, (index.2.1, permutation index.2.1 index.2.2)) = index)) :=
by
  intro coefficient selector system permutation
  constructor
  · intro index
    constructor <;> rfl
  · intro index
    constructor <;> simp [QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv]

set_option maxHeartbeats 400000 in
theorem qcb_step_be110_basis_unitary : ∀ {ι : Type u} [fi : Fintype ι] [di : DecidableEq ι] (equiv : ι ≃ ι), QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix equiv ∈ Matrix.unitaryGroup ι ℂ :=
by
  intro ι fi di equiv
  rw [Matrix.mem_unitaryGroup_iff']
  ext row column
  by_cases equal : row = column
  · subst column
    simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Matrix.mul_apply]
  · have reverse_ne : column ≠ row := Ne.symm equal
    simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Matrix.mul_apply, equal, reverse_ne]

set_option maxHeartbeats 400000 in
theorem qcb_step_be110_root : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (permutation : selector → system ≃ system), ((∀ index : QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system, (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation) index = (index.1, (index.2.1, permutation index.2.1 index.2.2)) ∧ (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation).symm index = (index.1, (index.2.1, (permutation index.2.1).symm index.2.2))) ∧ (∀ index : QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system, (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation) (index.1, (index.2.1, (permutation index.2.1).symm index.2.2)) = index ∧ (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation).symm (index.1, (index.2.1, permutation index.2.1 index.2.2)) = index)) ∧ (@QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dt permutation) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
by
  intro coefficient selector system fc dc fs ds ft dt permutation
  constructor
  · exact @qcb_step_be110_same_selector_inverse coefficient selector system permutation
  · unfold QuantumBlockEncoding.Robin.ComplexLCU.selectLift
    exact qcb_step_be110_basis_unitary _

end QCBCompatPreflight.Case9.DAG

namespace QCBCompatPreflight.Case9.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (permutation : selector → system ≃ system), ((∀ index : QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system, (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation) index = (index.1, (index.2.1, permutation index.2.1 index.2.2)) ∧ (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation).symm index = (index.1, (index.2.1, (permutation index.2.1).symm index.2.2))) ∧ (∀ index : QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system, (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation) (index.1, (index.2.1, (permutation index.2.1).symm index.2.2)) = index ∧ (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation).symm (index.1, (index.2.1, permutation index.2.1 index.2.2)) = index)) ∧ (@QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dt permutation) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
by
  intro coefficient selector system fc dc fs ds ft dt permutation
  constructor
  · constructor
    · intro index
      constructor <;> rfl
    · intro index
      constructor <;> simp [QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv]
  · unfold QuantumBlockEncoding.Robin.ComplexLCU.selectLift
    rw [Matrix.mem_unitaryGroup_iff']
    ext row column
    by_cases equal : row = column
    · subst column
      simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Matrix.mul_apply]
    · have reverse_ne : column ≠ row := Ne.symm equal
      simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Matrix.mul_apply, equal, reverse_ne]

end QCBCompatPreflight.Case9.Control0

namespace QCBCompatPreflight.Case9.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ {coefficient : Type u} {selector : Type v} {system : Type w} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [ft : Fintype system] [dt : DecidableEq system] (permutation : selector → system ≃ system), ((∀ index : QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system, (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation) index = (index.1, (index.2.1, permutation index.2.1 index.2.2)) ∧ (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation).symm index = (index.1, (index.2.1, (permutation index.2.1).symm index.2.2))) ∧ (∀ index : QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system, (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation) (index.1, (index.2.1, (permutation index.2.1).symm index.2.2)) = index ∧ (@QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv coefficient selector system permutation).symm (index.1, (index.2.1, permutation index.2.1 index.2.2)) = index)) ∧ (@QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dt permutation) ∈ Matrix.unitaryGroup (QuantumBlockEncoding.Robin.ComplexLCU.LCUIndex coefficient selector system) ℂ :=
by
  intro coefficient selector system fc dc fs ds ft dt permutation
  constructor
  · constructor
    · intro index
      constructor <;> rfl
    · intro index
      constructor <;> simp [QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv]
  · exact @QuantumBlockEncoding.Robin.ComplexLCU.selectLift_unitary coefficient selector system fc dc fs ds ft dt permutation

end QCBCompatPreflight.Case9.Control1

namespace QCBCompatPreflight.Case10.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_be111_surviving_index : ∀ {ι : Type u} {κ : Type v} [fi : Fintype ι] [di : DecidableEq ι] (equiv : ι ≃ ι) (operator : Matrix ι κ ℂ) (row : ι) (column : κ), (∑ k : ι, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix equiv row k * operator k column) = operator (equiv.symm row) column :=
by
  intro ι κ fi di equiv operator row column
  classical
  rw [Finset.sum_eq_single (equiv.symm row)]
  · simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix]
  · intro candidate _ candidate_ne
    have miss : row ≠ equiv candidate := by
      intro hit
      apply candidate_ne
      apply equiv.injective
      calc
        equiv candidate = row := hit.symm
        _ = equiv (equiv.symm row) := (equiv.apply_symm_apply row).symm
    simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, miss]
  · simp

set_option maxHeartbeats 400000 in
theorem qcb_step_be111_root : ∀ {ι : Type u} [fi : Fintype ι] [di : DecidableEq ι] (first second : ι ≃ ι), (∀ (operator : Matrix ι ι ℂ) (row column : ι), (∑ k : ι, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second row k * operator k column) = operator (second.symm row) column) ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second * QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix first = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (first.trans second)) ∧ (∀ state : ι → ℂ, Matrix.mulVec (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (first.trans second)) state = Matrix.mulVec (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second) (Matrix.mulVec (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix first) state)) :=
by
  intro ι fi di first second
  have collapse : ∀ (operator : Matrix ι ι ℂ) (row column : ι),
      (∑ k : ι, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second row k * operator k column) =
        operator (second.symm row) column :=
    fun operator row column => qcb_step_be111_surviving_index second operator row column
  have composition : QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second * QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix first =
      QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (first.trans second) := by
    ext row column
    rw [Matrix.mul_apply, collapse]
    simp only [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Equiv.trans_apply]
    by_cases hit : second.symm row = first column
    · have forward : row = second (first column) := by
        rw [← hit]
        exact (second.apply_symm_apply row).symm
      simp [hit, forward]
    · have miss : row ≠ second (first column) := by
        intro forward
        apply hit
        rw [forward, second.symm_apply_apply]
      simp [hit, miss]
  refine ⟨collapse, composition, ?_⟩
  intro state
  rw [← composition]
  exact (Matrix.mulVec_mulVec state (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second)
    (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix first)).symm

end QCBCompatPreflight.Case10.DAG

namespace QCBCompatPreflight.Case10.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ {ι : Type u} [fi : Fintype ι] [di : DecidableEq ι] (first second : ι ≃ ι), (∀ (operator : Matrix ι ι ℂ) (row column : ι), (∑ k : ι, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second row k * operator k column) = operator (second.symm row) column) ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second * QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix first = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (first.trans second)) ∧ (∀ state : ι → ℂ, Matrix.mulVec (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (first.trans second)) state = Matrix.mulVec (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second) (Matrix.mulVec (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix first) state)) :=
by
  intro ι fi di first second
  have collapse : ∀ (operator : Matrix ι ι ℂ) (row column : ι),
      (∑ k : ι, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second row k * operator k column) =
        operator (second.symm row) column :=
    by
      intro operator row column
      classical
      rw [Finset.sum_eq_single (second.symm row)]
      · simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix]
      · intro candidate _ candidate_ne
        have miss : row ≠ second candidate := by
          intro hit
          apply candidate_ne
          apply second.injective
          calc
            second candidate = row := hit.symm
            _ = second (second.symm row) := (second.apply_symm_apply row).symm
        simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, miss]
      · simp
  have composition : QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second * QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix first =
      QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (first.trans second) := by
    ext row column
    rw [Matrix.mul_apply, collapse]
    simp only [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Equiv.trans_apply]
    by_cases hit : second.symm row = first column
    · have forward : row = second (first column) := by
        rw [← hit]
        exact (second.apply_symm_apply row).symm
      simp [hit, forward]
    · have miss : row ≠ second (first column) := by
        intro forward
        apply hit
        rw [forward, second.symm_apply_apply]
      simp [hit, miss]
  refine ⟨collapse, composition, ?_⟩
  intro state
  rw [← composition]
  exact (Matrix.mulVec_mulVec state (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second)
    (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix first)).symm

end QCBCompatPreflight.Case10.Control0

namespace QCBCompatPreflight.Case10.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ {ι : Type u} [fi : Fintype ι] [di : DecidableEq ι] (first second : ι ≃ ι), (∀ (operator : Matrix ι ι ℂ) (row column : ι), (∑ k : ι, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second row k * operator k column) = operator (second.symm row) column) ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second * QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix first = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (first.trans second)) ∧ (∀ state : ι → ℂ, Matrix.mulVec (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (first.trans second)) state = Matrix.mulVec (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second) (Matrix.mulVec (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix first) state)) :=
by
  intro ι fi di first second
  have collapse : ∀ (operator : Matrix ι ι ℂ) (row column : ι),
      (∑ k : ι, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second row k * operator k column) =
        operator (second.symm row) column :=
    by
      intro operator row column
      rw [← Matrix.mul_apply]
      exact QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul_apply second operator row column
  have composition : QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second * QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix first =
      QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (first.trans second) :=
    QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul first second
  refine ⟨collapse, composition, ?_⟩
  intro state
  rw [← composition]
  exact (Matrix.mulVec_mulVec state (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix second)
    (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix first)).symm

end QCBCompatPreflight.Case10.Control1

namespace QCBCompatPreflight.Case11.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_jet104_jet_iff : ∀ (p q : Polynomial ℝ) (a : ℝ) (k : ℕ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval a = (Polynomial.derivative^[j] q).eval a) ↔ (Polynomial.X - Polynomial.C a) ^ (k + 1) ∣ p - q :=
by
  intro p q a k
  constructor
  · intro h
    have ht : Polynomial.X ^ (k + 1) ∣ Polynomial.taylor a (p - q) := by
      apply Polynomial.X_pow_dvd_iff.mpr
      intro j hj
      have he : (j.factorial : ℝ) * (Polynomial.taylor a (p - q)).coeff j = 0 := by
        rw [← QuantumBlockEncoding.HermitePolynomial.eval_iterate_derivative]
        simp only [Polynomial.iterate_derivative_sub, Polynomial.eval_sub,
          h j (by omega), sub_self]
      exact (mul_eq_zero.mp he).resolve_left (by exact_mod_cast Nat.factorial_ne_zero j)
    have hm := map_dvd (Polynomial.taylorAlgHom (-a)) ht
    simpa [Polynomial.taylor_taylor, ← sub_eq_add_neg] using hm
  · intro h j hj
    exact QuantumBlockEncoding.HermitePolynomial.jet_eq_of_pow_dvd_sub p q a k j hj h

set_option maxHeartbeats 400000 in
theorem qcb_step_jet104_coprime : ∀ (k : ℕ), IsCoprime (QuantumBlockEncoding.HermitePolynomial.leftModulus k) (QuantumBlockEncoding.HermitePolynomial.rightModulus k) :=
by
  intro k
  unfold QuantumBlockEncoding.HermitePolynomial.leftModulus
    QuantumBlockEncoding.HermitePolynomial.rightModulus
  apply IsCoprime.pow
  exact Polynomial.isCoprime_X_sub_C_of_isUnit_sub (by norm_num)

set_option maxHeartbeats 400000 in
theorem qcb_step_jet104_degree : ∀ (k : ℕ), ((QuantumBlockEncoding.HermitePolynomial.leftModulus k) * (QuantumBlockEncoding.HermitePolynomial.rightModulus k)).natDegree = 2 * k + 2 :=
by
  intro k
  unfold QuantumBlockEncoding.HermitePolynomial.leftModulus
    QuantumBlockEncoding.HermitePolynomial.rightModulus
  rw [Polynomial.natDegree_mul (pow_ne_zero _ (Polynomial.X_sub_C_ne_zero _))
    (pow_ne_zero _ (Polynomial.X_sub_C_ne_zero _))]
  simp only [Polynomial.natDegree_pow, Polynomial.natDegree_X_sub_C, mul_one]
  omega

set_option maxHeartbeats 400000 in
theorem qcb_step_jet104_left : ∀ (k : ℕ) (p q : Polynomial ℝ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval (-1) = (Polynomial.derivative^[j] q).eval (-1)) → QuantumBlockEncoding.HermitePolynomial.leftModulus k ∣ p - q :=
by
  intro k p q h
  exact (qcb_step_jet104_jet_iff p q (-1) k).mp h

set_option maxHeartbeats 400000 in
theorem qcb_step_jet104_right : ∀ (k : ℕ) (p q : Polynomial ℝ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval 0 = (Polynomial.derivative^[j] q).eval 0) → QuantumBlockEncoding.HermitePolynomial.rightModulus k ∣ p - q :=
by
  intro k p q h
  exact (qcb_step_jet104_jet_iff p q 0 k).mp h

set_option maxHeartbeats 400000 in
theorem qcb_step_jet104_annihilate : ∀ (k : ℕ) (d : Polynomial ℝ), d.natDegree ≤ 2 * k + 1 → (QuantumBlockEncoding.HermitePolynomial.leftModulus k) * (QuantumBlockEncoding.HermitePolynomial.rightModulus k) ∣ d → d = 0 :=
by
  intro k d hb hdiv
  by_contra hne
  have hd := Polynomial.natDegree_le_of_dvd hdiv hne
  rw [qcb_step_jet104_degree k] at hd
  omega

set_option maxHeartbeats 400000 in
theorem qcb_step_jet104_product : ∀ (k : ℕ) (p q : Polynomial ℝ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval (-1) = (Polynomial.derivative^[j] q).eval (-1)) → (∀ j ≤ k, (Polynomial.derivative^[j] p).eval 0 = (Polynomial.derivative^[j] q).eval 0) → (QuantumBlockEncoding.HermitePolynomial.leftModulus k) * (QuantumBlockEncoding.HermitePolynomial.rightModulus k) ∣ p - q :=
by
  intro k p q hl hr
  exact (qcb_step_jet104_coprime k).mul_dvd
    (qcb_step_jet104_left k p q hl) (qcb_step_jet104_right k p q hr)

set_option maxHeartbeats 400000 in
theorem qcb_step_jet104_root : ∀ (k : ℕ) (p q : Polynomial ℝ), p.natDegree ≤ 2 * k + 1 → q.natDegree ≤ 2 * k + 1 → (∀ j ≤ k, (Polynomial.derivative^[j] p).eval (-1) = (Polynomial.derivative^[j] q).eval (-1)) → (∀ j ≤ k, (Polynomial.derivative^[j] p).eval 0 = (Polynomial.derivative^[j] q).eval 0) → p = q :=
by
  intro k p q hp hq hl hr
  apply sub_eq_zero.mp
  exact qcb_step_jet104_annihilate k (p - q)
    ((Polynomial.natDegree_sub_le p q).trans (max_le hp hq))
    (qcb_step_jet104_product k p q hl hr)

end QCBCompatPreflight.Case11.DAG

namespace QCBCompatPreflight.Case11.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ (k : ℕ) (p q : Polynomial ℝ), p.natDegree ≤ 2 * k + 1 → q.natDegree ≤ 2 * k + 1 → (∀ j ≤ k, (Polynomial.derivative^[j] p).eval (-1) = (Polynomial.derivative^[j] q).eval (-1)) → (∀ j ≤ k, (Polynomial.derivative^[j] p).eval 0 = (Polynomial.derivative^[j] q).eval 0) → p = q :=
by
  have qcb_step_jet104_jet_iff : ∀ (p q : Polynomial ℝ) (a : ℝ) (k : ℕ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval a = (Polynomial.derivative^[j] q).eval a) ↔ (Polynomial.X - Polynomial.C a) ^ (k + 1) ∣ p - q :=
    by
      intro p q a k
      constructor
      · intro h
        have ht : Polynomial.X ^ (k + 1) ∣ Polynomial.taylor a (p - q) := by
          apply Polynomial.X_pow_dvd_iff.mpr
          intro j hj
          have he : (j.factorial : ℝ) * (Polynomial.taylor a (p - q)).coeff j = 0 := by
            rw [← QuantumBlockEncoding.HermitePolynomial.eval_iterate_derivative]
            simp only [Polynomial.iterate_derivative_sub, Polynomial.eval_sub,
              h j (by omega), sub_self]
          exact (mul_eq_zero.mp he).resolve_left (by exact_mod_cast Nat.factorial_ne_zero j)
        have hm := map_dvd (Polynomial.taylorAlgHom (-a)) ht
        simpa [Polynomial.taylor_taylor, ← sub_eq_add_neg] using hm
      · intro h j hj
        exact QuantumBlockEncoding.HermitePolynomial.jet_eq_of_pow_dvd_sub p q a k j hj h
  have qcb_step_jet104_left : ∀ (k : ℕ) (p q : Polynomial ℝ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval (-1) = (Polynomial.derivative^[j] q).eval (-1)) → QuantumBlockEncoding.HermitePolynomial.leftModulus k ∣ p - q :=
    by
      intro k p q h
      exact (qcb_step_jet104_jet_iff p q (-1) k).mp h
  have qcb_step_jet104_right : ∀ (k : ℕ) (p q : Polynomial ℝ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval 0 = (Polynomial.derivative^[j] q).eval 0) → QuantumBlockEncoding.HermitePolynomial.rightModulus k ∣ p - q :=
    by
      intro k p q h
      exact (qcb_step_jet104_jet_iff p q 0 k).mp h
  have qcb_step_jet104_coprime : ∀ (k : ℕ), IsCoprime (QuantumBlockEncoding.HermitePolynomial.leftModulus k) (QuantumBlockEncoding.HermitePolynomial.rightModulus k) :=
    by
      intro k
      unfold QuantumBlockEncoding.HermitePolynomial.leftModulus
        QuantumBlockEncoding.HermitePolynomial.rightModulus
      apply IsCoprime.pow
      exact Polynomial.isCoprime_X_sub_C_of_isUnit_sub (by norm_num)
  have qcb_step_jet104_product : ∀ (k : ℕ) (p q : Polynomial ℝ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval (-1) = (Polynomial.derivative^[j] q).eval (-1)) → (∀ j ≤ k, (Polynomial.derivative^[j] p).eval 0 = (Polynomial.derivative^[j] q).eval 0) → (QuantumBlockEncoding.HermitePolynomial.leftModulus k) * (QuantumBlockEncoding.HermitePolynomial.rightModulus k) ∣ p - q :=
    by
      intro k p q hl hr
      exact (qcb_step_jet104_coprime k).mul_dvd
        (qcb_step_jet104_left k p q hl) (qcb_step_jet104_right k p q hr)
  have qcb_step_jet104_degree : ∀ (k : ℕ), ((QuantumBlockEncoding.HermitePolynomial.leftModulus k) * (QuantumBlockEncoding.HermitePolynomial.rightModulus k)).natDegree = 2 * k + 2 :=
    by
      intro k
      unfold QuantumBlockEncoding.HermitePolynomial.leftModulus
        QuantumBlockEncoding.HermitePolynomial.rightModulus
      rw [Polynomial.natDegree_mul (pow_ne_zero _ (Polynomial.X_sub_C_ne_zero _))
        (pow_ne_zero _ (Polynomial.X_sub_C_ne_zero _))]
      simp only [Polynomial.natDegree_pow, Polynomial.natDegree_X_sub_C, mul_one]
      omega
  have qcb_step_jet104_annihilate : ∀ (k : ℕ) (d : Polynomial ℝ), d.natDegree ≤ 2 * k + 1 → (QuantumBlockEncoding.HermitePolynomial.leftModulus k) * (QuantumBlockEncoding.HermitePolynomial.rightModulus k) ∣ d → d = 0 :=
    by
      intro k d hb hdiv
      by_contra hne
      have hd := Polynomial.natDegree_le_of_dvd hdiv hne
      rw [qcb_step_jet104_degree k] at hd
      omega
  intro k p q hp hq hl hr
  apply sub_eq_zero.mp
  exact qcb_step_jet104_annihilate k (p - q)
    ((Polynomial.natDegree_sub_le p q).trans (max_le hp hq))
    (qcb_step_jet104_product k p q hl hr)

end QCBCompatPreflight.Case11.Control0

namespace QCBCompatPreflight.Case11.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ (k : ℕ) (p q : Polynomial ℝ), p.natDegree ≤ 2 * k + 1 → q.natDegree ≤ 2 * k + 1 → (∀ j ≤ k, (Polynomial.derivative^[j] p).eval (-1) = (Polynomial.derivative^[j] q).eval (-1)) → (∀ j ≤ k, (Polynomial.derivative^[j] p).eval 0 = (Polynomial.derivative^[j] q).eval 0) → p = q :=
by
  have qcb_step_jet104_jet_iff : ∀ (p q : Polynomial ℝ) (a : ℝ) (k : ℕ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval a = (Polynomial.derivative^[j] q).eval a) ↔ (Polynomial.X - Polynomial.C a) ^ (k + 1) ∣ p - q :=
    by
      intro p q a k
      constructor
      · exact QuantumBlockEncoding.HermitePolynomial.pow_dvd_sub_of_jet_eq p q a k
      · intro h j hj
        exact QuantumBlockEncoding.HermitePolynomial.jet_eq_of_pow_dvd_sub p q a k j hj h
  have qcb_step_jet104_left : ∀ (k : ℕ) (p q : Polynomial ℝ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval (-1) = (Polynomial.derivative^[j] q).eval (-1)) → QuantumBlockEncoding.HermitePolynomial.leftModulus k ∣ p - q :=
    by
      intro k p q h
      exact (qcb_step_jet104_jet_iff p q (-1) k).mp h
  have qcb_step_jet104_right : ∀ (k : ℕ) (p q : Polynomial ℝ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval 0 = (Polynomial.derivative^[j] q).eval 0) → QuantumBlockEncoding.HermitePolynomial.rightModulus k ∣ p - q :=
    by
      intro k p q h
      exact (qcb_step_jet104_jet_iff p q 0 k).mp h
  have qcb_step_jet104_coprime : ∀ (k : ℕ), IsCoprime (QuantumBlockEncoding.HermitePolynomial.leftModulus k) (QuantumBlockEncoding.HermitePolynomial.rightModulus k) :=
    by
      exact QuantumBlockEncoding.HermitePolynomial.endpointModuli_coprime
  have qcb_step_jet104_product : ∀ (k : ℕ) (p q : Polynomial ℝ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval (-1) = (Polynomial.derivative^[j] q).eval (-1)) → (∀ j ≤ k, (Polynomial.derivative^[j] p).eval 0 = (Polynomial.derivative^[j] q).eval 0) → (QuantumBlockEncoding.HermitePolynomial.leftModulus k) * (QuantumBlockEncoding.HermitePolynomial.rightModulus k) ∣ p - q :=
    by
      intro k p q hl hr
      exact (qcb_step_jet104_coprime k).mul_dvd
        (qcb_step_jet104_left k p q hl) (qcb_step_jet104_right k p q hr)
  have qcb_step_jet104_degree : ∀ (k : ℕ), ((QuantumBlockEncoding.HermitePolynomial.leftModulus k) * (QuantumBlockEncoding.HermitePolynomial.rightModulus k)).natDegree = 2 * k + 2 :=
    by
      intro k
      unfold QuantumBlockEncoding.HermitePolynomial.leftModulus
        QuantumBlockEncoding.HermitePolynomial.rightModulus
      rw [Polynomial.natDegree_mul (pow_ne_zero _ (Polynomial.X_sub_C_ne_zero _))
        (pow_ne_zero _ (Polynomial.X_sub_C_ne_zero _))]
      simp only [Polynomial.natDegree_pow, Polynomial.natDegree_X_sub_C, mul_one]
      omega
  have qcb_step_jet104_annihilate : ∀ (k : ℕ) (d : Polynomial ℝ), d.natDegree ≤ 2 * k + 1 → (QuantumBlockEncoding.HermitePolynomial.leftModulus k) * (QuantumBlockEncoding.HermitePolynomial.rightModulus k) ∣ d → d = 0 :=
    by
      intro k d hb hdiv
      by_contra hne
      have hd := Polynomial.natDegree_le_of_dvd hdiv hne
      rw [qcb_step_jet104_degree k] at hd
      omega
  intro k p q hp hq hl hr
  apply sub_eq_zero.mp
  exact qcb_step_jet104_annihilate k (p - q)
    ((Polynomial.natDegree_sub_le p q).trans (max_le hp hq))
    (qcb_step_jet104_product k p q hl hr)

end QCBCompatPreflight.Case11.Control1

namespace QCBCompatPreflight.Case12.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_jet101_coefficient : ∀ (a : ℝ) (k j : ℕ) (v : ℕ → ℝ), j ≤ k → (Polynomial.taylor a (QuantumBlockEncoding.HermitePolynomial.jetPolynomial a k v)).coeff j = v j / (j.factorial : ℝ) :=
by
  intro a k j v hj
  simp only [QuantumBlockEncoding.HermitePolynomial.jetPolynomial,
    Polynomial.taylor_taylor, add_neg_cancel, Polynomial.taylor_zero]
  rw [Polynomial.finset_sum_coeff]
  simp only [Polynomial.coeff_monomial]
  rw [Finset.sum_eq_single j]
  · simp only [ite_true]
  · intro b hb hbj
    simp [hbj]
  · simp [Finset.mem_range, Nat.lt_succ_of_le hj]

set_option maxHeartbeats 400000 in
theorem qcb_step_jet101_degree : ∀ (a : ℝ) (k : ℕ) (v : ℕ → ℝ), (QuantumBlockEncoding.HermitePolynomial.jetPolynomial a k v).natDegree ≤ k :=
by
  intro a k v
  unfold QuantumBlockEncoding.HermitePolynomial.jetPolynomial
  rw [Polynomial.natDegree_taylor]
  apply Polynomial.natDegree_sum_le_of_forall_le
  intro j hj
  exact (Polynomial.natDegree_monomial_le _).trans
    (Nat.le_of_lt_succ (Finset.mem_range.mp hj))

set_option maxHeartbeats 400000 in
theorem qcb_step_jet101_realize : ∀ (a : ℝ) (k j : ℕ) (v : ℕ → ℝ), j ≤ k → (Polynomial.derivative^[j] (QuantumBlockEncoding.HermitePolynomial.jetPolynomial a k v)).eval a = v j :=
by
  intro a k j v hj
  rw [QuantumBlockEncoding.HermitePolynomial.eval_iterate_derivative,
    qcb_step_jet101_coefficient a k j v hj]
  field_simp

set_option maxHeartbeats 400000 in
theorem qcb_step_jet101_root : ∀ (a : ℝ) (k : ℕ) (v : ℕ → ℝ), (QuantumBlockEncoding.HermitePolynomial.jetPolynomial a k v).natDegree ≤ k ∧ ∀ j ≤ k, (Polynomial.derivative^[j] (QuantumBlockEncoding.HermitePolynomial.jetPolynomial a k v)).eval a = v j :=
by
  intro a k v
  exact ⟨qcb_step_jet101_degree a k v,
    fun j hj => qcb_step_jet101_realize a k j v hj⟩

end QCBCompatPreflight.Case12.DAG

namespace QCBCompatPreflight.Case12.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ (a : ℝ) (k : ℕ) (v : ℕ → ℝ), (QuantumBlockEncoding.HermitePolynomial.jetPolynomial a k v).natDegree ≤ k ∧ ∀ j ≤ k, (Polynomial.derivative^[j] (QuantumBlockEncoding.HermitePolynomial.jetPolynomial a k v)).eval a = v j :=
by
  have qcb_step_jet101_coefficient : ∀ (a : ℝ) (k j : ℕ) (v : ℕ → ℝ), j ≤ k → (Polynomial.taylor a (QuantumBlockEncoding.HermitePolynomial.jetPolynomial a k v)).coeff j = v j / (j.factorial : ℝ) :=
    by
      intro a k j v hj
      simp only [QuantumBlockEncoding.HermitePolynomial.jetPolynomial,
        Polynomial.taylor_taylor, add_neg_cancel, Polynomial.taylor_zero]
      rw [Polynomial.finset_sum_coeff]
      simp only [Polynomial.coeff_monomial]
      rw [Finset.sum_eq_single j]
      · simp only [ite_true]
      · intro b hb hbj
        simp [hbj]
      · simp [Finset.mem_range, Nat.lt_succ_of_le hj]
  have qcb_step_jet101_degree : ∀ (a : ℝ) (k : ℕ) (v : ℕ → ℝ), (QuantumBlockEncoding.HermitePolynomial.jetPolynomial a k v).natDegree ≤ k :=
    by
      intro a k v
      unfold QuantumBlockEncoding.HermitePolynomial.jetPolynomial
      rw [Polynomial.natDegree_taylor]
      apply Polynomial.natDegree_sum_le_of_forall_le
      intro j hj
      exact (Polynomial.natDegree_monomial_le _).trans
        (Nat.le_of_lt_succ (Finset.mem_range.mp hj))
  have qcb_step_jet101_realize : ∀ (a : ℝ) (k j : ℕ) (v : ℕ → ℝ), j ≤ k → (Polynomial.derivative^[j] (QuantumBlockEncoding.HermitePolynomial.jetPolynomial a k v)).eval a = v j :=
    by
      intro a k j v hj
      rw [QuantumBlockEncoding.HermitePolynomial.eval_iterate_derivative,
        qcb_step_jet101_coefficient a k j v hj]
      field_simp
  intro a k v
  exact ⟨qcb_step_jet101_degree a k v,
    fun j hj => qcb_step_jet101_realize a k j v hj⟩

end QCBCompatPreflight.Case12.Control0

namespace QCBCompatPreflight.Case12.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ (a : ℝ) (k : ℕ) (v : ℕ → ℝ), (QuantumBlockEncoding.HermitePolynomial.jetPolynomial a k v).natDegree ≤ k ∧ ∀ j ≤ k, (Polynomial.derivative^[j] (QuantumBlockEncoding.HermitePolynomial.jetPolynomial a k v)).eval a = v j :=
by
  intro a k v
  refine ⟨?_, ?_⟩
  · unfold QuantumBlockEncoding.HermitePolynomial.jetPolynomial
    rw [Polynomial.natDegree_taylor]
    apply Polynomial.natDegree_sum_le_of_forall_le
    intro j hj
    exact (Polynomial.natDegree_monomial_le _).trans
      (Nat.le_of_lt_succ (Finset.mem_range.mp hj))
  · intro j hj
    exact QuantumBlockEncoding.HermitePolynomial.jetPolynomial_jet a k j v hj

end QCBCompatPreflight.Case12.Control1

namespace QCBCompatPreflight.Case13.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_be102_clean : ∀ (state : QuantumBlockEncoding.PrimitiveBasis 7), state 6 = 0 → QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state) 0 1 2 = ⟨((QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 (QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 0 1 2)).val + (QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 3 4 5).val) % 8, Nat.mod_lt _ (by decide)⟩ ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state) 3 4 5 = QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 3 4 5 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 6 = 0 :=
by
  set_option maxRecDepth 10000 in
    decide

set_option maxHeartbeats 400000 in
theorem qcb_step_be102_preservation : ∀ (state : QuantumBlockEncoding.PrimitiveBasis 7), QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 3 = state 3 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 4 = state 4 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 5 = state 5 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 6 = state 6 :=
by
  intro state
  have repr : state = ![state 0, state 1, state 2, state 3, state 4, state 5, state 6] := by
    funext wire
    fin_cases wire <;> simp
  rw [repr]
  generalize state 0 = b0
  generalize state 1 = b1
  generalize state 2 = b2
  generalize state 3 = b3
  generalize state 4 = b4
  generalize state 5 = b5
  generalize state 6 = b6
  fin_cases b0 <;> fin_cases b1 <;> fin_cases b2 <;> fin_cases b3 <;> fin_cases b4 <;> fin_cases b5 <;> fin_cases b6 <;> decide

set_option maxHeartbeats 400000 in
theorem qcb_step_be102_dirty : QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv ![1, 1, 0, 0, 0, 0, 1] = ![0, 0, 0, 0, 0, 0, 1] ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv ![1, 0, 0, 0, 0, 0, 1] = ![0, 1, 1, 0, 0, 0, 1] ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 3 = 0 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 1 = 2 :=
by
  decide

set_option maxHeartbeats 400000 in
theorem qcb_step_be102_root : (∀ (state : QuantumBlockEncoding.PrimitiveBasis 7), state 6 = 0 → QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state) 0 1 2 = ⟨((QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 (QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 0 1 2)).val + (QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 3 4 5).val) % 8, Nat.mod_lt _ (by decide)⟩ ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state) 3 4 5 = QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 3 4 5 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 6 = 0) ∧ (∀ (state : QuantumBlockEncoding.PrimitiveBasis 7), QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 3 = state 3 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 4 = state 4 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 5 = state 5 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 6 = state 6) ∧ (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv ![1, 1, 0, 0, 0, 0, 1] = ![0, 0, 0, 0, 0, 0, 1] ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv ![1, 0, 0, 0, 0, 0, 1] = ![0, 1, 1, 0, 0, 0, 1] ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 3 = 0 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 1 = 2) :=
by
  exact ⟨qcb_step_be102_clean, qcb_step_be102_preservation, qcb_step_be102_dirty⟩

end QCBCompatPreflight.Case13.DAG

namespace QCBCompatPreflight.Case13.Control0
set_option maxHeartbeats 400000 in
theorem root : (∀ (state : QuantumBlockEncoding.PrimitiveBasis 7), state 6 = 0 → QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state) 0 1 2 = ⟨((QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 (QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 0 1 2)).val + (QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 3 4 5).val) % 8, Nat.mod_lt _ (by decide)⟩ ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state) 3 4 5 = QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 3 4 5 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 6 = 0) ∧ (∀ (state : QuantumBlockEncoding.PrimitiveBasis 7), QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 3 = state 3 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 4 = state 4 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 5 = state 5 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 6 = state 6) ∧ (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv ![1, 1, 0, 0, 0, 0, 1] = ![0, 0, 0, 0, 0, 0, 1] ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv ![1, 0, 0, 0, 0, 0, 1] = ![0, 1, 1, 0, 0, 0, 1] ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 3 = 0 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 1 = 2) :=
by
  have qcb_step_be102_clean : ∀ (state : QuantumBlockEncoding.PrimitiveBasis 7), state 6 = 0 → QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state) 0 1 2 = ⟨((QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 (QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 0 1 2)).val + (QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 3 4 5).val) % 8, Nat.mod_lt _ (by decide)⟩ ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state) 3 4 5 = QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 3 4 5 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 6 = 0 :=
    by
      set_option maxRecDepth 10000 in
        decide
  have qcb_step_be102_preservation : ∀ (state : QuantumBlockEncoding.PrimitiveBasis 7), QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 3 = state 3 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 4 = state 4 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 5 = state 5 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 6 = state 6 :=
    by
      intro state
      have repr : state = ![state 0, state 1, state 2, state 3, state 4, state 5, state 6] := by
        funext wire
        fin_cases wire <;> simp
      rw [repr]
      generalize state 0 = b0
      generalize state 1 = b1
      generalize state 2 = b2
      generalize state 3 = b3
      generalize state 4 = b4
      generalize state 5 = b5
      generalize state 6 = b6
      fin_cases b0 <;> fin_cases b1 <;> fin_cases b2 <;> fin_cases b3 <;> fin_cases b4 <;> fin_cases b5 <;> fin_cases b6 <;> decide
  have qcb_step_be102_dirty : QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv ![1, 1, 0, 0, 0, 0, 1] = ![0, 0, 0, 0, 0, 0, 1] ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv ![1, 0, 0, 0, 0, 0, 1] = ![0, 1, 1, 0, 0, 0, 1] ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 3 = 0 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 1 = 2 :=
    by
      decide
  exact ⟨qcb_step_be102_clean, qcb_step_be102_preservation, qcb_step_be102_dirty⟩

end QCBCompatPreflight.Case13.Control0

namespace QCBCompatPreflight.Case13.Control1
set_option maxHeartbeats 400000 in
theorem root : (∀ (state : QuantumBlockEncoding.PrimitiveBasis 7), state 6 = 0 → QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state) 0 1 2 = ⟨((QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 (QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 0 1 2)).val + (QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 3 4 5).val) % 8, Nat.mod_lt _ (by decide)⟩ ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state) 3 4 5 = QuantumBlockEncoding.BandedSparseAccess.primitiveWord3 state 3 4 5 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 6 = 0) ∧ (∀ (state : QuantumBlockEncoding.PrimitiveBasis 7), QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 3 = state 3 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 4 = state 4 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 5 = state 5 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv state 6 = state 6) ∧ (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv ![1, 1, 0, 0, 0, 0, 1] = ![0, 0, 0, 0, 0, 0, 1] ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv ![1, 0, 0, 0, 0, 0, 1] = ![0, 1, 1, 0, 0, 0, 1] ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 3 = 0 ∧ QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 1 = 2) :=
by
  set_option maxRecDepth 10000 in
    decide

end QCBCompatPreflight.Case13.Control1

namespace QCBCompatPreflight.Case14.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_sp110_partition : ∀ (d : ℕ) (t : ℝ), (∑ r ∈ Finset.range (d + 1), QuantumBlockEncoding.HermiteBernstein.basis d r t) = 1 :=
by
  intro d t
  exact QuantumBlockEncoding.HermiteBernstein.basis_sum d t

set_option maxHeartbeats 400000 in
theorem qcb_step_sp110_parameter : ∀ (u v : ℝ), 0 ≤ u → u < v → v ≤ 1 → (v - u) / (1 - u) ∈ Set.Icc 0 1 :=
by
  intro u v hu huv hv
  have hden : 0 < 1 - u := by linarith
  constructor
  · exact div_nonneg (by linarith) hden.le
  · exact (div_le_one hden).mpr (by linarith)

set_option maxHeartbeats 400000 in
theorem qcb_step_sp110_convex : ∀ (d : ℕ) (c : ℕ → ℝ) (t lo hi : ℝ), t ∈ Set.Icc 0 1 → (∀ r ≤ d, c r ∈ Set.Icc lo hi) → (∑ r ∈ Finset.range (d + 1), c r * QuantumBlockEncoding.HermiteBernstein.basis d r t) ∈ Set.Icc lo hi :=
by
  intro d c t lo hi ht hc
  constructor
  · calc
      lo = ∑ r ∈ Finset.range (d + 1), lo * QuantumBlockEncoding.HermiteBernstein.basis d r t := by
        rw [← Finset.mul_sum, qcb_step_sp110_partition, mul_one]
      _ ≤ _ := Finset.sum_le_sum fun r hr =>
        mul_le_mul_of_nonneg_right (hc r (by simpa using hr)).1 (QuantumBlockEncoding.HermiteBernstein.basis_nonneg d r t ht)
  · calc
      _ ≤ ∑ r ∈ Finset.range (d + 1), hi * QuantumBlockEncoding.HermiteBernstein.basis d r t :=
        Finset.sum_le_sum fun r hr =>
          mul_le_mul_of_nonneg_right (hc r (by simpa using hr)).2 (QuantumBlockEncoding.HermiteBernstein.basis_nonneg d r t ht)
      _ = hi := by rw [← Finset.mul_sum, qcb_step_sp110_partition, mul_one]

set_option maxHeartbeats 400000 in
theorem qcb_step_sp110_right : ∀ (d : ℕ) (c : ℕ → ℝ) (u lo hi : ℝ), u ∈ Set.Icc 0 1 → (∀ r ≤ d, c r ∈ Set.Icc lo hi) → ∀ i : ℕ, QuantumBlockEncoding.HermiteBernstein.rightRestriction d u c i ∈ Set.Icc lo hi :=
by
  intro d c u lo hi hu hc i
  have ht : 1 - u ∈ Set.Icc (0 : ℝ) 1 := by
    constructor <;> linarith [hu.1, hu.2]
  have hb : ∀ r ≤ d - i, c (d - r) ∈ Set.Icc lo hi := by
    intro r hr
    exact hc (d - r) (Nat.sub_le _ _)
  simpa only [QuantumBlockEncoding.HermiteBernstein.rightRestriction, QuantumBlockEncoding.HermiteBernstein.leftRestriction, QuantumBlockEncoding.HermiteBernstein.casteljau_eq_sum, zero_add] using
    qcb_step_sp110_convex (d - i) (fun r => c (d - r)) (1 - u) lo hi ht hb

set_option maxHeartbeats 400000 in
theorem qcb_step_sp110_root : ∀ (d : ℕ) (c : ℕ → ℝ) (u v lo hi : ℝ), 0 ≤ u → u < v → v ≤ 1 → (∀ r ≤ d, c r ∈ Set.Icc lo hi) → ∀ i ≤ d, QuantumBlockEncoding.HermiteBernstein.restrictCoefficients d u v c i ∈ Set.Icc lo hi :=
by
  intro d c u v lo hi hu huv hv hc i hi'
  have ht := qcb_step_sp110_parameter u v hu huv hv
  have hb : ∀ r ≤ i, QuantumBlockEncoding.HermiteBernstein.rightRestriction d u c r ∈ Set.Icc lo hi := by
    intro r hr
    exact qcb_step_sp110_right d c u lo hi ⟨hu, by linarith⟩ hc r
  simpa only [QuantumBlockEncoding.HermiteBernstein.restrictCoefficients, QuantumBlockEncoding.HermiteBernstein.leftRestriction, QuantumBlockEncoding.HermiteBernstein.casteljau_eq_sum, zero_add] using
    qcb_step_sp110_convex i (QuantumBlockEncoding.HermiteBernstein.rightRestriction d u c) ((v - u) / (1 - u)) lo hi ht hb

end QCBCompatPreflight.Case14.DAG

namespace QCBCompatPreflight.Case14.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ (d : ℕ) (c : ℕ → ℝ) (u v lo hi : ℝ), 0 ≤ u → u < v → v ≤ 1 → (∀ r ≤ d, c r ∈ Set.Icc lo hi) → ∀ i ≤ d, QuantumBlockEncoding.HermiteBernstein.restrictCoefficients d u v c i ∈ Set.Icc lo hi :=
by
  have lemma_sp110_partition : ∀ (d : ℕ) (t : ℝ), (∑ r ∈ Finset.range (d + 1), QuantumBlockEncoding.HermiteBernstein.basis d r t) = 1 := by
    intro d t
    exact QuantumBlockEncoding.HermiteBernstein.basis_sum d t
  have lemma_sp110_convex : ∀ (d : ℕ) (c : ℕ → ℝ) (t lo hi : ℝ), t ∈ Set.Icc 0 1 → (∀ r ≤ d, c r ∈ Set.Icc lo hi) → (∑ r ∈ Finset.range (d + 1), c r * QuantumBlockEncoding.HermiteBernstein.basis d r t) ∈ Set.Icc lo hi := by
    intro d c t lo hi ht hc
    constructor
    · calc
        lo = ∑ r ∈ Finset.range (d + 1), lo * QuantumBlockEncoding.HermiteBernstein.basis d r t := by
          rw [← Finset.mul_sum, lemma_sp110_partition, mul_one]
        _ ≤ _ := Finset.sum_le_sum fun r hr =>
          mul_le_mul_of_nonneg_right (hc r (by simpa using hr)).1 (QuantumBlockEncoding.HermiteBernstein.basis_nonneg d r t ht)
    · calc
        _ ≤ ∑ r ∈ Finset.range (d + 1), hi * QuantumBlockEncoding.HermiteBernstein.basis d r t :=
          Finset.sum_le_sum fun r hr =>
            mul_le_mul_of_nonneg_right (hc r (by simpa using hr)).2 (QuantumBlockEncoding.HermiteBernstein.basis_nonneg d r t ht)
        _ = hi := by rw [← Finset.mul_sum, lemma_sp110_partition, mul_one]
  have lemma_sp110_right : ∀ (d : ℕ) (c : ℕ → ℝ) (u lo hi : ℝ), u ∈ Set.Icc 0 1 → (∀ r ≤ d, c r ∈ Set.Icc lo hi) → ∀ i : ℕ, QuantumBlockEncoding.HermiteBernstein.rightRestriction d u c i ∈ Set.Icc lo hi := by
    intro d c u lo hi hu hc i
    have ht : 1 - u ∈ Set.Icc (0 : ℝ) 1 := by
      constructor <;> linarith [hu.1, hu.2]
    have hb : ∀ r ≤ d - i, c (d - r) ∈ Set.Icc lo hi := by
      intro r hr
      exact hc (d - r) (Nat.sub_le _ _)
    simpa only [QuantumBlockEncoding.HermiteBernstein.rightRestriction, QuantumBlockEncoding.HermiteBernstein.leftRestriction, QuantumBlockEncoding.HermiteBernstein.casteljau_eq_sum, zero_add] using
      lemma_sp110_convex (d - i) (fun r => c (d - r)) (1 - u) lo hi ht hb
  have lemma_sp110_parameter : ∀ (u v : ℝ), 0 ≤ u → u < v → v ≤ 1 → (v - u) / (1 - u) ∈ Set.Icc 0 1 := by
    intro u v hu huv hv
    have hden : 0 < 1 - u := by linarith
    constructor
    · exact div_nonneg (by linarith) hden.le
    · exact (div_le_one hden).mpr (by linarith)
  intro d c u v lo hi hu huv hv hc i hi'
  have ht := lemma_sp110_parameter u v hu huv hv
  have hb : ∀ r ≤ i, QuantumBlockEncoding.HermiteBernstein.rightRestriction d u c r ∈ Set.Icc lo hi := by
    intro r hr
    exact lemma_sp110_right d c u lo hi ⟨hu, by linarith⟩ hc r
  simpa only [QuantumBlockEncoding.HermiteBernstein.restrictCoefficients, QuantumBlockEncoding.HermiteBernstein.leftRestriction, QuantumBlockEncoding.HermiteBernstein.casteljau_eq_sum, zero_add] using
    lemma_sp110_convex i (QuantumBlockEncoding.HermiteBernstein.rightRestriction d u c) ((v - u) / (1 - u)) lo hi ht hb

end QCBCompatPreflight.Case14.Control0

namespace QCBCompatPreflight.Case14.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ (d : ℕ) (c : ℕ → ℝ) (u v lo hi : ℝ), 0 ≤ u → u < v → v ≤ 1 → (∀ r ≤ d, c r ∈ Set.Icc lo hi) → ∀ i ≤ d, QuantumBlockEncoding.HermiteBernstein.restrictCoefficients d u v c i ∈ Set.Icc lo hi :=
by
  intro d c u v lo hi hu huv hv hc i hi'
  exact QuantumBlockEncoding.HermiteBernstein.restrictCoefficients_bounds d c u v lo hi hu huv hv hc i hi'

end QCBCompatPreflight.Case14.Control1

namespace QCBCompatPreflight.Case15.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_be101_involutive : ∀ s : Fin 8, QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 (QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 s) = s :=
by decide

set_option maxHeartbeats 400000 in
theorem qcb_step_be101_table : List.ofFn QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 = [3,2,1,0,7,6,5,4] :=
by decide

set_option maxHeartbeats 400000 in
theorem qcb_step_be101_gate : ∀ state : QuantumBlockEncoding.PrimitiveBasis 7, (QuantumBlockEncoding.littleEndian3Value (QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) state) 0 1 2 = ((QuantumBlockEncoding.littleEndian3Value state 0 1 2) ^^^ 3) % 8) ∧ QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) (QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) state) = state :=
by
  set_option maxRecDepth 4096 in
    decide

set_option maxHeartbeats 400000 in
theorem qcb_step_be101_root : (∀ s : Fin 8, QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 (QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 s) = s) ∧ (List.ofFn QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 = [3,2,1,0,7,6,5,4]) ∧ (∀ state : QuantumBlockEncoding.PrimitiveBasis 7, (QuantumBlockEncoding.littleEndian3Value (QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) state) 0 1 2 = ((QuantumBlockEncoding.littleEndian3Value state 0 1 2) ^^^ 3) % 8) ∧ QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) (QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) state) = state) :=
by
  exact ⟨qcb_step_be101_involutive, qcb_step_be101_table, qcb_step_be101_gate⟩

end QCBCompatPreflight.Case15.DAG

namespace QCBCompatPreflight.Case15.Control0
set_option maxHeartbeats 400000 in
theorem root : (∀ s : Fin 8, QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 (QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 s) = s) ∧ (List.ofFn QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 = [3,2,1,0,7,6,5,4]) ∧ (∀ state : QuantumBlockEncoding.PrimitiveBasis 7, (QuantumBlockEncoding.littleEndian3Value (QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) state) 0 1 2 = ((QuantumBlockEncoding.littleEndian3Value state 0 1 2) ^^^ 3) % 8) ∧ QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) (QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) state) = state) :=
by
  have local_be101_involutive : ∀ s : Fin 8, QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 (QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 s) = s :=
    by decide
  have local_be101_table : List.ofFn QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 = [3,2,1,0,7,6,5,4] :=
    by decide
  have local_be101_gate : ∀ state : QuantumBlockEncoding.PrimitiveBasis 7, (QuantumBlockEncoding.littleEndian3Value (QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) state) 0 1 2 = ((QuantumBlockEncoding.littleEndian3Value state 0 1 2) ^^^ 3) % 8) ∧ QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) (QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) state) = state :=
    by
      set_option maxRecDepth 4096 in
        decide
  have local_be101_root : (∀ s : Fin 8, QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 (QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 s) = s) ∧ (List.ofFn QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 = [3,2,1,0,7,6,5,4]) ∧ (∀ state : QuantumBlockEncoding.PrimitiveBasis 7, (QuantumBlockEncoding.littleEndian3Value (QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) state) 0 1 2 = ((QuantumBlockEncoding.littleEndian3Value state 0 1 2) ^^^ 3) % 8) ∧ QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) (QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) state) = state) :=
    by
      exact ⟨local_be101_involutive, local_be101_table, local_be101_gate⟩
  exact local_be101_root

end QCBCompatPreflight.Case15.Control0

namespace QCBCompatPreflight.Case15.Control1
set_option maxHeartbeats 400000 in
theorem root : (∀ s : Fin 8, QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 (QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 s) = s) ∧ (List.ofFn QuantumBlockEncoding.BandedSparseAccess.primitiveOffset3 = [3,2,1,0,7,6,5,4]) ∧ (∀ state : QuantumBlockEncoding.PrimitiveBasis 7, (QuantumBlockEncoding.littleEndian3Value (QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) state) 0 1 2 = ((QuantumBlockEncoding.littleEndian3Value state 0 1 2) ^^^ 3) % 8) ∧ QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) (QuantumBlockEncoding.evalReversibleProgram ([.x 0, .x 1] : QuantumBlockEncoding.ReversibleProgram 7) state) = state) :=
by
  set_option maxRecDepth 4096 in
    decide

end QCBCompatPreflight.Case15.Control1

namespace QCBCompatPreflight.Case16.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_be104_compiler : ∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveProgram (QuantumBlockEncoding.compileReversibleProgram program) = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program) :=
by
  intro qubits program
  induction program with
  | nil =>
      rw [QuantumBlockEncoding.compileReversibleProgram, QuantumBlockEncoding.evalPrimitiveProgram_identity]
      ext row column
      simp [QuantumBlockEncoding.evalReversibleProgram, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Matrix.one_apply]
      rfl
  | cons gate rest ih =>
      rw [QuantumBlockEncoding.compileReversibleProgram, QuantumBlockEncoding.evalPrimitiveProgram_seq, ih,
        QuantumBlockEncoding.compileReversibleGate_eval, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul]
      rfl

set_option maxHeartbeats 400000 in
theorem qcb_step_be104_phase : QuantumBlockEncoding.ExactAngle.eval QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase = Real.pi * (45 / 8) :=
by
  norm_num [QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program, QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3ReversibleProgram,
    QuantumBlockEncoding.modularAdd3ReversibleProgram, QuantumBlockEncoding.compileReversibleProgram, QuantumBlockEncoding.compileReversibleGate,
    QuantumBlockEncoding.primitiveXProgram, QuantumBlockEncoding.primitiveCxProgram, QuantumBlockEncoding.primitiveCCXProgram, QuantumBlockEncoding.primitiveCCXMiddle,
    QuantumBlockEncoding.MonomialProgram.seq, QuantumBlockEncoding.MonomialProgram.cx, QuantumBlockEncoding.MonomialProgram.t, QuantumBlockEncoding.MonomialProgram.tdg,
    QuantumBlockEncoding.primitiveHProgram, QuantumBlockEncoding.primitiveTProgram, QuantumBlockEncoding.primitiveTdgProgram,
    QuantumBlockEncoding.PrimitiveProgram.seq, QuantumBlockEncoding.PrimitiveProgram.identity, QuantumBlockEncoding.ExactAngle.eval]
  <;> ring

set_option maxHeartbeats 400000 in
theorem qcb_step_be104_bare : ∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.compileReversibleProgram program).circuit = (QuantumBlockEncoding.evalGlobalPhase (QuantumBlockEncoding.compileReversibleProgram program).globalPhase)⁻¹ • QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program) :=
by
  intro qubits program
  have h := qcb_step_be104_compiler program
  unfold QuantumBlockEncoding.evalPrimitiveProgram at h
  have nonzero : QuantumBlockEncoding.evalGlobalPhase (QuantumBlockEncoding.compileReversibleProgram program).globalPhase ≠ 0 := by
    exact Complex.exp_ne_zero _
  rw [← h, inv_smul_smul₀ nonzero]

set_option maxHeartbeats 400000 in
theorem qcb_step_be104_nontrivial : QuantumBlockEncoding.evalGlobalPhase QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase ≠ 1 :=
by
  intro one
  have he : Complex.exp (((Real.pi * (45 / 8) : Real) : ℂ) * Complex.I) = 1 := by
    simpa only [QuantumBlockEncoding.evalGlobalPhase, qcb_step_be104_phase] using one
  obtain ⟨n, hn⟩ := Complex.exp_eq_one_iff.mp he
  have hi := congrArg Complex.im hn
  simp only [Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im, Complex.I_im,
    Complex.I_re, Complex.intCast_re, Complex.intCast_im] at hi
  norm_num at hi
  have relation : (45 / 8 : Real) = (n : Real) * 2 := by
    apply (mul_right_cancel₀ Real.pi_ne_zero)
    nlinarith [hi]
  have lower : (2 : Real) < n := by linarith
  have upper : (n : Real) < 3 := by linarith
  have low_int : (2 : Int) < n := by exact_mod_cast lower
  have up_int : n < (3 : Int) := by exact_mod_cast upper
  omega

set_option maxHeartbeats 400000 in
theorem qcb_step_be104_bare_ne : QuantumBlockEncoding.evalPrimitiveCircuit QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.circuit ≠ QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv :=
by
  intro equal
  have h := QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program_eval
  unfold QuantumBlockEncoding.evalPrimitiveProgram at h
  rw [equal] at h
  let c : QuantumBlockEncoding.PrimitiveBasis 7 := fun _ => 0
  have he := congrArg (fun m : Matrix (QuantumBlockEncoding.PrimitiveBasis 7) (QuantumBlockEncoding.PrimitiveBasis 7) ℂ => m (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv c) c) h
  have entry : QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv c) c = 1 := by
    simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix]
  simp only [Matrix.smul_apply, entry, smul_eq_mul, mul_one] at he
  exact qcb_step_be104_nontrivial he

set_option maxHeartbeats 400000 in
theorem qcb_step_be104_root : (∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveProgram (QuantumBlockEncoding.compileReversibleProgram program) = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program)) ∧ (QuantumBlockEncoding.ExactAngle.eval QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase = Real.pi * (45 / 8)) ∧ (∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.compileReversibleProgram program).circuit = (QuantumBlockEncoding.evalGlobalPhase (QuantumBlockEncoding.compileReversibleProgram program).globalPhase)⁻¹ • QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program)) ∧ (QuantumBlockEncoding.evalGlobalPhase QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase ≠ 1) ∧ (QuantumBlockEncoding.evalPrimitiveCircuit QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.circuit ≠ QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv) :=
by
  exact ⟨qcb_step_be104_compiler, qcb_step_be104_phase, qcb_step_be104_bare, qcb_step_be104_nontrivial, qcb_step_be104_bare_ne⟩

end QCBCompatPreflight.Case16.DAG

namespace QCBCompatPreflight.Case16.Control0
set_option maxHeartbeats 400000 in
theorem root : (∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveProgram (QuantumBlockEncoding.compileReversibleProgram program) = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program)) ∧ (QuantumBlockEncoding.ExactAngle.eval QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase = Real.pi * (45 / 8)) ∧ (∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.compileReversibleProgram program).circuit = (QuantumBlockEncoding.evalGlobalPhase (QuantumBlockEncoding.compileReversibleProgram program).globalPhase)⁻¹ • QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program)) ∧ (QuantumBlockEncoding.evalGlobalPhase QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase ≠ 1) ∧ (QuantumBlockEncoding.evalPrimitiveCircuit QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.circuit ≠ QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv) :=
by
  have local_be104_compiler : ∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveProgram (QuantumBlockEncoding.compileReversibleProgram program) = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program) :=
    by
      intro qubits program
      induction program with
      | nil =>
          rw [QuantumBlockEncoding.compileReversibleProgram, QuantumBlockEncoding.evalPrimitiveProgram_identity]
          ext row column
          simp [QuantumBlockEncoding.evalReversibleProgram, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Matrix.one_apply]
          rfl
      | cons gate rest ih =>
          rw [QuantumBlockEncoding.compileReversibleProgram, QuantumBlockEncoding.evalPrimitiveProgram_seq, ih,
            QuantumBlockEncoding.compileReversibleGate_eval, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul]
          rfl
  have local_be104_phase : QuantumBlockEncoding.ExactAngle.eval QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase = Real.pi * (45 / 8) :=
    by
      norm_num [QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program, QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3ReversibleProgram,
        QuantumBlockEncoding.modularAdd3ReversibleProgram, QuantumBlockEncoding.compileReversibleProgram, QuantumBlockEncoding.compileReversibleGate,
        QuantumBlockEncoding.primitiveXProgram, QuantumBlockEncoding.primitiveCxProgram, QuantumBlockEncoding.primitiveCCXProgram, QuantumBlockEncoding.primitiveCCXMiddle,
        QuantumBlockEncoding.MonomialProgram.seq, QuantumBlockEncoding.MonomialProgram.cx, QuantumBlockEncoding.MonomialProgram.t, QuantumBlockEncoding.MonomialProgram.tdg,
        QuantumBlockEncoding.primitiveHProgram, QuantumBlockEncoding.primitiveTProgram, QuantumBlockEncoding.primitiveTdgProgram,
        QuantumBlockEncoding.PrimitiveProgram.seq, QuantumBlockEncoding.PrimitiveProgram.identity, QuantumBlockEncoding.ExactAngle.eval]
      <;> ring
  have local_be104_bare : ∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.compileReversibleProgram program).circuit = (QuantumBlockEncoding.evalGlobalPhase (QuantumBlockEncoding.compileReversibleProgram program).globalPhase)⁻¹ • QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program) :=
    by
      intro qubits program
      have h := local_be104_compiler program
      unfold QuantumBlockEncoding.evalPrimitiveProgram at h
      have nonzero : QuantumBlockEncoding.evalGlobalPhase (QuantumBlockEncoding.compileReversibleProgram program).globalPhase ≠ 0 := by
        exact Complex.exp_ne_zero _
      rw [← h, inv_smul_smul₀ nonzero]
  have local_be104_nontrivial : QuantumBlockEncoding.evalGlobalPhase QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase ≠ 1 :=
    by
      intro one
      have he : Complex.exp (((Real.pi * (45 / 8) : Real) : ℂ) * Complex.I) = 1 := by
        simpa only [QuantumBlockEncoding.evalGlobalPhase, local_be104_phase] using one
      obtain ⟨n, hn⟩ := Complex.exp_eq_one_iff.mp he
      have hi := congrArg Complex.im hn
      simp only [Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im, Complex.I_im,
        Complex.I_re, Complex.intCast_re, Complex.intCast_im] at hi
      norm_num at hi
      have relation : (45 / 8 : Real) = (n : Real) * 2 := by
        apply (mul_right_cancel₀ Real.pi_ne_zero)
        nlinarith [hi]
      have lower : (2 : Real) < n := by linarith
      have upper : (n : Real) < 3 := by linarith
      have low_int : (2 : Int) < n := by exact_mod_cast lower
      have up_int : n < (3 : Int) := by exact_mod_cast upper
      omega
  have local_be104_bare_ne : QuantumBlockEncoding.evalPrimitiveCircuit QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.circuit ≠ QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv :=
    by
      intro equal
      have h := QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program_eval
      unfold QuantumBlockEncoding.evalPrimitiveProgram at h
      rw [equal] at h
      let c : QuantumBlockEncoding.PrimitiveBasis 7 := fun _ => 0
      have he := congrArg (fun m : Matrix (QuantumBlockEncoding.PrimitiveBasis 7) (QuantumBlockEncoding.PrimitiveBasis 7) ℂ => m (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv c) c) h
      have entry : QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv c) c = 1 := by
        simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix]
      simp only [Matrix.smul_apply, entry, smul_eq_mul, mul_one] at he
      exact local_be104_nontrivial he
  have local_be104_root : (∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveProgram (QuantumBlockEncoding.compileReversibleProgram program) = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program)) ∧ (QuantumBlockEncoding.ExactAngle.eval QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase = Real.pi * (45 / 8)) ∧ (∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.compileReversibleProgram program).circuit = (QuantumBlockEncoding.evalGlobalPhase (QuantumBlockEncoding.compileReversibleProgram program).globalPhase)⁻¹ • QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program)) ∧ (QuantumBlockEncoding.evalGlobalPhase QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase ≠ 1) ∧ (QuantumBlockEncoding.evalPrimitiveCircuit QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.circuit ≠ QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv) :=
    by
      exact ⟨local_be104_compiler, local_be104_phase, local_be104_bare, local_be104_nontrivial, local_be104_bare_ne⟩
  exact local_be104_root

end QCBCompatPreflight.Case16.Control0

namespace QCBCompatPreflight.Case16.Control1
set_option maxHeartbeats 400000 in
theorem root : (∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveProgram (QuantumBlockEncoding.compileReversibleProgram program) = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program)) ∧ (QuantumBlockEncoding.ExactAngle.eval QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase = Real.pi * (45 / 8)) ∧ (∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.compileReversibleProgram program).circuit = (QuantumBlockEncoding.evalGlobalPhase (QuantumBlockEncoding.compileReversibleProgram program).globalPhase)⁻¹ • QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program)) ∧ (QuantumBlockEncoding.evalGlobalPhase QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase ≠ 1) ∧ (QuantumBlockEncoding.evalPrimitiveCircuit QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.circuit ≠ QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv) :=
by
  have local_be104_compiler : ∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveProgram (QuantumBlockEncoding.compileReversibleProgram program) = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program) :=
    by
      exact @QuantumBlockEncoding.compileReversibleProgram_eval
  have local_be104_phase : QuantumBlockEncoding.ExactAngle.eval QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase = Real.pi * (45 / 8) :=
    by
      norm_num [QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program, QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3ReversibleProgram,
        QuantumBlockEncoding.modularAdd3ReversibleProgram, QuantumBlockEncoding.compileReversibleProgram, QuantumBlockEncoding.compileReversibleGate,
        QuantumBlockEncoding.primitiveXProgram, QuantumBlockEncoding.primitiveCxProgram, QuantumBlockEncoding.primitiveCCXProgram, QuantumBlockEncoding.primitiveCCXMiddle,
        QuantumBlockEncoding.MonomialProgram.seq, QuantumBlockEncoding.MonomialProgram.cx, QuantumBlockEncoding.MonomialProgram.t, QuantumBlockEncoding.MonomialProgram.tdg,
        QuantumBlockEncoding.primitiveHProgram, QuantumBlockEncoding.primitiveTProgram, QuantumBlockEncoding.primitiveTdgProgram,
        QuantumBlockEncoding.PrimitiveProgram.seq, QuantumBlockEncoding.PrimitiveProgram.identity, QuantumBlockEncoding.ExactAngle.eval]
      <;> ring
  have local_be104_bare : ∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.compileReversibleProgram program).circuit = (QuantumBlockEncoding.evalGlobalPhase (QuantumBlockEncoding.compileReversibleProgram program).globalPhase)⁻¹ • QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program) :=
    by
      intro qubits program
      have h := local_be104_compiler program
      unfold QuantumBlockEncoding.evalPrimitiveProgram at h
      have nonzero : QuantumBlockEncoding.evalGlobalPhase (QuantumBlockEncoding.compileReversibleProgram program).globalPhase ≠ 0 := by
        exact Complex.exp_ne_zero _
      rw [← h, inv_smul_smul₀ nonzero]
  have local_be104_nontrivial : QuantumBlockEncoding.evalGlobalPhase QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase ≠ 1 :=
    by
      intro one
      have he : Complex.exp (((Real.pi * (45 / 8) : Real) : ℂ) * Complex.I) = 1 := by
        simpa only [QuantumBlockEncoding.evalGlobalPhase, local_be104_phase] using one
      obtain ⟨n, hn⟩ := Complex.exp_eq_one_iff.mp he
      have hi := congrArg Complex.im hn
      simp only [Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im, Complex.I_im,
        Complex.I_re, Complex.intCast_re, Complex.intCast_im] at hi
      norm_num at hi
      have relation : (45 / 8 : Real) = (n : Real) * 2 := by
        apply (mul_right_cancel₀ Real.pi_ne_zero)
        nlinarith [hi]
      have lower : (2 : Real) < n := by linarith
      have upper : (n : Real) < 3 := by linarith
      have low_int : (2 : Int) < n := by exact_mod_cast lower
      have up_int : n < (3 : Int) := by exact_mod_cast upper
      omega
  have local_be104_bare_ne : QuantumBlockEncoding.evalPrimitiveCircuit QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.circuit ≠ QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv :=
    by
      intro equal
      have h := QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program_eval
      unfold QuantumBlockEncoding.evalPrimitiveProgram at h
      rw [equal] at h
      let c : QuantumBlockEncoding.PrimitiveBasis 7 := fun _ => 0
      have he := congrArg (fun m : Matrix (QuantumBlockEncoding.PrimitiveBasis 7) (QuantumBlockEncoding.PrimitiveBasis 7) ℂ => m (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv c) c) h
      have entry : QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv (QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv c) c = 1 := by
        simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix]
      simp only [Matrix.smul_apply, entry, smul_eq_mul, mul_one] at he
      exact local_be104_nontrivial he
  have local_be104_root : (∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveProgram (QuantumBlockEncoding.compileReversibleProgram program) = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program)) ∧ (QuantumBlockEncoding.ExactAngle.eval QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase = Real.pi * (45 / 8)) ∧ (∀ {qubits : Nat} (program : QuantumBlockEncoding.ReversibleProgram qubits), QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.compileReversibleProgram program).circuit = (QuantumBlockEncoding.evalGlobalPhase (QuantumBlockEncoding.compileReversibleProgram program).globalPhase)⁻¹ • QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.evalReversibleProgram program)) ∧ (QuantumBlockEncoding.evalGlobalPhase QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.globalPhase ≠ 1) ∧ (QuantumBlockEncoding.evalPrimitiveCircuit QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3Program.circuit ≠ QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix QuantumBlockEncoding.BandedSparseAccess.primitiveAccess3BasisEquiv) :=
    by
      exact ⟨local_be104_compiler, local_be104_phase, local_be104_bare, local_be104_nontrivial, local_be104_bare_ne⟩
  exact local_be104_root

end QCBCompatPreflight.Case16.Control1

namespace QCBCompatPreflight.Case17.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_be011_diag : ∀ (ι : Type u) [DecidableEq ι] (A B : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (N : ℂ), (∀ i : ι, QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inr i) (Sum.inr i) = -N ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B (Sum.inr i) (Sum.inr i) = 0) :=
by
  intro ι inst A B N i
  constructor
  · simp [QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean, QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.scale, QuantumBlockEncoding.GHL2025.Hamiltonian.scaledControlledPhaseSource, QuantumBlockEncoding.GHL2025.Hamiltonian.pauliXTensor] <;> ring
  · exact QuantumBlockEncoding.GHL2025.Hamiltonian.S1_lowerRight A B i i

set_option maxHeartbeats 400000 in
theorem qcb_step_be011_preserved : ∀ (ι : Type u) [DecidableEq ι] (A B : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (N : ℂ), (∀ i j : ι, QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inr i) (Sum.inr j) = 0 ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inl i) (Sum.inl j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inl i) (Sum.inl j) ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inl i) (Sum.inr j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inl i) (Sum.inr j) ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inr i) (Sum.inl j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inr i) (Sum.inl j)) :=
by
  intro ι inst A B N i j
  refine ⟨?_, ?_, ?_, ?_⟩
  · by_cases hij : i = j
    · subst j
      simp [QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean, QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.scale, QuantumBlockEncoding.GHL2025.Hamiltonian.scaledControlledPhaseSource, QuantumBlockEncoding.GHL2025.Hamiltonian.pauliXTensor] <;> ring
    · simp [QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean, QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.scale, QuantumBlockEncoding.GHL2025.Hamiltonian.scaledControlledPhaseSource, QuantumBlockEncoding.GHL2025.Hamiltonian.pauliXTensor, hij]
  · rfl
  · rfl
  · rfl

set_option maxHeartbeats 400000 in
theorem qcb_step_be011_mismatch : ∀ (ι : Type u) [DecidableEq ι] (A B : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (N : ℂ), (Nonempty ι → N ≠ 0 → QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N ≠ QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B) :=
by
  intro ι inst A B N hi hN h
  obtain ⟨i⟩ := hi
  have he := congrFun (congrFun h (Sum.inr i)) (Sum.inr i)
  have hd := qcb_step_be011_diag ι A B N i
  rw [hd.1, hd.2] at he
  apply hN
  simpa only [neg_eq_zero] using he

set_option maxHeartbeats 400000 in
theorem qcb_step_be011_corrected : ∀ (ι : Type u) [DecidableEq ι] (A B : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (N : ℂ), (QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian B → QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N = QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B) :=
by
  intro ι inst A B N hB
  funext row col
  cases row with
  | inl i =>
      cases col with
      | inl j =>
          rw [(qcb_step_be011_preserved ι A B N i j).2.1]
          simp [QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean, QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.scale, QuantumBlockEncoding.GHL2025.Hamiltonian.scaledControlledPhaseSource, QuantumBlockEncoding.GHL2025.Hamiltonian.pauliXTensor,
            QuantumBlockEncoding.GHL2025.Hamiltonian.S1, QuantumBlockEncoding.GHL2025.Hamiltonian.hermitianPart, QuantumBlockEncoding.GHL2025.Hamiltonian.homogenizedS, QuantumBlockEncoding.GHL2025.Hamiltonian.adjoint] <;> ring
      | inr j =>
          rw [(qcb_step_be011_preserved ι A B N i j).2.2.1]
          simp [QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean, QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.scale, QuantumBlockEncoding.GHL2025.Hamiltonian.scaledControlledPhaseSource, QuantumBlockEncoding.GHL2025.Hamiltonian.pauliXTensor,
            QuantumBlockEncoding.GHL2025.Hamiltonian.S1, QuantumBlockEncoding.GHL2025.Hamiltonian.hermitianPart, QuantumBlockEncoding.GHL2025.Hamiltonian.homogenizedS] <;> ring
  | inr i =>
      cases col with
      | inl j =>
          rw [(qcb_step_be011_preserved ι A B N i j).2.2.2]
          simp [QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean, QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.scale, QuantumBlockEncoding.GHL2025.Hamiltonian.scaledControlledPhaseSource, QuantumBlockEncoding.GHL2025.Hamiltonian.pauliXTensor,
            QuantumBlockEncoding.GHL2025.Hamiltonian.S1, QuantumBlockEncoding.GHL2025.Hamiltonian.hermitianPart, QuantumBlockEncoding.GHL2025.Hamiltonian.homogenizedS, ← hB i j] <;> ring
      | inr j =>
          rw [(qcb_step_be011_preserved ι A B N i j).1, QuantumBlockEncoding.GHL2025.Hamiltonian.S1_lowerRight A B i j]

set_option maxHeartbeats 400000 in
theorem qcb_step_be011_root : ∀ (ι : Type u) [DecidableEq ι] (A B : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (N : ℂ), (∀ i : ι, QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inr i) (Sum.inr i) = -N ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B (Sum.inr i) (Sum.inr i) = 0) ∧ (Nonempty ι → N ≠ 0 → QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N ≠ QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B) ∧ (∀ i j : ι, QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inr i) (Sum.inr j) = 0 ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inl i) (Sum.inl j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inl i) (Sum.inl j) ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inl i) (Sum.inr j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inl i) (Sum.inr j) ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inr i) (Sum.inl j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inr i) (Sum.inl j)) ∧ (QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian B → QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N = QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B) :=
by
  intro ι inst A B N
  exact ⟨qcb_step_be011_diag ι A B N, qcb_step_be011_mismatch ι A B N,
    qcb_step_be011_preserved ι A B N, qcb_step_be011_corrected ι A B N⟩

end QCBCompatPreflight.Case17.DAG

namespace QCBCompatPreflight.Case17.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ (ι : Type u) [DecidableEq ι] (A B : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (N : ℂ), (∀ i : ι, QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inr i) (Sum.inr i) = -N ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B (Sum.inr i) (Sum.inr i) = 0) ∧ (Nonempty ι → N ≠ 0 → QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N ≠ QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B) ∧ (∀ i j : ι, QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inr i) (Sum.inr j) = 0 ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inl i) (Sum.inl j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inl i) (Sum.inl j) ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inl i) (Sum.inr j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inl i) (Sum.inr j) ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inr i) (Sum.inl j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inr i) (Sum.inl j)) ∧ (QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian B → QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N = QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B) :=
by
  have lemma_be011_diag : ∀ (ι : Type u) [DecidableEq ι] (A B : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (N : ℂ), (∀ i : ι, QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inr i) (Sum.inr i) = -N ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B (Sum.inr i) (Sum.inr i) = 0) := by
      intro ι inst A B N i
      constructor
      · simp [QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean, QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.scale, QuantumBlockEncoding.GHL2025.Hamiltonian.scaledControlledPhaseSource, QuantumBlockEncoding.GHL2025.Hamiltonian.pauliXTensor] <;> ring
      · exact QuantumBlockEncoding.GHL2025.Hamiltonian.S1_lowerRight A B i i
  have lemma_be011_mismatch : ∀ (ι : Type u) [DecidableEq ι] (A B : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (N : ℂ), (Nonempty ι → N ≠ 0 → QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N ≠ QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B) := by
      intro ι inst A B N hi hN h
      obtain ⟨i⟩ := hi
      have he := congrFun (congrFun h (Sum.inr i)) (Sum.inr i)
      have hd := lemma_be011_diag ι A B N i
      rw [hd.1, hd.2] at he
      apply hN
      simpa only [neg_eq_zero] using he
  have lemma_be011_preserved : ∀ (ι : Type u) [DecidableEq ι] (A B : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (N : ℂ), (∀ i j : ι, QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inr i) (Sum.inr j) = 0 ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inl i) (Sum.inl j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inl i) (Sum.inl j) ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inl i) (Sum.inr j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inl i) (Sum.inr j) ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inr i) (Sum.inl j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inr i) (Sum.inl j)) := by
      intro ι inst A B N i j
      refine ⟨?_, ?_, ?_, ?_⟩
      · by_cases hij : i = j
        · subst j
          simp [QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean, QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.scale, QuantumBlockEncoding.GHL2025.Hamiltonian.scaledControlledPhaseSource, QuantumBlockEncoding.GHL2025.Hamiltonian.pauliXTensor] <;> ring
        · simp [QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean, QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.scale, QuantumBlockEncoding.GHL2025.Hamiltonian.scaledControlledPhaseSource, QuantumBlockEncoding.GHL2025.Hamiltonian.pauliXTensor, hij]
      · rfl
      · rfl
      · rfl
  have lemma_be011_corrected : ∀ (ι : Type u) [DecidableEq ι] (A B : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (N : ℂ), (QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian B → QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N = QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B) := by
      intro ι inst A B N hB
      funext row col
      cases row with
      | inl i =>
          cases col with
          | inl j =>
              rw [(lemma_be011_preserved ι A B N i j).2.1]
              simp [QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean, QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.scale, QuantumBlockEncoding.GHL2025.Hamiltonian.scaledControlledPhaseSource, QuantumBlockEncoding.GHL2025.Hamiltonian.pauliXTensor,
                QuantumBlockEncoding.GHL2025.Hamiltonian.S1, QuantumBlockEncoding.GHL2025.Hamiltonian.hermitianPart, QuantumBlockEncoding.GHL2025.Hamiltonian.homogenizedS, QuantumBlockEncoding.GHL2025.Hamiltonian.adjoint] <;> ring
          | inr j =>
              rw [(lemma_be011_preserved ι A B N i j).2.2.1]
              simp [QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean, QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.scale, QuantumBlockEncoding.GHL2025.Hamiltonian.scaledControlledPhaseSource, QuantumBlockEncoding.GHL2025.Hamiltonian.pauliXTensor,
                QuantumBlockEncoding.GHL2025.Hamiltonian.S1, QuantumBlockEncoding.GHL2025.Hamiltonian.hermitianPart, QuantumBlockEncoding.GHL2025.Hamiltonian.homogenizedS] <;> ring
      | inr i =>
          cases col with
          | inl j =>
              rw [(lemma_be011_preserved ι A B N i j).2.2.2]
              simp [QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean, QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.scale, QuantumBlockEncoding.GHL2025.Hamiltonian.scaledControlledPhaseSource, QuantumBlockEncoding.GHL2025.Hamiltonian.pauliXTensor,
                QuantumBlockEncoding.GHL2025.Hamiltonian.S1, QuantumBlockEncoding.GHL2025.Hamiltonian.hermitianPart, QuantumBlockEncoding.GHL2025.Hamiltonian.homogenizedS, ← hB i j] <;> ring
          | inr j =>
              rw [(lemma_be011_preserved ι A B N i j).1, QuantumBlockEncoding.GHL2025.Hamiltonian.S1_lowerRight A B i j]
  intro ι inst A B N
  exact ⟨lemma_be011_diag ι A B N, lemma_be011_mismatch ι A B N,
    lemma_be011_preserved ι A B N, lemma_be011_corrected ι A B N⟩

end QCBCompatPreflight.Case17.Control0

namespace QCBCompatPreflight.Case17.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ (ι : Type u) [DecidableEq ι] (A B : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (N : ℂ), (∀ i : ι, QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inr i) (Sum.inr i) = -N ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B (Sum.inr i) (Sum.inr i) = 0) ∧ (Nonempty ι → N ≠ 0 → QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N ≠ QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B) ∧ (∀ i j : ι, QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inr i) (Sum.inr j) = 0 ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inl i) (Sum.inl j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inl i) (Sum.inl j) ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inl i) (Sum.inr j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inl i) (Sum.inr j) ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N (Sum.inr i) (Sum.inl j) = QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean A B N (Sum.inr i) (Sum.inl j)) ∧ (QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian B → QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean A B N = QuantumBlockEncoding.GHL2025.Hamiltonian.S1 A B) :=
by
  intro ι inst A B N
  refine ⟨?_, ?_, ?_, QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean_eq_S1 A B N⟩
  · intro i
    exact ⟨QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean_lowerRight A B N i, QuantumBlockEncoding.GHL2025.Hamiltonian.S1_lowerRight A B i i⟩
  · intro hi hN
    obtain ⟨i⟩ := hi
    exact QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PrintedClean_ne_S1 A B N i hN
  · intro i j
    refine ⟨?_, ?_, ?_, ?_⟩
    · by_cases hij : i = j
      · subst j
        simp [QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean, QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.scale, QuantumBlockEncoding.GHL2025.Hamiltonian.scaledControlledPhaseSource, QuantumBlockEncoding.GHL2025.Hamiltonian.pauliXTensor] <;> ring
      · simp [QuantumBlockEncoding.GHL2025.Hamiltonian.eq29PhaseBalancedClean, QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.scale, QuantumBlockEncoding.GHL2025.Hamiltonian.scaledControlledPhaseSource, QuantumBlockEncoding.GHL2025.Hamiltonian.pauliXTensor, hij]
    · rfl
    · rfl
    · rfl

end QCBCompatPreflight.Case17.Control1

namespace QCBCompatPreflight.Case18.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_la019_tensor : ∀ (ι : Type u) (κ : Type v) (S : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (X : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix κ κ), QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian S → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian X → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor S X) :=
by
  intro ι κ S X hS hX row col
  simp only [QuantumBlockEncoding.GHL2025.Hamiltonian.tensor, map_mul]
  rw [← hS row.1 col.1, ← hX row.2 col.2]

set_option maxHeartbeats 400000 in
theorem qcb_step_la019_identity_tensor : ∀ (ι : Type u) (κ : Type v) [DecidableEq κ] (T : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι), QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian T → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor T (QuantumBlockEncoding.GHL2025.Hamiltonian.identity κ)) :=
by
  intro ι κ inst T hT row col
  have hI : QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.identity κ) := by
    intro i j
    by_cases hij : i = j
    · subst j
      simp [QuantumBlockEncoding.GHL2025.Hamiltonian.identity]
    · have hji : j ≠ i := fun h => hij h.symm
      simp [QuantumBlockEncoding.GHL2025.Hamiltonian.identity, hij, hji]
  simp only [QuantumBlockEncoding.GHL2025.Hamiltonian.tensor, map_mul]
  rw [← hT row.1 col.1, ← hI row.2 col.2]

set_option maxHeartbeats 400000 in
theorem qcb_step_la019_counterexample : ∃ (n m : ℕ) (S T : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix (Fin n) (Fin n)) (X : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix (Fin m) (Fin m)), QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian S ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian T ∧ ¬ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian X ∧ ¬ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.add (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor S X) (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor T (QuantumBlockEncoding.GHL2025.Hamiltonian.identity (Fin m)))) :=
by
  refine ⟨1, 2, (fun _ _ => 1), (fun _ _ => 0),
    (fun i j => if i = 0 ∧ j = 1 then 1 else 0), ?_, ?_, ?_, ?_⟩
  · intro i j
    simp
  · intro i j
    simp
  · intro h
    have h10 : (1 : Fin 2) ≠ 0 := by decide
    have he := h (0 : Fin 2) (1 : Fin 2)
    norm_num [h10] at he
  · intro h
    have h10 : (1 : Fin 2) ≠ 0 := by decide
    have he := h ((0 : Fin 1), (0 : Fin 2)) ((0 : Fin 1), (1 : Fin 2))
    norm_num [QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.tensor, h10] at he

set_option maxHeartbeats 400000 in
theorem qcb_step_la019_positive : ∀ (ι : Type u) (κ : Type v) [Fintype ι] [Fintype κ] [DecidableEq κ] (S T : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (X : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix κ κ), QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian S → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian T → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian X → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.add (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor S X) (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor T (QuantumBlockEncoding.GHL2025.Hamiltonian.identity κ))) :=
by
  intro ι κ finiteι finiteκ inst S T X hS hT hX row col
  have hs := qcb_step_la019_tensor ι κ S X hS hX row col
  have ht := qcb_step_la019_identity_tensor ι κ T hT row col
  simp only [QuantumBlockEncoding.GHL2025.Hamiltonian.add, map_add]
  rw [← hs, ← ht]

set_option maxHeartbeats 400000 in
theorem qcb_step_la019_root : (∀ (ι : Type u) (κ : Type v) [Fintype ι] [Fintype κ] [DecidableEq κ] (S T : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (X : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix κ κ), QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian S → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian T → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian X → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.add (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor S X) (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor T (QuantumBlockEncoding.GHL2025.Hamiltonian.identity κ)))) ∧ (∃ (n m : ℕ) (S T : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix (Fin n) (Fin n)) (X : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix (Fin m) (Fin m)), QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian S ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian T ∧ ¬ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian X ∧ ¬ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.add (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor S X) (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor T (QuantumBlockEncoding.GHL2025.Hamiltonian.identity (Fin m))))) :=
by
  exact ⟨qcb_step_la019_positive, qcb_step_la019_counterexample⟩

end QCBCompatPreflight.Case18.DAG

namespace QCBCompatPreflight.Case18.Control0
set_option maxHeartbeats 400000 in
theorem root : (∀ (ι : Type u) (κ : Type v) [Fintype ι] [Fintype κ] [DecidableEq κ] (S T : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (X : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix κ κ), QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian S → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian T → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian X → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.add (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor S X) (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor T (QuantumBlockEncoding.GHL2025.Hamiltonian.identity κ)))) ∧ (∃ (n m : ℕ) (S T : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix (Fin n) (Fin n)) (X : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix (Fin m) (Fin m)), QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian S ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian T ∧ ¬ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian X ∧ ¬ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.add (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor S X) (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor T (QuantumBlockEncoding.GHL2025.Hamiltonian.identity (Fin m))))) :=
by
  have lemma_la019_tensor : ∀ (ι : Type u) (κ : Type v) (S : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (X : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix κ κ), QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian S → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian X → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor S X) := by
      intro ι κ S X hS hX row col
      simp only [QuantumBlockEncoding.GHL2025.Hamiltonian.tensor, map_mul]
      rw [← hS row.1 col.1, ← hX row.2 col.2]
  have lemma_la019_identity_tensor : ∀ (ι : Type u) (κ : Type v) [DecidableEq κ] (T : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι), QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian T → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor T (QuantumBlockEncoding.GHL2025.Hamiltonian.identity κ)) := by
      intro ι κ inst T hT row col
      have hI : QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.identity κ) := by
        intro i j
        by_cases hij : i = j
        · subst j
          simp [QuantumBlockEncoding.GHL2025.Hamiltonian.identity]
        · have hji : j ≠ i := fun h => hij h.symm
          simp [QuantumBlockEncoding.GHL2025.Hamiltonian.identity, hij, hji]
      simp only [QuantumBlockEncoding.GHL2025.Hamiltonian.tensor, map_mul]
      rw [← hT row.1 col.1, ← hI row.2 col.2]
  have lemma_la019_positive : ∀ (ι : Type u) (κ : Type v) [Fintype ι] [Fintype κ] [DecidableEq κ] (S T : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (X : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix κ κ), QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian S → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian T → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian X → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.add (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor S X) (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor T (QuantumBlockEncoding.GHL2025.Hamiltonian.identity κ))) := by
      intro ι κ finiteι finiteκ inst S T X hS hT hX row col
      have hs := lemma_la019_tensor ι κ S X hS hX row col
      have ht := lemma_la019_identity_tensor ι κ T hT row col
      simp only [QuantumBlockEncoding.GHL2025.Hamiltonian.add, map_add]
      rw [← hs, ← ht]
  have lemma_la019_counterexample : ∃ (n m : ℕ) (S T : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix (Fin n) (Fin n)) (X : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix (Fin m) (Fin m)), QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian S ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian T ∧ ¬ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian X ∧ ¬ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.add (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor S X) (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor T (QuantumBlockEncoding.GHL2025.Hamiltonian.identity (Fin m)))) := by
      refine ⟨1, 2, (fun _ _ => 1), (fun _ _ => 0),
        (fun i j => if i = 0 ∧ j = 1 then 1 else 0), ?_, ?_, ?_, ?_⟩
      · intro i j
        simp
      · intro i j
        simp
      · intro h
        have h10 : (1 : Fin 2) ≠ 0 := by decide
        have he := h (0 : Fin 2) (1 : Fin 2)
        norm_num [h10] at he
      · intro h
        have h10 : (1 : Fin 2) ≠ 0 := by decide
        have he := h ((0 : Fin 1), (0 : Fin 2)) ((0 : Fin 1), (1 : Fin 2))
        norm_num [QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.tensor, h10] at he
  exact ⟨lemma_la019_positive, lemma_la019_counterexample⟩

end QCBCompatPreflight.Case18.Control0

namespace QCBCompatPreflight.Case18.Control1
set_option maxHeartbeats 400000 in
theorem root : (∀ (ι : Type u) (κ : Type v) [Fintype ι] [Fintype κ] [DecidableEq κ] (S T : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix ι ι) (X : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix κ κ), QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian S → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian T → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian X → QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.add (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor S X) (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor T (QuantumBlockEncoding.GHL2025.Hamiltonian.identity κ)))) ∧ (∃ (n m : ℕ) (S T : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix (Fin n) (Fin n)) (X : QuantumBlockEncoding.GHL2025.Hamiltonian.CMatrix (Fin m) (Fin m)), QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian S ∧ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian T ∧ ¬ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian X ∧ ¬ QuantumBlockEncoding.GHL2025.Hamiltonian.IsHermitian (QuantumBlockEncoding.GHL2025.Hamiltonian.add (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor S X) (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor T (QuantumBlockEncoding.GHL2025.Hamiltonian.identity (Fin m))))) :=
by
  constructor
  · intro ι κ finiteι finiteκ inst S T X hS hT hX
    exact QuantumBlockEncoding.GHL2025.Hamiltonian.add_isHermitian _ _
      (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor_isHermitian S X hS hX)
      (QuantumBlockEncoding.GHL2025.Hamiltonian.tensor_isHermitian T (QuantumBlockEncoding.GHL2025.Hamiltonian.identity κ) hT QuantumBlockEncoding.GHL2025.Hamiltonian.identity_isHermitian)
  · refine ⟨1, 2, (fun _ _ => 1), (fun _ _ => 0),
      (fun i j => if i = 0 ∧ j = 1 then 1 else 0), ?_, ?_, ?_, ?_⟩
    · intro i j
      simp
    · intro i j
      simp
    · intro h
      have h10 : (1 : Fin 2) ≠ 0 := by decide
      have he := h (0 : Fin 2) (1 : Fin 2)
      norm_num [h10] at he
    · intro h
      have h10 : (1 : Fin 2) ≠ 0 := by decide
      have he := h ((0 : Fin 1), (0 : Fin 2)) ((0 : Fin 1), (1 : Fin 2))
      norm_num [QuantumBlockEncoding.GHL2025.Hamiltonian.add, QuantumBlockEncoding.GHL2025.Hamiltonian.tensor, h10] at he

end QCBCompatPreflight.Case18.Control1

namespace QCBCompatPreflight.Case19.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_la006_det : ∀ (N : ℕ) (U : Matrix (Fin N) (Fin N) ℝ), U.transpose * U = 1 → U.det = 1 ∨ U.det = -1 :=
by
  intro N U hU
  have hd : U.det * U.det = 1 := by
    have h := congrArg Matrix.det hU
    simpa [Matrix.det_mul, Matrix.det_transpose] using h
  exact mul_self_eq_one_iff.mp hd

set_option maxHeartbeats 400000 in
theorem qcb_step_la006_unused : ∀ (N r : ℕ) (e : Fin r ↪ Fin N), r < N → ∃ j, ∀ a, e a ≠ j :=
by
  intro N r e hr
  have hn : ¬ Function.Surjective e := by
    intro hs
    have hcard := Fintype.card_le_of_surjective e hs
    simp only [Fintype.card_fin] at hcard
    omega
  simp only [Function.Surjective, not_forall] at hn
  obtain ⟨j, hj⟩ := hn
  exact ⟨j, fun a ha => hj ⟨a, ha⟩⟩

set_option maxHeartbeats 400000 in
theorem qcb_step_la006_flip : ∀ (N : ℕ) (j : Fin N), (QuantumBlockEncoding.RealIsometryCompletion.signFlip j).transpose * QuantumBlockEncoding.RealIsometryCompletion.signFlip j = 1 ∧ (QuantumBlockEncoding.RealIsometryCompletion.signFlip j).det = -1 ∧ ∀ (U : Matrix (Fin N) (Fin N) ℝ) (i a : Fin N), a ≠ j → (U * QuantumBlockEncoding.RealIsometryCompletion.signFlip j) i a = U i a :=
by
  intro N j
  refine ⟨?_, ?_, ?_⟩
  · rw [QuantumBlockEncoding.RealIsometryCompletion.signFlip, Matrix.diagonal_transpose, Matrix.diagonal_mul_diagonal]
    convert (Matrix.diagonal_one : Matrix.diagonal (1 : Fin N → ℝ) = 1) using 1
    congr 1
    funext i
    by_cases hi : i = j <;> simp [hi]
  · simp [QuantumBlockEncoding.RealIsometryCompletion.signFlip, Matrix.det_diagonal]
  · intro U i a ha
    simp [QuantumBlockEncoding.RealIsometryCompletion.signFlip, Matrix.mul_diagonal, ha]

set_option maxHeartbeats 400000 in
theorem qcb_step_la006_zero : ∀ U : Matrix (Fin 0) (Fin 0) ℝ, U.transpose * U = 1 ∧ U.det = 1 :=
by
  intro U
  constructor
  · ext i j; exact Fin.elim0 i
  · simp

set_option maxHeartbeats 400000 in
theorem qcb_step_la006_positive : ∀ (N r : ℕ) (e : Fin r ↪ Fin N) (V : Matrix (Fin N) (Fin r) ℝ), r < N → V.transpose * V = 1 → ∃ U : Matrix (Fin N) (Fin N) ℝ, U.transpose * U = 1 ∧ U.det = 1 ∧ ∀ i a, U i (e a) = V i a :=
by
  intro N r e V hr hV
  obtain ⟨U, hU, hc⟩ := QuantumBlockEncoding.RealIsometryCompletion.exists_orthogonal_completion V e hV
  obtain ⟨j, hj⟩ := qcb_step_la006_unused N r e hr
  rcases qcb_step_la006_det N U hU with hp | hn
  · exact ⟨U, hU, hp, hc⟩
  · obtain ⟨hs, hd, keep⟩ := qcb_step_la006_flip N j
    refine ⟨U * QuantumBlockEncoding.RealIsometryCompletion.signFlip j, ?_, ?_, ?_⟩
    · rw [Matrix.transpose_mul]
      calc
        _ = (QuantumBlockEncoding.RealIsometryCompletion.signFlip j).transpose * (U.transpose * U) * QuantumBlockEncoding.RealIsometryCompletion.signFlip j := by simp only [Matrix.mul_assoc]
        _ = 1 := by rw [hU, Matrix.mul_one, hs]
    · rw [Matrix.det_mul, hd, hn]; norm_num
    · intro i a
      rw [keep U i (e a) (hj a), hc]

set_option maxHeartbeats 400000 in
theorem qcb_step_la006_obstruction : ∀ (N : ℕ), 0 < N → ∃ V : Matrix (Fin N) (Fin N) ℝ, V.transpose * V = 1 ∧ V.det = -1 ∧ ¬ ∃ U : Matrix (Fin N) (Fin N) ℝ, U.transpose * U = 1 ∧ U.det = 1 ∧ ∀ i a, U i a = V i a :=
by
  intro N hN
  let j : Fin N := ⟨0, hN⟩
  obtain ⟨ho, hd, _⟩ := qcb_step_la006_flip N j
  refine ⟨QuantumBlockEncoding.RealIsometryCompletion.signFlip j, ho, hd, ?_⟩
  rintro ⟨U, _, hU, he⟩
  have eq : U = QuantumBlockEncoding.RealIsometryCompletion.signFlip j := by ext i a; exact he i a
  rw [eq, hd] at hU
  norm_num at hU

set_option maxHeartbeats 400000 in
theorem qcb_step_la006_root : (∀ (N r : ℕ) (e : Fin r ↪ Fin N) (V : Matrix (Fin N) (Fin r) ℝ), r < N → V.transpose * V = 1 → ∃ U : Matrix (Fin N) (Fin N) ℝ, U.transpose * U = 1 ∧ U.det = 1 ∧ ∀ i a, U i (e a) = V i a) ∧ (∀ (N : ℕ), 0 < N → ∃ V : Matrix (Fin N) (Fin N) ℝ, V.transpose * V = 1 ∧ V.det = -1 ∧ ¬ ∃ U : Matrix (Fin N) (Fin N) ℝ, U.transpose * U = 1 ∧ U.det = 1 ∧ ∀ i a, U i a = V i a) ∧ (∀ U : Matrix (Fin 0) (Fin 0) ℝ, U.transpose * U = 1 ∧ U.det = 1) :=
by
  exact ⟨qcb_step_la006_positive, qcb_step_la006_obstruction, qcb_step_la006_zero⟩

end QCBCompatPreflight.Case19.DAG

namespace QCBCompatPreflight.Case19.Control0
set_option maxHeartbeats 400000 in
theorem root : (∀ (N r : ℕ) (e : Fin r ↪ Fin N) (V : Matrix (Fin N) (Fin r) ℝ), r < N → V.transpose * V = 1 → ∃ U : Matrix (Fin N) (Fin N) ℝ, U.transpose * U = 1 ∧ U.det = 1 ∧ ∀ i a, U i (e a) = V i a) ∧ (∀ (N : ℕ), 0 < N → ∃ V : Matrix (Fin N) (Fin N) ℝ, V.transpose * V = 1 ∧ V.det = -1 ∧ ¬ ∃ U : Matrix (Fin N) (Fin N) ℝ, U.transpose * U = 1 ∧ U.det = 1 ∧ ∀ i a, U i a = V i a) ∧ (∀ U : Matrix (Fin 0) (Fin 0) ℝ, U.transpose * U = 1 ∧ U.det = 1) :=
by
  have qcb_step_la006_det : ∀ (N : ℕ) (U : Matrix (Fin N) (Fin N) ℝ), U.transpose * U = 1 → U.det = 1 ∨ U.det = -1 := by
    intro N U hU
    have hd : U.det * U.det = 1 := by
      have h := congrArg Matrix.det hU
      simpa [Matrix.det_mul, Matrix.det_transpose] using h
    exact mul_self_eq_one_iff.mp hd
  have qcb_step_la006_unused : ∀ (N r : ℕ) (e : Fin r ↪ Fin N), r < N → ∃ j, ∀ a, e a ≠ j := by
    intro N r e hr
    have hn : ¬ Function.Surjective e := by
      intro hs
      have hcard := Fintype.card_le_of_surjective e hs
      simp only [Fintype.card_fin] at hcard
      omega
    simp only [Function.Surjective, not_forall] at hn
    obtain ⟨j, hj⟩ := hn
    exact ⟨j, fun a ha => hj ⟨a, ha⟩⟩
  have qcb_step_la006_flip : ∀ (N : ℕ) (j : Fin N), (QuantumBlockEncoding.RealIsometryCompletion.signFlip j).transpose * QuantumBlockEncoding.RealIsometryCompletion.signFlip j = 1 ∧ (QuantumBlockEncoding.RealIsometryCompletion.signFlip j).det = -1 ∧ ∀ (U : Matrix (Fin N) (Fin N) ℝ) (i a : Fin N), a ≠ j → (U * QuantumBlockEncoding.RealIsometryCompletion.signFlip j) i a = U i a := by
    intro N j
    refine ⟨?_, ?_, ?_⟩
    · rw [QuantumBlockEncoding.RealIsometryCompletion.signFlip, Matrix.diagonal_transpose, Matrix.diagonal_mul_diagonal]
      convert (Matrix.diagonal_one : Matrix.diagonal (1 : Fin N → ℝ) = 1) using 1
      congr 1
      funext i
      by_cases hi : i = j <;> simp [hi]
    · simp [QuantumBlockEncoding.RealIsometryCompletion.signFlip, Matrix.det_diagonal]
    · intro U i a ha
      simp [QuantumBlockEncoding.RealIsometryCompletion.signFlip, Matrix.mul_diagonal, ha]
  have qcb_step_la006_positive : ∀ (N r : ℕ) (e : Fin r ↪ Fin N) (V : Matrix (Fin N) (Fin r) ℝ), r < N → V.transpose * V = 1 → ∃ U : Matrix (Fin N) (Fin N) ℝ, U.transpose * U = 1 ∧ U.det = 1 ∧ ∀ i a, U i (e a) = V i a := by
    intro N r e V hr hV
    obtain ⟨U, hU, hc⟩ := QuantumBlockEncoding.RealIsometryCompletion.exists_orthogonal_completion V e hV
    obtain ⟨j, hj⟩ := qcb_step_la006_unused N r e hr
    rcases qcb_step_la006_det N U hU with hp | hn
    · exact ⟨U, hU, hp, hc⟩
    · obtain ⟨hs, hd, keep⟩ := qcb_step_la006_flip N j
      refine ⟨U * QuantumBlockEncoding.RealIsometryCompletion.signFlip j, ?_, ?_, ?_⟩
      · rw [Matrix.transpose_mul]
        calc
          _ = (QuantumBlockEncoding.RealIsometryCompletion.signFlip j).transpose * (U.transpose * U) * QuantumBlockEncoding.RealIsometryCompletion.signFlip j := by simp only [Matrix.mul_assoc]
          _ = 1 := by rw [hU, Matrix.mul_one, hs]
      · rw [Matrix.det_mul, hd, hn]; norm_num
      · intro i a
        rw [keep U i (e a) (hj a), hc]
  have qcb_step_la006_obstruction : ∀ (N : ℕ), 0 < N → ∃ V : Matrix (Fin N) (Fin N) ℝ, V.transpose * V = 1 ∧ V.det = -1 ∧ ¬ ∃ U : Matrix (Fin N) (Fin N) ℝ, U.transpose * U = 1 ∧ U.det = 1 ∧ ∀ i a, U i a = V i a := by
    intro N hN
    let j : Fin N := ⟨0, hN⟩
    obtain ⟨ho, hd, _⟩ := qcb_step_la006_flip N j
    refine ⟨QuantumBlockEncoding.RealIsometryCompletion.signFlip j, ho, hd, ?_⟩
    rintro ⟨U, _, hU, he⟩
    have eq : U = QuantumBlockEncoding.RealIsometryCompletion.signFlip j := by ext i a; exact he i a
    rw [eq, hd] at hU
    norm_num at hU
  have qcb_step_la006_zero : ∀ U : Matrix (Fin 0) (Fin 0) ℝ, U.transpose * U = 1 ∧ U.det = 1 := by
    intro U
    constructor
    · ext i j; exact Fin.elim0 i
    · simp
  exact ⟨qcb_step_la006_positive, qcb_step_la006_obstruction, qcb_step_la006_zero⟩

end QCBCompatPreflight.Case19.Control0

namespace QCBCompatPreflight.Case19.Control1
set_option maxHeartbeats 400000 in
theorem root : (∀ (N r : ℕ) (e : Fin r ↪ Fin N) (V : Matrix (Fin N) (Fin r) ℝ), r < N → V.transpose * V = 1 → ∃ U : Matrix (Fin N) (Fin N) ℝ, U.transpose * U = 1 ∧ U.det = 1 ∧ ∀ i a, U i (e a) = V i a) ∧ (∀ (N : ℕ), 0 < N → ∃ V : Matrix (Fin N) (Fin N) ℝ, V.transpose * V = 1 ∧ V.det = -1 ∧ ¬ ∃ U : Matrix (Fin N) (Fin N) ℝ, U.transpose * U = 1 ∧ U.det = 1 ∧ ∀ i a, U i a = V i a) ∧ (∀ U : Matrix (Fin 0) (Fin 0) ℝ, U.transpose * U = 1 ∧ U.det = 1) :=
by
  refine ⟨?_, ?_, ?_⟩
  · intro N r e V hr hV
    exact QuantumBlockEncoding.RealIsometryCompletion.exists_specialOrthogonal_completion hr V e hV
  · intro N hN
    let j : Fin N := ⟨0, hN⟩
    refine ⟨QuantumBlockEncoding.RealIsometryCompletion.signFlip j, QuantumBlockEncoding.RealIsometryCompletion.signFlip_orthogonal j, QuantumBlockEncoding.RealIsometryCompletion.signFlip_det j, ?_⟩
    rintro ⟨U, _, hd, he⟩
    have eq : U = QuantumBlockEncoding.RealIsometryCompletion.signFlip j := by ext i a; exact he i a
    rw [eq, QuantumBlockEncoding.RealIsometryCompletion.signFlip_det] at hd
    norm_num at hd
  · intro U
    constructor
    · ext i j; exact Fin.elim0 i
    · simp

end QCBCompatPreflight.Case19.Control1

namespace QCBCompatPreflight.Case20.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_la013_bridge : ∀ (N : ℕ) (e : Fin N ≃ Fin N) (M : Matrix (QuantumBlockEncoding.PrimitiveBasis N) (QuantumBlockEncoding.PrimitiveBasis N) ℂ), QuantumBlockEncoding.PrimitiveWireRename.matrix e M = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * M * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1 :=
by
  intro N e M
  let P := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)
  let Pinv := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm
  change QuantumBlockEncoding.PrimitiveWireRename.matrix e M = P * M * Pinv ∧ P * Pinv = 1 ∧ Pinv * P = 1
  refine ⟨?_, ?_, ?_⟩
  · ext a b
    dsimp [P, Pinv]
    rw [QuantumBlockEncoding.Robin.ComplexLCU.mul_equivPermutationMatrix_apply, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul_apply]
    rfl
  · ext a b
    dsimp [P, Pinv]
    rw [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul_apply]
    simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Matrix.one_apply]
  · ext a b
    dsimp [P, Pinv]
    rw [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul_apply]
    simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Matrix.one_apply]

set_option maxHeartbeats 400000 in
theorem qcb_step_la013_gate : ∀ (N : ℕ) (e : Fin N ≃ Fin N) (g : QuantumBlockEncoding.PrimitiveGate N), QuantumBlockEncoding.evalPrimitiveGate (QuantumBlockEncoding.PrimitiveWireRename.gate e g) = QuantumBlockEncoding.PrimitiveWireRename.matrix e (QuantumBlockEncoding.evalPrimitiveGate g) :=
by
  intro N e g
  exact QuantumBlockEncoding.PrimitiveWireRename.eval_gate e g

set_option maxHeartbeats 400000 in
theorem qcb_step_la013_multiply : ∀ (N : ℕ) (e : Fin N ≃ Fin N) (A B : Matrix (QuantumBlockEncoding.PrimitiveBasis N) (QuantumBlockEncoding.PrimitiveBasis N) ℂ), QuantumBlockEncoding.PrimitiveWireRename.matrix e (A * B) = QuantumBlockEncoding.PrimitiveWireRename.matrix e A * QuantumBlockEncoding.PrimitiveWireRename.matrix e B :=
by
  intro N e A B
  exact map_mul (Matrix.reindexAlgEquiv ℂ ℂ (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) A B

set_option maxHeartbeats 400000 in
theorem qcb_step_la013_small : ∀ (N : ℕ), N ≤ 1 → ∀ (e : Fin N ≃ Fin N), e = Equiv.refl (Fin N) ∧ QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e = Equiv.refl (QuantumBlockEncoding.PrimitiveBasis N) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.PrimitiveWireRename.circuit e c = c) :=
by
  intro N hN e
  have he : e = Equiv.refl (Fin N) := by
    ext i
    have hi := i.isLt
    have hei := (e i).isLt
    change (e i).val = i.val
    omega
  subst e
  refine ⟨rfl, ?_, ?_⟩
  · ext b w; rfl
  · intro c
    induction c with
    | nil => rfl
    | cons g c ih =>
      simp only [QuantumBlockEncoding.PrimitiveWireRename.circuit, List.map_cons] at *
      rw [ih]
      congr 1
      cases g <;> rfl

set_option maxHeartbeats 400000 in
theorem qcb_step_la013_swap : ∀ (N : ℕ), 2 ≤ N → ∃ e : Fin N ≃ Fin N, Function.Involutive e ∧ ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) ≠ 1 ∧ ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * 1) * ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * 1) ≠ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (1 * 1)) :=
by
  classical
  intro N hN
  let a : Fin N := ⟨0, by omega⟩
  let b : Fin N := ⟨1, by omega⟩
  have hab : a ≠ b := by intro h; have := congrArg Fin.val h; dsimp [a, b] at this; omega
  let e := Equiv.swap a b
  have he : Function.Involutive e := Equiv.swap_apply_self a b
  let E := QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e
  have hE : Function.Involutive E := by
    intro x
    funext w
    change x (e.symm (e.symm w)) = x w
    simp [e]
  let P := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix E
  have hPP : P * P = 1 := by
    ext x y
    dsimp [P]
    rw [QuantumBlockEncoding.Robin.ComplexLCU.mul_equivPermutationMatrix_apply]
    simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, hE y, Matrix.one_apply]
  have hP : P ≠ 1 := by
    let x : QuantumBlockEncoding.PrimitiveBasis N := fun w => if w = a then 0 else 1
    have hex : E x ≠ x := by
      intro hh
      have hh' := congrFun hh a
      change x (e.symm a) = x a at hh'
      simp [e, x, Ne.symm hab] at hh'
    intro hp
    have hh := congrFun (congrFun hp (E x)) x
    simp [P, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, hex] at hh
  refine ⟨e, he, hPP, hP, ?_⟩
  change (P * 1) * (P * 1) ≠ P * (1 * 1)
  simpa only [Matrix.mul_one, hPP] using Ne.symm hP

set_option maxHeartbeats 400000 in
theorem qcb_step_la013_circuit : ∀ (N : ℕ) (e : Fin N ≃ Fin N) (c : QuantumBlockEncoding.PrimitiveCircuit N), QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e c) = QuantumBlockEncoding.PrimitiveWireRename.matrix e (QuantumBlockEncoding.evalPrimitiveCircuit c) :=
by
  intro N e c
  induction c with
  | nil => simp [QuantumBlockEncoding.PrimitiveWireRename.circuit, QuantumBlockEncoding.evalPrimitiveCircuit, QuantumBlockEncoding.PrimitiveWireRename.matrix]
  | cons g c ih =>
    simp only [QuantumBlockEncoding.PrimitiveWireRename.circuit, List.map_cons, QuantumBlockEncoding.evalPrimitiveCircuit] at *
    rw [ih, qcb_step_la013_gate, ← qcb_step_la013_multiply]

set_option maxHeartbeats 400000 in
theorem qcb_step_la013_unrelated : (∀ (e : Fin 1 ≃ Fin 1) (θ : ℝ), QuantumBlockEncoding.PrimitiveWireRename.gate e (QuantumBlockEncoding.PrimitiveGate.ry 0 (QuantumBlockEncoding.ExactAngle.real θ)) = QuantumBlockEncoding.PrimitiveGate.ry 0 (QuantumBlockEncoding.ExactAngle.real θ)) ∧ QuantumBlockEncoding.xMatrix = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (Equiv.swap (0 : Fin 2) 1) ∧ QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.xMatrix = 1 ∧ (∀ θ : ℝ, QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.standardRyMatrix θ * QuantumBlockEncoding.xMatrix = QuantumBlockEncoding.standardRyMatrix (-θ)) ∧ Real.pi ≠ 0 ∧ QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.standardRyMatrix Real.pi * QuantumBlockEncoding.xMatrix ≠ QuantumBlockEncoding.standardRyMatrix Real.pi :=
by
  refine ⟨?_, ?_, ?_, ?_, Real.pi_ne_zero, ?_⟩
  · intro e θ
    have he := (qcb_step_la013_small 1 (by omega) e).1
    rw [he]
    rfl
  · ext i j
    fin_cases i <;> fin_cases j <;>
      norm_num [QuantumBlockEncoding.xMatrix, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Equiv.swap_apply_def]
  · ext i j
    fin_cases i <;> fin_cases j <;>
      norm_num [QuantumBlockEncoding.xMatrix, Matrix.mul_apply, Fin.sum_univ_two]
  · exact QuantumBlockEncoding.xMatrix_conjugates_standardRy
  · rw [QuantumBlockEncoding.xMatrix_conjugates_standardRy]
    intro h
    have he := congrFun (congrFun h (0 : Fin 2)) (1 : Fin 2)
    change -((Real.sin (-Real.pi / 2) : ℝ) : ℂ) = -((Real.sin (Real.pi / 2) : ℝ) : ℂ) at he
    rw [neg_div, Real.sin_neg, Real.sin_pi_div_two] at he
    norm_num at he

set_option maxHeartbeats 400000 in
theorem qcb_step_la013_main : ∀ (N : ℕ) (e : Fin N ≃ Fin N), (∀ g : QuantumBlockEncoding.PrimitiveGate N, QuantumBlockEncoding.evalPrimitiveGate (QuantumBlockEncoding.PrimitiveWireRename.gate e g) = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * QuantumBlockEncoding.evalPrimitiveGate g * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm)) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e c) = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * QuantumBlockEncoding.evalPrimitiveCircuit c * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm)) ∧ QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e []) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1 :=
by
  intro N e
  let P := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)
  let Pinv := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm
  change (∀ g : QuantumBlockEncoding.PrimitiveGate N, QuantumBlockEncoding.evalPrimitiveGate (QuantumBlockEncoding.PrimitiveWireRename.gate e g) = P * QuantumBlockEncoding.evalPrimitiveGate g * Pinv) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e c) = P * QuantumBlockEncoding.evalPrimitiveCircuit c * Pinv) ∧ QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e []) = 1 ∧ P * Pinv = 1 ∧ Pinv * P = 1
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro g
    rw [qcb_step_la013_gate]
    exact (qcb_step_la013_bridge N e _).1
  · intro c
    rw [qcb_step_la013_circuit]
    exact (qcb_step_la013_bridge N e _).1
  · rfl
  · exact (qcb_step_la013_bridge N e 1).2.1
  · exact (qcb_step_la013_bridge N e 1).2.2

set_option maxHeartbeats 400000 in
theorem qcb_step_la013_root : (∀ (N : ℕ) (e : Fin N ≃ Fin N), (∀ g : QuantumBlockEncoding.PrimitiveGate N, QuantumBlockEncoding.evalPrimitiveGate (QuantumBlockEncoding.PrimitiveWireRename.gate e g) = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * QuantumBlockEncoding.evalPrimitiveGate g * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm)) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e c) = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * QuantumBlockEncoding.evalPrimitiveCircuit c * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm)) ∧ QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e []) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1) ∧ (∀ (N : ℕ), N ≤ 1 → ∀ (e : Fin N ≃ Fin N), e = Equiv.refl (Fin N) ∧ QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e = Equiv.refl (QuantumBlockEncoding.PrimitiveBasis N) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.PrimitiveWireRename.circuit e c = c)) ∧ (∀ (N : ℕ), 2 ≤ N → ∃ e : Fin N ≃ Fin N, Function.Involutive e ∧ ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) ≠ 1 ∧ ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * 1) * ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * 1) ≠ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (1 * 1))) ∧ ((∀ (e : Fin 1 ≃ Fin 1) (θ : ℝ), QuantumBlockEncoding.PrimitiveWireRename.gate e (QuantumBlockEncoding.PrimitiveGate.ry 0 (QuantumBlockEncoding.ExactAngle.real θ)) = QuantumBlockEncoding.PrimitiveGate.ry 0 (QuantumBlockEncoding.ExactAngle.real θ)) ∧ QuantumBlockEncoding.xMatrix = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (Equiv.swap (0 : Fin 2) 1) ∧ QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.xMatrix = 1 ∧ (∀ θ : ℝ, QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.standardRyMatrix θ * QuantumBlockEncoding.xMatrix = QuantumBlockEncoding.standardRyMatrix (-θ)) ∧ Real.pi ≠ 0 ∧ QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.standardRyMatrix Real.pi * QuantumBlockEncoding.xMatrix ≠ QuantumBlockEncoding.standardRyMatrix Real.pi) :=
by
  exact ⟨qcb_step_la013_main, qcb_step_la013_small, qcb_step_la013_swap, qcb_step_la013_unrelated⟩

end QCBCompatPreflight.Case20.DAG

namespace QCBCompatPreflight.Case20.Control0
set_option maxHeartbeats 400000 in
theorem root : (∀ (N : ℕ) (e : Fin N ≃ Fin N), (∀ g : QuantumBlockEncoding.PrimitiveGate N, QuantumBlockEncoding.evalPrimitiveGate (QuantumBlockEncoding.PrimitiveWireRename.gate e g) = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * QuantumBlockEncoding.evalPrimitiveGate g * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm)) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e c) = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * QuantumBlockEncoding.evalPrimitiveCircuit c * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm)) ∧ QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e []) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1) ∧ (∀ (N : ℕ), N ≤ 1 → ∀ (e : Fin N ≃ Fin N), e = Equiv.refl (Fin N) ∧ QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e = Equiv.refl (QuantumBlockEncoding.PrimitiveBasis N) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.PrimitiveWireRename.circuit e c = c)) ∧ (∀ (N : ℕ), 2 ≤ N → ∃ e : Fin N ≃ Fin N, Function.Involutive e ∧ ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) ≠ 1 ∧ ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * 1) * ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * 1) ≠ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (1 * 1))) ∧ ((∀ (e : Fin 1 ≃ Fin 1) (θ : ℝ), QuantumBlockEncoding.PrimitiveWireRename.gate e (QuantumBlockEncoding.PrimitiveGate.ry 0 (QuantumBlockEncoding.ExactAngle.real θ)) = QuantumBlockEncoding.PrimitiveGate.ry 0 (QuantumBlockEncoding.ExactAngle.real θ)) ∧ QuantumBlockEncoding.xMatrix = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (Equiv.swap (0 : Fin 2) 1) ∧ QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.xMatrix = 1 ∧ (∀ θ : ℝ, QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.standardRyMatrix θ * QuantumBlockEncoding.xMatrix = QuantumBlockEncoding.standardRyMatrix (-θ)) ∧ Real.pi ≠ 0 ∧ QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.standardRyMatrix Real.pi * QuantumBlockEncoding.xMatrix ≠ QuantumBlockEncoding.standardRyMatrix Real.pi) :=
by
  have qcb_step_la013_bridge : ∀ (N : ℕ) (e : Fin N ≃ Fin N) (M : Matrix (QuantumBlockEncoding.PrimitiveBasis N) (QuantumBlockEncoding.PrimitiveBasis N) ℂ), QuantumBlockEncoding.PrimitiveWireRename.matrix e M = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * M * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1 := by
    intro N e M
    let P := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)
    let Pinv := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm
    change QuantumBlockEncoding.PrimitiveWireRename.matrix e M = P * M * Pinv ∧ P * Pinv = 1 ∧ Pinv * P = 1
    refine ⟨?_, ?_, ?_⟩
    · ext a b
      dsimp [P, Pinv]
      rw [QuantumBlockEncoding.Robin.ComplexLCU.mul_equivPermutationMatrix_apply, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul_apply]
      rfl
    · ext a b
      dsimp [P, Pinv]
      rw [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul_apply]
      simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Matrix.one_apply]
    · ext a b
      dsimp [P, Pinv]
      rw [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul_apply]
      simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Matrix.one_apply]
  have qcb_step_la013_gate : ∀ (N : ℕ) (e : Fin N ≃ Fin N) (g : QuantumBlockEncoding.PrimitiveGate N), QuantumBlockEncoding.evalPrimitiveGate (QuantumBlockEncoding.PrimitiveWireRename.gate e g) = QuantumBlockEncoding.PrimitiveWireRename.matrix e (QuantumBlockEncoding.evalPrimitiveGate g) := by
    intro N e g
    exact QuantumBlockEncoding.PrimitiveWireRename.eval_gate e g
  have qcb_step_la013_multiply : ∀ (N : ℕ) (e : Fin N ≃ Fin N) (A B : Matrix (QuantumBlockEncoding.PrimitiveBasis N) (QuantumBlockEncoding.PrimitiveBasis N) ℂ), QuantumBlockEncoding.PrimitiveWireRename.matrix e (A * B) = QuantumBlockEncoding.PrimitiveWireRename.matrix e A * QuantumBlockEncoding.PrimitiveWireRename.matrix e B := by
    intro N e A B
    exact map_mul (Matrix.reindexAlgEquiv ℂ ℂ (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) A B
  have qcb_step_la013_circuit : ∀ (N : ℕ) (e : Fin N ≃ Fin N) (c : QuantumBlockEncoding.PrimitiveCircuit N), QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e c) = QuantumBlockEncoding.PrimitiveWireRename.matrix e (QuantumBlockEncoding.evalPrimitiveCircuit c) := by
    intro N e c
    induction c with
    | nil => simp [QuantumBlockEncoding.PrimitiveWireRename.circuit, QuantumBlockEncoding.evalPrimitiveCircuit, QuantumBlockEncoding.PrimitiveWireRename.matrix]
    | cons g c ih =>
      simp only [QuantumBlockEncoding.PrimitiveWireRename.circuit, List.map_cons, QuantumBlockEncoding.evalPrimitiveCircuit] at *
      rw [ih, qcb_step_la013_gate, ← qcb_step_la013_multiply]
  have qcb_step_la013_main : ∀ (N : ℕ) (e : Fin N ≃ Fin N), (∀ g : QuantumBlockEncoding.PrimitiveGate N, QuantumBlockEncoding.evalPrimitiveGate (QuantumBlockEncoding.PrimitiveWireRename.gate e g) = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * QuantumBlockEncoding.evalPrimitiveGate g * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm)) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e c) = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * QuantumBlockEncoding.evalPrimitiveCircuit c * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm)) ∧ QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e []) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1 := by
    intro N e
    let P := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)
    let Pinv := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm
    change (∀ g : QuantumBlockEncoding.PrimitiveGate N, QuantumBlockEncoding.evalPrimitiveGate (QuantumBlockEncoding.PrimitiveWireRename.gate e g) = P * QuantumBlockEncoding.evalPrimitiveGate g * Pinv) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e c) = P * QuantumBlockEncoding.evalPrimitiveCircuit c * Pinv) ∧ QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e []) = 1 ∧ P * Pinv = 1 ∧ Pinv * P = 1
    refine ⟨?_, ?_, ?_, ?_, ?_⟩
    · intro g
      rw [qcb_step_la013_gate]
      exact (qcb_step_la013_bridge N e _).1
    · intro c
      rw [qcb_step_la013_circuit]
      exact (qcb_step_la013_bridge N e _).1
    · rfl
    · exact (qcb_step_la013_bridge N e 1).2.1
    · exact (qcb_step_la013_bridge N e 1).2.2
  have qcb_step_la013_small : ∀ (N : ℕ), N ≤ 1 → ∀ (e : Fin N ≃ Fin N), e = Equiv.refl (Fin N) ∧ QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e = Equiv.refl (QuantumBlockEncoding.PrimitiveBasis N) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.PrimitiveWireRename.circuit e c = c) := by
    intro N hN e
    have he : e = Equiv.refl (Fin N) := by
      ext i
      have hi := i.isLt
      have hei := (e i).isLt
      change (e i).val = i.val
      omega
    subst e
    refine ⟨rfl, ?_, ?_⟩
    · ext b w; rfl
    · intro c
      induction c with
      | nil => rfl
      | cons g c ih =>
        simp only [QuantumBlockEncoding.PrimitiveWireRename.circuit, List.map_cons] at *
        rw [ih]
        congr 1
        cases g <;> rfl
  have qcb_step_la013_swap : ∀ (N : ℕ), 2 ≤ N → ∃ e : Fin N ≃ Fin N, Function.Involutive e ∧ ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) ≠ 1 ∧ ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * 1) * ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * 1) ≠ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (1 * 1)) := by
    classical
    intro N hN
    let a : Fin N := ⟨0, by omega⟩
    let b : Fin N := ⟨1, by omega⟩
    have hab : a ≠ b := by intro h; have := congrArg Fin.val h; dsimp [a, b] at this; omega
    let e := Equiv.swap a b
    have he : Function.Involutive e := Equiv.swap_apply_self a b
    let E := QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e
    have hE : Function.Involutive E := by
      intro x
      funext w
      change x (e.symm (e.symm w)) = x w
      simp [e]
    let P := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix E
    have hPP : P * P = 1 := by
      ext x y
      dsimp [P]
      rw [QuantumBlockEncoding.Robin.ComplexLCU.mul_equivPermutationMatrix_apply]
      simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, hE y, Matrix.one_apply]
    have hP : P ≠ 1 := by
      let x : QuantumBlockEncoding.PrimitiveBasis N := fun w => if w = a then 0 else 1
      have hex : E x ≠ x := by
        intro hh
        have hh' := congrFun hh a
        change x (e.symm a) = x a at hh'
        simp [e, x, Ne.symm hab] at hh'
      intro hp
      have hh := congrFun (congrFun hp (E x)) x
      simp [P, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, hex] at hh
    refine ⟨e, he, hPP, hP, ?_⟩
    change (P * 1) * (P * 1) ≠ P * (1 * 1)
    simpa only [Matrix.mul_one, hPP] using Ne.symm hP
  have qcb_step_la013_unrelated : (∀ (e : Fin 1 ≃ Fin 1) (θ : ℝ), QuantumBlockEncoding.PrimitiveWireRename.gate e (QuantumBlockEncoding.PrimitiveGate.ry 0 (QuantumBlockEncoding.ExactAngle.real θ)) = QuantumBlockEncoding.PrimitiveGate.ry 0 (QuantumBlockEncoding.ExactAngle.real θ)) ∧ QuantumBlockEncoding.xMatrix = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (Equiv.swap (0 : Fin 2) 1) ∧ QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.xMatrix = 1 ∧ (∀ θ : ℝ, QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.standardRyMatrix θ * QuantumBlockEncoding.xMatrix = QuantumBlockEncoding.standardRyMatrix (-θ)) ∧ Real.pi ≠ 0 ∧ QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.standardRyMatrix Real.pi * QuantumBlockEncoding.xMatrix ≠ QuantumBlockEncoding.standardRyMatrix Real.pi := by
    refine ⟨?_, ?_, ?_, ?_, Real.pi_ne_zero, ?_⟩
    · intro e θ
      have he := (qcb_step_la013_small 1 (by omega) e).1
      rw [he]
      rfl
    · ext i j
      fin_cases i <;> fin_cases j <;>
        norm_num [QuantumBlockEncoding.xMatrix, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Equiv.swap_apply_def]
    · ext i j
      fin_cases i <;> fin_cases j <;>
        norm_num [QuantumBlockEncoding.xMatrix, Matrix.mul_apply, Fin.sum_univ_two]
    · exact QuantumBlockEncoding.xMatrix_conjugates_standardRy
    · rw [QuantumBlockEncoding.xMatrix_conjugates_standardRy]
      intro h
      have he := congrFun (congrFun h (0 : Fin 2)) (1 : Fin 2)
      change -((Real.sin (-Real.pi / 2) : ℝ) : ℂ) = -((Real.sin (Real.pi / 2) : ℝ) : ℂ) at he
      rw [neg_div, Real.sin_neg, Real.sin_pi_div_two] at he
      norm_num at he
  exact ⟨qcb_step_la013_main, qcb_step_la013_small, qcb_step_la013_swap, qcb_step_la013_unrelated⟩

end QCBCompatPreflight.Case20.Control0

namespace QCBCompatPreflight.Case20.Control1
set_option maxHeartbeats 400000 in
theorem root : (∀ (N : ℕ) (e : Fin N ≃ Fin N), (∀ g : QuantumBlockEncoding.PrimitiveGate N, QuantumBlockEncoding.evalPrimitiveGate (QuantumBlockEncoding.PrimitiveWireRename.gate e g) = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * QuantumBlockEncoding.evalPrimitiveGate g * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm)) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e c) = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * QuantumBlockEncoding.evalPrimitiveCircuit c * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm)) ∧ QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e []) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1) ∧ (∀ (N : ℕ), N ≤ 1 → ∀ (e : Fin N ≃ Fin N), e = Equiv.refl (Fin N) ∧ QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e = Equiv.refl (QuantumBlockEncoding.PrimitiveBasis N) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.PrimitiveWireRename.circuit e c = c)) ∧ (∀ (N : ℕ), 2 ≤ N → ∃ e : Fin N ≃ Fin N, Function.Involutive e ∧ ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) ≠ 1 ∧ ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * 1) * ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * 1) ≠ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (1 * 1))) ∧ ((∀ (e : Fin 1 ≃ Fin 1) (θ : ℝ), QuantumBlockEncoding.PrimitiveWireRename.gate e (QuantumBlockEncoding.PrimitiveGate.ry 0 (QuantumBlockEncoding.ExactAngle.real θ)) = QuantumBlockEncoding.PrimitiveGate.ry 0 (QuantumBlockEncoding.ExactAngle.real θ)) ∧ QuantumBlockEncoding.xMatrix = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (Equiv.swap (0 : Fin 2) 1) ∧ QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.xMatrix = 1 ∧ (∀ θ : ℝ, QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.standardRyMatrix θ * QuantumBlockEncoding.xMatrix = QuantumBlockEncoding.standardRyMatrix (-θ)) ∧ Real.pi ≠ 0 ∧ QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.standardRyMatrix Real.pi * QuantumBlockEncoding.xMatrix ≠ QuantumBlockEncoding.standardRyMatrix Real.pi) :=
by
  have qcb_step_la013_bridge : ∀ (N : ℕ) (e : Fin N ≃ Fin N) (M : Matrix (QuantumBlockEncoding.PrimitiveBasis N) (QuantumBlockEncoding.PrimitiveBasis N) ℂ), QuantumBlockEncoding.PrimitiveWireRename.matrix e M = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * M * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1 := by
    intro N e M
    let P := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)
    let Pinv := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm
    change QuantumBlockEncoding.PrimitiveWireRename.matrix e M = P * M * Pinv ∧ P * Pinv = 1 ∧ Pinv * P = 1
    refine ⟨?_, ?_, ?_⟩
    · ext a b
      dsimp [P, Pinv]
      rw [QuantumBlockEncoding.Robin.ComplexLCU.mul_equivPermutationMatrix_apply, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul_apply]
      rfl
    · ext a b
      dsimp [P, Pinv]
      rw [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul_apply]
      simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Matrix.one_apply]
    · ext a b
      dsimp [P, Pinv]
      rw [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul_apply]
      simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Matrix.one_apply]
  have qcb_step_la013_main : ∀ (N : ℕ) (e : Fin N ≃ Fin N), (∀ g : QuantumBlockEncoding.PrimitiveGate N, QuantumBlockEncoding.evalPrimitiveGate (QuantumBlockEncoding.PrimitiveWireRename.gate e g) = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * QuantumBlockEncoding.evalPrimitiveGate g * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm)) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e c) = (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * QuantumBlockEncoding.evalPrimitiveCircuit c * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm)) ∧ QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e []) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1 := by
    intro N e
    let P := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)
    let Pinv := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e).symm
    change (∀ g : QuantumBlockEncoding.PrimitiveGate N, QuantumBlockEncoding.evalPrimitiveGate (QuantumBlockEncoding.PrimitiveWireRename.gate e g) = P * QuantumBlockEncoding.evalPrimitiveGate g * Pinv) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e c) = P * QuantumBlockEncoding.evalPrimitiveCircuit c * Pinv) ∧ QuantumBlockEncoding.evalPrimitiveCircuit (QuantumBlockEncoding.PrimitiveWireRename.circuit e []) = 1 ∧ P * Pinv = 1 ∧ Pinv * P = 1
    refine ⟨?_, ?_, ?_, ?_, ?_⟩
    · intro g
      rw [QuantumBlockEncoding.PrimitiveWireRename.eval_gate]
      exact (qcb_step_la013_bridge N e _).1
    · intro c
      rw [QuantumBlockEncoding.PrimitiveWireRename.eval_circuit]
      exact (qcb_step_la013_bridge N e _).1
    · rfl
    · exact (qcb_step_la013_bridge N e 1).2.1
    · exact (qcb_step_la013_bridge N e 1).2.2
  have qcb_step_la013_small : ∀ (N : ℕ), N ≤ 1 → ∀ (e : Fin N ≃ Fin N), e = Equiv.refl (Fin N) ∧ QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e = Equiv.refl (QuantumBlockEncoding.PrimitiveBasis N) ∧ (∀ c : QuantumBlockEncoding.PrimitiveCircuit N, QuantumBlockEncoding.PrimitiveWireRename.circuit e c = c) := by
    intro N hN e
    have he : e = Equiv.refl (Fin N) := by
      ext i
      have hi := i.isLt
      have hei := (e i).isLt
      change (e i).val = i.val
      omega
    subst e
    refine ⟨rfl, ?_, ?_⟩
    · ext b w; rfl
    · intro c
      induction c with
      | nil => rfl
      | cons g c ih =>
        simp only [QuantumBlockEncoding.PrimitiveWireRename.circuit, List.map_cons] at *
        rw [ih]
        congr 1
        cases g <;> rfl
  have qcb_step_la013_swap : ∀ (N : ℕ), 2 ≤ N → ∃ e : Fin N ≃ Fin N, Function.Involutive e ∧ ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) = 1 ∧ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) ≠ 1 ∧ ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * 1) * ((QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * 1) ≠ (QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e)) * (1 * 1)) := by
    classical
    intro N hN
    let a : Fin N := ⟨0, by omega⟩
    let b : Fin N := ⟨1, by omega⟩
    have hab : a ≠ b := by intro h; have := congrArg Fin.val h; dsimp [a, b] at this; omega
    let e := Equiv.swap a b
    have he : Function.Involutive e := Equiv.swap_apply_self a b
    let E := QuantumBlockEncoding.PrimitiveWireRename.basisEquiv e
    have hE : Function.Involutive E := by
      intro x
      funext w
      change x (e.symm (e.symm w)) = x w
      simp [e]
    let P := QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix E
    have hPP : P * P = 1 := by
      ext x y
      dsimp [P]
      rw [QuantumBlockEncoding.Robin.ComplexLCU.mul_equivPermutationMatrix_apply]
      simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, hE y, Matrix.one_apply]
    have hP : P ≠ 1 := by
      let x : QuantumBlockEncoding.PrimitiveBasis N := fun w => if w = a then 0 else 1
      have hex : E x ≠ x := by
        intro hh
        have hh' := congrFun hh a
        change x (e.symm a) = x a at hh'
        simp [e, x, Ne.symm hab] at hh'
      intro hp
      have hh := congrFun (congrFun hp (E x)) x
      simp [P, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, hex] at hh
    refine ⟨e, he, hPP, hP, ?_⟩
    change (P * 1) * (P * 1) ≠ P * (1 * 1)
    simpa only [Matrix.mul_one, hPP] using Ne.symm hP
  have qcb_step_la013_unrelated : (∀ (e : Fin 1 ≃ Fin 1) (θ : ℝ), QuantumBlockEncoding.PrimitiveWireRename.gate e (QuantumBlockEncoding.PrimitiveGate.ry 0 (QuantumBlockEncoding.ExactAngle.real θ)) = QuantumBlockEncoding.PrimitiveGate.ry 0 (QuantumBlockEncoding.ExactAngle.real θ)) ∧ QuantumBlockEncoding.xMatrix = QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix (Equiv.swap (0 : Fin 2) 1) ∧ QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.xMatrix = 1 ∧ (∀ θ : ℝ, QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.standardRyMatrix θ * QuantumBlockEncoding.xMatrix = QuantumBlockEncoding.standardRyMatrix (-θ)) ∧ Real.pi ≠ 0 ∧ QuantumBlockEncoding.xMatrix * QuantumBlockEncoding.standardRyMatrix Real.pi * QuantumBlockEncoding.xMatrix ≠ QuantumBlockEncoding.standardRyMatrix Real.pi := by
    refine ⟨?_, ?_, ?_, ?_, Real.pi_ne_zero, ?_⟩
    · intro e θ
      have he := (qcb_step_la013_small 1 (by omega) e).1
      rw [he]
      rfl
    · ext i j
      fin_cases i <;> fin_cases j <;>
        norm_num [QuantumBlockEncoding.xMatrix, QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix, Equiv.swap_apply_def]
    · ext i j
      fin_cases i <;> fin_cases j <;>
        norm_num [QuantumBlockEncoding.xMatrix, Matrix.mul_apply, Fin.sum_univ_two]
    · exact QuantumBlockEncoding.xMatrix_conjugates_standardRy
    · rw [QuantumBlockEncoding.xMatrix_conjugates_standardRy]
      intro h
      have he := congrFun (congrFun h (0 : Fin 2)) (1 : Fin 2)
      change -((Real.sin (-Real.pi / 2) : ℝ) : ℂ) = -((Real.sin (Real.pi / 2) : ℝ) : ℂ) at he
      rw [neg_div, Real.sin_neg, Real.sin_pi_div_two] at he
      norm_num at he
  exact ⟨qcb_step_la013_main, qcb_step_la013_small, qcb_step_la013_swap, qcb_step_la013_unrelated⟩

end QCBCompatPreflight.Case20.Control1

namespace QCBCompatPreflight.Case21.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_la004_dimension : ∀ (n a : ℕ), Fintype.card (Fin (QuantumBlockEncoding.gridSize (n + a))) = 2 ^ (n + a) ∧ QuantumBlockEncoding.gridSize (n + a) = QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n :=
by
  intro n a
  constructor
  · exact Fintype.card_fin (2 ^ (n + a))
  · simp only [QuantumBlockEncoding.gridSize, pow_add]
    exact Nat.mul_comm _ _

set_option maxHeartbeats 400000 in
theorem qcb_step_la004_index_order : ∀ (n a : ℕ) (s : Fin (QuantumBlockEncoding.gridSize a)) (i : Fin (QuantumBlockEncoding.gridSize n)), (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i).val = s.val * QuantumBlockEncoding.gridSize n + i.val :=
by
  intro n a s i
  rfl

set_option maxHeartbeats 400000 in
theorem qcb_step_la004_flat : ∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (r c : Fin (QuantumBlockEncoding.gridSize a)) (i j : Fin (QuantumBlockEncoding.gridSize n)), @QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U (r, i) (c, j) = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex r i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex c j) :=
by
  intro n a U r c i j
  rfl

set_option maxHeartbeats 400000 in
theorem qcb_step_la004_projection : ∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (s : Fin (QuantumBlockEncoding.gridSize a)), QuantumBlockEncoding.ConcreteSemantics.productRegisterBlockProjection (@QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U) s = QuantumBlockEncoding.signalSystemBlockProjection (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) U s :=
by
  intro n a U s
  funext i j
  exact qcb_step_la004_flat n a U s s i j

set_option maxHeartbeats 400000 in
theorem qcb_step_la004_projected_entries : ∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (s : Fin (QuantumBlockEncoding.gridSize a)) (i j : Fin (QuantumBlockEncoding.gridSize n)), QuantumBlockEncoding.ConcreteSemantics.productRegisterBlockProjection (@QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U) s i j = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex s j) ∧ QuantumBlockEncoding.signalSystemBlockProjection (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) U s i j = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex s j) :=
by
  intro n a U s i j
  constructor
  · exact qcb_step_la004_flat n a U s s i j
  · have h := congrFun (congrFun (qcb_step_la004_projection n a U s) i) j
    rw [← h]
    exact qcb_step_la004_flat n a U s s i j

set_option maxHeartbeats 400000 in
theorem qcb_step_la004_root : (∀ (n a : ℕ), Fintype.card (Fin (QuantumBlockEncoding.gridSize (n + a))) = 2 ^ (n + a) ∧ QuantumBlockEncoding.gridSize (n + a) = QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ∧ (∀ (n a : ℕ) (s : Fin (QuantumBlockEncoding.gridSize a)) (i : Fin (QuantumBlockEncoding.gridSize n)), (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i).val = s.val * QuantumBlockEncoding.gridSize n + i.val) ∧ (∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (r c : Fin (QuantumBlockEncoding.gridSize a)) (i j : Fin (QuantumBlockEncoding.gridSize n)), @QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U (r, i) (c, j) = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex r i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex c j)) ∧ (∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (s : Fin (QuantumBlockEncoding.gridSize a)), QuantumBlockEncoding.ConcreteSemantics.productRegisterBlockProjection (@QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U) s = QuantumBlockEncoding.signalSystemBlockProjection (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) U s) ∧ (∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (s : Fin (QuantumBlockEncoding.gridSize a)) (i j : Fin (QuantumBlockEncoding.gridSize n)), QuantumBlockEncoding.ConcreteSemantics.productRegisterBlockProjection (@QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U) s i j = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex s j) ∧ QuantumBlockEncoding.signalSystemBlockProjection (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) U s i j = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex s j)) :=
by
  exact ⟨qcb_step_la004_dimension, qcb_step_la004_index_order, qcb_step_la004_flat, qcb_step_la004_projection, qcb_step_la004_projected_entries⟩

end QCBCompatPreflight.Case21.DAG

namespace QCBCompatPreflight.Case21.Control0
set_option maxHeartbeats 400000 in
theorem root : (∀ (n a : ℕ), Fintype.card (Fin (QuantumBlockEncoding.gridSize (n + a))) = 2 ^ (n + a) ∧ QuantumBlockEncoding.gridSize (n + a) = QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ∧ (∀ (n a : ℕ) (s : Fin (QuantumBlockEncoding.gridSize a)) (i : Fin (QuantumBlockEncoding.gridSize n)), (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i).val = s.val * QuantumBlockEncoding.gridSize n + i.val) ∧ (∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (r c : Fin (QuantumBlockEncoding.gridSize a)) (i j : Fin (QuantumBlockEncoding.gridSize n)), @QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U (r, i) (c, j) = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex r i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex c j)) ∧ (∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (s : Fin (QuantumBlockEncoding.gridSize a)), QuantumBlockEncoding.ConcreteSemantics.productRegisterBlockProjection (@QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U) s = QuantumBlockEncoding.signalSystemBlockProjection (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) U s) ∧ (∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (s : Fin (QuantumBlockEncoding.gridSize a)) (i j : Fin (QuantumBlockEncoding.gridSize n)), QuantumBlockEncoding.ConcreteSemantics.productRegisterBlockProjection (@QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U) s i j = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex s j) ∧ QuantumBlockEncoding.signalSystemBlockProjection (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) U s i j = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex s j)) :=
by
  have qcb_step_la004_dimension : ∀ (n a : ℕ), Fintype.card (Fin (QuantumBlockEncoding.gridSize (n + a))) = 2 ^ (n + a) ∧ QuantumBlockEncoding.gridSize (n + a) = QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n := by
    intro n a
    constructor
    · exact Fintype.card_fin (2 ^ (n + a))
    · simp only [QuantumBlockEncoding.gridSize, pow_add]
      exact Nat.mul_comm _ _
  have qcb_step_la004_index_order : ∀ (n a : ℕ) (s : Fin (QuantumBlockEncoding.gridSize a)) (i : Fin (QuantumBlockEncoding.gridSize n)), (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i).val = s.val * QuantumBlockEncoding.gridSize n + i.val := by
    intro n a s i
    rfl
  have qcb_step_la004_flat : ∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (r c : Fin (QuantumBlockEncoding.gridSize a)) (i j : Fin (QuantumBlockEncoding.gridSize n)), @QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U (r, i) (c, j) = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex r i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex c j) := by
    intro n a U r c i j
    rfl
  have qcb_step_la004_projection : ∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (s : Fin (QuantumBlockEncoding.gridSize a)), QuantumBlockEncoding.ConcreteSemantics.productRegisterBlockProjection (@QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U) s = QuantumBlockEncoding.signalSystemBlockProjection (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) U s := by
    intro n a U s
    funext i j
    exact qcb_step_la004_flat n a U s s i j
  have qcb_step_la004_projected_entries : ∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (s : Fin (QuantumBlockEncoding.gridSize a)) (i j : Fin (QuantumBlockEncoding.gridSize n)), QuantumBlockEncoding.ConcreteSemantics.productRegisterBlockProjection (@QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U) s i j = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex s j) ∧ QuantumBlockEncoding.signalSystemBlockProjection (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) U s i j = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex s j) := by
    intro n a U s i j
    constructor
    · exact qcb_step_la004_flat n a U s s i j
    · have h := congrFun (congrFun (qcb_step_la004_projection n a U s) i) j
      rw [← h]
      exact qcb_step_la004_flat n a U s s i j
  exact ⟨qcb_step_la004_dimension, qcb_step_la004_index_order, qcb_step_la004_flat, qcb_step_la004_projection, qcb_step_la004_projected_entries⟩

end QCBCompatPreflight.Case21.Control0

namespace QCBCompatPreflight.Case21.Control1
set_option maxHeartbeats 400000 in
theorem root : (∀ (n a : ℕ), Fintype.card (Fin (QuantumBlockEncoding.gridSize (n + a))) = 2 ^ (n + a) ∧ QuantumBlockEncoding.gridSize (n + a) = QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ∧ (∀ (n a : ℕ) (s : Fin (QuantumBlockEncoding.gridSize a)) (i : Fin (QuantumBlockEncoding.gridSize n)), (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i).val = s.val * QuantumBlockEncoding.gridSize n + i.val) ∧ (∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (r c : Fin (QuantumBlockEncoding.gridSize a)) (i j : Fin (QuantumBlockEncoding.gridSize n)), @QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U (r, i) (c, j) = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex r i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex c j)) ∧ (∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (s : Fin (QuantumBlockEncoding.gridSize a)), QuantumBlockEncoding.ConcreteSemantics.productRegisterBlockProjection (@QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U) s = QuantumBlockEncoding.signalSystemBlockProjection (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) U s) ∧ (∀ (n a : ℕ) (U : QuantumBlockEncoding.Matrix (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize a * QuantumBlockEncoding.gridSize n) ℂ) (s : Fin (QuantumBlockEncoding.gridSize a)) (i j : Fin (QuantumBlockEncoding.gridSize n)), QuantumBlockEncoding.ConcreteSemantics.productRegisterBlockProjection (@QuantumBlockEncoding.ConcreteSemantics.flatToProductRegister (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) ℂ U) s i j = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex s j) ∧ QuantumBlockEncoding.signalSystemBlockProjection (QuantumBlockEncoding.gridSize a) (QuantumBlockEncoding.gridSize n) (QuantumBlockEncoding.gridSize n) U s i j = U (QuantumBlockEncoding.BlockEncodingClassics.productIndex s i) (QuantumBlockEncoding.BlockEncodingClassics.productIndex s j)) :=
by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro n a
    constructor
    · exact Fintype.card_fin (2 ^ (n + a))
    · simp only [QuantumBlockEncoding.gridSize, pow_add]
      exact Nat.mul_comm _ _
  · intro n a s i
    rfl
  · intro n a U r c i j
    rfl
  · intro n a U s
    exact QuantumBlockEncoding.ConcreteSemantics.productRegisterBlockProjection_flatToProductRegister U s
  · intro n a U s i j
    exact ⟨rfl, rfl⟩

end QCBCompatPreflight.Case21.Control1

namespace QCBCompatPreflight.Case22.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_la007_basis : ∀ (rows cols : ℕ) (A : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (l : Fin cols), QuantumBlockEncoding.ConcreteSemantics.applyVec A (QuantumBlockEncoding.ConcreteSemantics.basisKet cols l) = A.col l :=
by
  intro rows cols A l
  exact QuantumBlockEncoding.ConcreteSemantics.applyVec_basisKet A l

set_option maxHeartbeats 400000 in
theorem qcb_step_la007_vector : ∀ (rows cols : ℕ) (A : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols), QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) = a • A.col l + b • A.col r :=
by
  intro rows cols A a b l r
  change A.mulVec (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) = _
  rw [Matrix.mulVec_add, Matrix.mulVec_smul, Matrix.mulVec_smul]
  change a • QuantumBlockEncoding.ConcreteSemantics.applyVec A (QuantumBlockEncoding.ConcreteSemantics.basisKet cols l) + b • QuantumBlockEncoding.ConcreteSemantics.applyVec A (QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) = _
  rw [qcb_step_la007_basis rows cols A l, qcb_step_la007_basis rows cols A r]

set_option maxHeartbeats 400000 in
theorem qcb_step_la007_entry : ∀ (rows cols : ℕ) (A : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols) (k : Fin rows), QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k = a * A k l + b * A k r :=
by
  intro rows cols A a b l r k
  simpa using congrFun (qcb_step_la007_vector rows cols A a b l r) k

set_option maxHeartbeats 400000 in
theorem qcb_step_la007_columns_determine : ∀ (rows cols : ℕ) (A B : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols), A.col l = B.col l → A.col r = B.col r → QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) = QuantumBlockEncoding.ConcreteSemantics.applyVec B (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) :=
by
  intro rows cols A B a b l r hl hr
  rw [qcb_step_la007_vector rows cols A a b l r, qcb_step_la007_vector rows cols B a b l r, hl, hr]

set_option maxHeartbeats 400000 in
theorem qcb_step_la007_entries_determine : ∀ (rows cols : ℕ) (A B : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols) (k : Fin rows), A k l = B k l → A k r = B k r → QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k = QuantumBlockEncoding.ConcreteSemantics.applyVec B (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k :=
by
  intro rows cols A B a b l r k hl hr
  rw [qcb_step_la007_entry rows cols A a b l r k, qcb_step_la007_entry rows cols B a b l r k, hl, hr]

set_option maxHeartbeats 400000 in
theorem qcb_step_la007_root : (∀ (rows cols : ℕ) (A : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols), QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) = a • A.col l + b • A.col r) ∧ (∀ (rows cols : ℕ) (A : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols) (k : Fin rows), QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k = a * A k l + b * A k r) ∧ (∀ (rows cols : ℕ) (A B : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols), A.col l = B.col l → A.col r = B.col r → QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) = QuantumBlockEncoding.ConcreteSemantics.applyVec B (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r)) ∧ (∀ (rows cols : ℕ) (A B : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols) (k : Fin rows), A k l = B k l → A k r = B k r → QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k = QuantumBlockEncoding.ConcreteSemantics.applyVec B (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k) :=
by
  exact ⟨qcb_step_la007_vector, qcb_step_la007_entry, qcb_step_la007_columns_determine, qcb_step_la007_entries_determine⟩

end QCBCompatPreflight.Case22.DAG

namespace QCBCompatPreflight.Case22.Control0
set_option maxHeartbeats 400000 in
theorem root : (∀ (rows cols : ℕ) (A : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols), QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) = a • A.col l + b • A.col r) ∧ (∀ (rows cols : ℕ) (A : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols) (k : Fin rows), QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k = a * A k l + b * A k r) ∧ (∀ (rows cols : ℕ) (A B : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols), A.col l = B.col l → A.col r = B.col r → QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) = QuantumBlockEncoding.ConcreteSemantics.applyVec B (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r)) ∧ (∀ (rows cols : ℕ) (A B : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols) (k : Fin rows), A k l = B k l → A k r = B k r → QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k = QuantumBlockEncoding.ConcreteSemantics.applyVec B (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k) :=
by
  have qcb_step_la007_basis : ∀ (rows cols : ℕ) (A : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (l : Fin cols), QuantumBlockEncoding.ConcreteSemantics.applyVec A (QuantumBlockEncoding.ConcreteSemantics.basisKet cols l) = A.col l := by
    intro rows cols A l
    exact QuantumBlockEncoding.ConcreteSemantics.applyVec_basisKet A l
  have qcb_step_la007_vector : ∀ (rows cols : ℕ) (A : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols), QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) = a • A.col l + b • A.col r := by
    intro rows cols A a b l r
    change A.mulVec (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) = _
    rw [Matrix.mulVec_add, Matrix.mulVec_smul, Matrix.mulVec_smul]
    change a • QuantumBlockEncoding.ConcreteSemantics.applyVec A (QuantumBlockEncoding.ConcreteSemantics.basisKet cols l) + b • QuantumBlockEncoding.ConcreteSemantics.applyVec A (QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) = _
    rw [qcb_step_la007_basis rows cols A l, qcb_step_la007_basis rows cols A r]
  have qcb_step_la007_entry : ∀ (rows cols : ℕ) (A : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols) (k : Fin rows), QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k = a * A k l + b * A k r := by
    intro rows cols A a b l r k
    simpa using congrFun (qcb_step_la007_vector rows cols A a b l r) k
  have qcb_step_la007_columns_determine : ∀ (rows cols : ℕ) (A B : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols), A.col l = B.col l → A.col r = B.col r → QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) = QuantumBlockEncoding.ConcreteSemantics.applyVec B (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) := by
    intro rows cols A B a b l r hl hr
    rw [qcb_step_la007_vector rows cols A a b l r, qcb_step_la007_vector rows cols B a b l r, hl, hr]
  have qcb_step_la007_entries_determine : ∀ (rows cols : ℕ) (A B : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols) (k : Fin rows), A k l = B k l → A k r = B k r → QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k = QuantumBlockEncoding.ConcreteSemantics.applyVec B (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k := by
    intro rows cols A B a b l r k hl hr
    rw [qcb_step_la007_entry rows cols A a b l r k, qcb_step_la007_entry rows cols B a b l r k, hl, hr]
  exact ⟨qcb_step_la007_vector, qcb_step_la007_entry, qcb_step_la007_columns_determine, qcb_step_la007_entries_determine⟩

end QCBCompatPreflight.Case22.Control0

namespace QCBCompatPreflight.Case22.Control1
set_option maxHeartbeats 400000 in
theorem root : (∀ (rows cols : ℕ) (A : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols), QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) = a • A.col l + b • A.col r) ∧ (∀ (rows cols : ℕ) (A : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols) (k : Fin rows), QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k = a * A k l + b * A k r) ∧ (∀ (rows cols : ℕ) (A B : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols), A.col l = B.col l → A.col r = B.col r → QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) = QuantumBlockEncoding.ConcreteSemantics.applyVec B (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r)) ∧ (∀ (rows cols : ℕ) (A B : QuantumBlockEncoding.ConcreteSemantics.FiniteMatrix rows cols ℂ) (a b : ℂ) (l r : Fin cols) (k : Fin rows), A k l = B k l → A k r = B k r → QuantumBlockEncoding.ConcreteSemantics.applyVec A (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k = QuantumBlockEncoding.ConcreteSemantics.applyVec B (a • QuantumBlockEncoding.ConcreteSemantics.basisKet cols l + b • QuantumBlockEncoding.ConcreteSemantics.basisKet cols r) k) :=
by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro rows cols A a b l r
    exact QuantumBlockEncoding.ConcreteSemantics.applyVec_twoBasisSuperposition A a b l r
  · intro rows cols A a b l r k
    exact QuantumBlockEncoding.ConcreteSemantics.applyVec_twoBasisSuperposition_apply A a b l r k
  · intro rows cols A B a b l r hl hr
    rw [QuantumBlockEncoding.ConcreteSemantics.applyVec_twoBasisSuperposition, QuantumBlockEncoding.ConcreteSemantics.applyVec_twoBasisSuperposition, hl, hr]
  · intro rows cols A B a b l r k hl hr
    rw [QuantumBlockEncoding.ConcreteSemantics.applyVec_twoBasisSuperposition_apply, QuantumBlockEncoding.ConcreteSemantics.applyVec_twoBasisSuperposition_apply, hl, hr]

end QCBCompatPreflight.Case22.Control1

namespace QCBCompatPreflight.Case23.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_la017_preserve : ∀ (N : ℕ) (c₀ c₁ t : Fin N), c₀ ≠ t → c₁ ≠ t → ∀ b : QuantumBlockEncoding.PrimitiveBasis N, QuantumBlockEncoding.xBasisAction t b c₀ = b c₀ ∧ QuantumBlockEncoding.xBasisAction t b c₁ = b c₁ :=
by
  intro N c₀ c₁ t h₀ h₁ b
  constructor
  · simp [QuantumBlockEncoding.xBasisAction, h₀]
  · simp [QuantumBlockEncoding.xBasisAction, h₁]

set_option maxHeartbeats 400000 in
theorem qcb_step_la017_coincident : ∀ (N : ℕ) (c t : Fin N), c ≠ t → QuantumBlockEncoding.ccxBasisAction c c t = QuantumBlockEncoding.cxBasisAction c t :=
by
  intro N c t _
  funext b
  by_cases h : b c = 0
  · simp [QuantumBlockEncoding.ccxBasisAction, QuantumBlockEncoding.cxBasisAction, h]
  · have h' : b c = 1 := by omega
    simp [QuantumBlockEncoding.ccxBasisAction, QuantumBlockEncoding.cxBasisAction, h, h']

set_option maxHeartbeats 400000 in
theorem qcb_step_la017_inverse : ∀ (N : ℕ) (c₀ c₁ t : Fin N), c₀ ≠ t → c₁ ≠ t → Function.Involutive (QuantumBlockEncoding.ccxBasisAction c₀ c₁ t) :=
by
  intro N c₀ c₁ t h₀ h₁ b
  by_cases active : b c₀ = 1 ∧ b c₁ = 1
  · obtain ⟨hc₀, hc₁⟩ := qcb_step_la017_preserve N c₀ c₁ t h₀ h₁ b
    have first : QuantumBlockEncoding.ccxBasisAction c₀ c₁ t b = QuantumBlockEncoding.xBasisAction t b := if_pos active
    rw [first]
    have stillActive : QuantumBlockEncoding.xBasisAction t b c₀ = 1 ∧ QuantumBlockEncoding.xBasisAction t b c₁ = 1 := by
      simpa [hc₀, hc₁] using active
    rw [QuantumBlockEncoding.ccxBasisAction, if_pos stillActive]
    exact QuantumBlockEncoding.xBasisAction_involutive t b
  · simp [QuantumBlockEncoding.ccxBasisAction, active]

set_option maxHeartbeats 400000 in
theorem qcb_step_la017_root : (∀ (N : ℕ) (c₀ c₁ t : Fin N), c₀ ≠ t → c₁ ≠ t → Function.Involutive (QuantumBlockEncoding.ccxBasisAction c₀ c₁ t)) ∧ (∀ (N : ℕ) (c t : Fin N), c ≠ t → QuantumBlockEncoding.ccxBasisAction c c t = QuantumBlockEncoding.cxBasisAction c t) :=
by
  exact ⟨qcb_step_la017_inverse, qcb_step_la017_coincident⟩

end QCBCompatPreflight.Case23.DAG

namespace QCBCompatPreflight.Case23.Control0
set_option maxHeartbeats 400000 in
theorem root : (∀ (N : ℕ) (c₀ c₁ t : Fin N), c₀ ≠ t → c₁ ≠ t → Function.Involutive (QuantumBlockEncoding.ccxBasisAction c₀ c₁ t)) ∧ (∀ (N : ℕ) (c t : Fin N), c ≠ t → QuantumBlockEncoding.ccxBasisAction c c t = QuantumBlockEncoding.cxBasisAction c t) :=
by
  have qcb_step_la017_preserve : ∀ (N : ℕ) (c₀ c₁ t : Fin N), c₀ ≠ t → c₁ ≠ t → ∀ b : QuantumBlockEncoding.PrimitiveBasis N, QuantumBlockEncoding.xBasisAction t b c₀ = b c₀ ∧ QuantumBlockEncoding.xBasisAction t b c₁ = b c₁ := by
    intro N c₀ c₁ t h₀ h₁ b
    constructor
    · simp [QuantumBlockEncoding.xBasisAction, h₀]
    · simp [QuantumBlockEncoding.xBasisAction, h₁]
  have qcb_step_la017_inverse : ∀ (N : ℕ) (c₀ c₁ t : Fin N), c₀ ≠ t → c₁ ≠ t → Function.Involutive (QuantumBlockEncoding.ccxBasisAction c₀ c₁ t) := by
    intro N c₀ c₁ t h₀ h₁ b
    by_cases active : b c₀ = 1 ∧ b c₁ = 1
    · obtain ⟨hc₀, hc₁⟩ := qcb_step_la017_preserve N c₀ c₁ t h₀ h₁ b
      have first : QuantumBlockEncoding.ccxBasisAction c₀ c₁ t b = QuantumBlockEncoding.xBasisAction t b := if_pos active
      rw [first]
      have stillActive : QuantumBlockEncoding.xBasisAction t b c₀ = 1 ∧ QuantumBlockEncoding.xBasisAction t b c₁ = 1 := by
        simpa [hc₀, hc₁] using active
      rw [QuantumBlockEncoding.ccxBasisAction, if_pos stillActive]
      exact QuantumBlockEncoding.xBasisAction_involutive t b
    · simp [QuantumBlockEncoding.ccxBasisAction, active]
  have qcb_step_la017_coincident : ∀ (N : ℕ) (c t : Fin N), c ≠ t → QuantumBlockEncoding.ccxBasisAction c c t = QuantumBlockEncoding.cxBasisAction c t := by
    intro N c t _
    funext b
    by_cases h : b c = 0
    · simp [QuantumBlockEncoding.ccxBasisAction, QuantumBlockEncoding.cxBasisAction, h]
    · have h' : b c = 1 := by omega
      simp [QuantumBlockEncoding.ccxBasisAction, QuantumBlockEncoding.cxBasisAction, h, h']
  exact ⟨qcb_step_la017_inverse, qcb_step_la017_coincident⟩

end QCBCompatPreflight.Case23.Control0

namespace QCBCompatPreflight.Case23.Control1
set_option maxHeartbeats 400000 in
theorem root : (∀ (N : ℕ) (c₀ c₁ t : Fin N), c₀ ≠ t → c₁ ≠ t → Function.Involutive (QuantumBlockEncoding.ccxBasisAction c₀ c₁ t)) ∧ (∀ (N : ℕ) (c t : Fin N), c ≠ t → QuantumBlockEncoding.ccxBasisAction c c t = QuantumBlockEncoding.cxBasisAction c t) :=
by
  constructor
  · intro N c₀ c₁ t h₀ h₁
    exact QuantumBlockEncoding.ccxBasisAction_involutive c₀ c₁ t h₀ h₁
  · intro N c t _
    funext b
    by_cases h : b c = 0
    · simp [QuantumBlockEncoding.ccxBasisAction, QuantumBlockEncoding.cxBasisAction, h]
    · have h' : b c = 1 := by omega
      simp [QuantumBlockEncoding.ccxBasisAction, QuantumBlockEncoding.cxBasisAction, h, h']

end QCBCompatPreflight.Case23.Control1

namespace QCBCompatPreflight.Case24.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_la018_collision : (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) (fun _ : Fin 2 => (1 : Fin 2)) = (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) ∧ (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) = (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) ∧ (fun _ : Fin 2 => (1 : Fin 2)) ≠ (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) :=
by
  refine ⟨?_, ?_, ?_⟩
  · funext i
    fin_cases i <;> decide
  · funext i
    fin_cases i <;> decide
  · intro h
    have h0 := congrFun h (0 : Fin 2)
    exact (by decide : (1 : Fin 2) ≠ 0) h0

set_option maxHeartbeats 400000 in
theorem qcb_step_la018_noninjective : ¬ Function.Injective (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) :=
by
  obtain ⟨h₁, h₂, hne⟩ := qcb_step_la018_collision
  intro hinj
  exact hne (hinj (h₁.trans h₂.symm))

set_option maxHeartbeats 400000 in
theorem qcb_step_la018_noninvolutive : ¬ Function.Involutive (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) :=
by
  obtain ⟨h₁, h₂, hne⟩ := qcb_step_la018_collision
  intro hinv
  have h := hinv (fun _ : Fin 2 => (1 : Fin 2))
  rw [h₁, h₂] at h
  exact hne h.symm

set_option maxHeartbeats 400000 in
theorem qcb_step_la018_root : ((QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) (fun _ : Fin 2 => (1 : Fin 2)) = (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) ∧ (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) = (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) ∧ (fun _ : Fin 2 => (1 : Fin 2)) ≠ (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1)) ∧ (¬ Function.Injective (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2))) ∧ (¬ Function.Involutive (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2))) :=
by
  exact ⟨qcb_step_la018_collision, qcb_step_la018_noninjective, qcb_step_la018_noninvolutive⟩

end QCBCompatPreflight.Case24.DAG

namespace QCBCompatPreflight.Case24.Control0
set_option maxHeartbeats 400000 in
theorem root : ((QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) (fun _ : Fin 2 => (1 : Fin 2)) = (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) ∧ (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) = (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) ∧ (fun _ : Fin 2 => (1 : Fin 2)) ≠ (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1)) ∧ (¬ Function.Injective (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2))) ∧ (¬ Function.Involutive (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2))) :=
by
  have qcb_step_la018_collision : (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) (fun _ : Fin 2 => (1 : Fin 2)) = (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) ∧ (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) = (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) ∧ (fun _ : Fin 2 => (1 : Fin 2)) ≠ (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) := by
    refine ⟨?_, ?_, ?_⟩
    · funext i
      fin_cases i <;> decide
    · funext i
      fin_cases i <;> decide
    · intro h
      have h0 := congrFun h (0 : Fin 2)
      exact (by decide : (1 : Fin 2) ≠ 0) h0
  have qcb_step_la018_noninjective : ¬ Function.Injective (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) := by
    obtain ⟨h₁, h₂, hne⟩ := qcb_step_la018_collision
    intro hinj
    exact hne (hinj (h₁.trans h₂.symm))
  have qcb_step_la018_noninvolutive : ¬ Function.Involutive (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) := by
    obtain ⟨h₁, h₂, hne⟩ := qcb_step_la018_collision
    intro hinv
    have h := hinv (fun _ : Fin 2 => (1 : Fin 2))
    rw [h₁, h₂] at h
    exact hne h.symm
  exact ⟨qcb_step_la018_collision, qcb_step_la018_noninjective, qcb_step_la018_noninvolutive⟩

end QCBCompatPreflight.Case24.Control0

namespace QCBCompatPreflight.Case24.Control1
set_option maxHeartbeats 400000 in
theorem root : ((QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) (fun _ : Fin 2 => (1 : Fin 2)) = (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) ∧ (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) = (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) ∧ (fun _ : Fin 2 => (1 : Fin 2)) ≠ (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1)) ∧ (¬ Function.Injective (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2))) ∧ (¬ Function.Involutive (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2))) :=
by
  have h : (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) (fun _ : Fin 2 => (1 : Fin 2)) = (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) ∧ (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) = (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) ∧ (fun _ : Fin 2 => (1 : Fin 2)) ≠ (fun i : Fin 2 => if i = 0 then (0 : Fin 2) else 1) := by
    refine ⟨?_, ?_, ?_⟩
    · funext i
      fin_cases i <;> decide
    · funext i
      fin_cases i <;> decide
    · intro he
      exact (by decide : (1 : Fin 2) ≠ 0) (congrFun he (0 : Fin 2))
  have hn : ¬ Function.Injective (QuantumBlockEncoding.ccxBasisAction (0 : Fin 2) (1 : Fin 2) (0 : Fin 2)) := by
    intro hinj
    exact h.2.2 (hinj (h.1.trans h.2.1.symm))
  exact ⟨h, hn, fun hv => hn hv.injective⟩

end QCBCompatPreflight.Case24.Control1

namespace QCBCompatPreflight.Case25.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ∀ {l r : ℕ} (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → ∀ v : Fin l → ℝ, QuantumBlockEncoding.TensorTrainCanonical.mass (Matrix.vecMul v A) = QuantumBlockEncoding.TensorTrainCanonical.mass v :=
by
  intro l r A hA v
  exact QuantumBlockEncoding.TensorTrainCanonical.mass_vecMul A hA v

end QCBCompatPreflight.Case25.DAG

namespace QCBCompatPreflight.Case26.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ¬ (∀ {l r : ℕ} (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → ∀ v : Fin l → ℝ, QuantumBlockEncoding.TensorTrainCanonical.mass (Matrix.vecMul v A) = 1) :=
by
  intro h
  let A : QuantumBlockEncoding.TensorTrainCanonical.Core 1 1 := fun _ out => if out.1 = 0 then 1 else 0
  have hA : A * A.transpose = 1 := by
      ext a c
      fin_cases a
      fin_cases c
      change (∑ out : Fin 2 × Fin 1, A 0 out * A 0 out) = 1
      norm_num [A, Matrix.mul_apply, Matrix.transpose_apply,
        Matrix.one_apply, Fintype.sum_prod_type, Fin.sum_univ_two, Fin.sum_univ_one]
  have bad := h A hA (fun _ => 2)
  norm_num [QuantumBlockEncoding.TensorTrainCanonical.mass, Matrix.vecMul, dotProduct, A,
    Fintype.sum_prod_type, Fin.sum_univ_two] at bad

end QCBCompatPreflight.Case26.DAG

namespace QCBCompatPreflight.Case27.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ∀ {l r : ℕ} (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → Matrix.conjTranspose (Matrix.of (fun (out : Fin r × Fin 2) (a : Fin l) => (A a (out.2, out.1) : ℂ))) * (Matrix.of (fun (out : Fin r × Fin 2) (a : Fin l) => (A a (out.2, out.1) : ℂ))) = (1 : Matrix (Fin l) (Fin l) ℂ) :=
by
  intro l r A hA
  ext a c
  have h := congrFun (congrFun (QuantumBlockEncoding.TensorTrainCanonical.complexCore_isometry A hA) a) c
  simp only [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] at h ⊢
  exact ((Equiv.prodComm (Fin r) (Fin 2)).sum_comp
    (fun out => star (QuantumBlockEncoding.TensorTrainCanonical.complexCore A out a) * QuantumBlockEncoding.TensorTrainCanonical.complexCore A out c)).trans h

end QCBCompatPreflight.Case27.DAG

namespace QCBCompatPreflight.Case28.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ¬ (∀ (A : QuantumBlockEncoding.TensorTrainCanonical.Core 1 2), A * A.transpose = 1 → (fun (out : Fin 2 × Fin 2) (a : Fin 1) => (A a (out.2, out.1) : ℂ)) = QuantumBlockEncoding.TensorTrainCanonical.complexCore A) :=
by
  intro h
  let A : QuantumBlockEncoding.TensorTrainCanonical.Core 1 2 := fun _ out => if out = (1, 0) then 1 else 0
  have hA : A * A.transpose = 1 := by
      ext a c
      fin_cases a
      fin_cases c
      change (∑ out : Fin 2 × Fin 2, A 0 out * A 0 out) = 1
      norm_num [A, Matrix.mul_apply, Matrix.transpose_apply,
        Matrix.one_apply, Fintype.sum_prod_type, Fin.sum_univ_two, Fin.sum_univ_one]
  have bad := congrFun (congrFun (h A hA) (0, 1)) 0
  norm_num [A, QuantumBlockEncoding.TensorTrainCanonical.complexCore] at bad

end QCBCompatPreflight.Case28.DAG

namespace QCBCompatPreflight.Case29.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ¬ (∀ {l r : ℕ} (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → (QuantumBlockEncoding.TensorTrainCanonical.complexCore A) * (QuantumBlockEncoding.TensorTrainCanonical.complexCore A).conjTranspose = 1) :=
by
  intro h
  let A : QuantumBlockEncoding.TensorTrainCanonical.Core 1 1 := fun _ out => if out.1 = 0 then 1 else 0
  have hA : A * A.transpose = 1 := by
      ext a c
      fin_cases a
      fin_cases c
      change (∑ out : Fin 2 × Fin 1, A 0 out * A 0 out) = 1
      norm_num [A, Matrix.mul_apply, Matrix.transpose_apply,
        Matrix.one_apply, Fintype.sum_prod_type, Fin.sum_univ_two, Fin.sum_univ_one]
  have bad := congrFun (congrFun (h A hA) (1, 0)) (1, 0)
  norm_num [A, QuantumBlockEncoding.TensorTrainCanonical.complexCore, Matrix.mul_apply,
    Matrix.conjTranspose_apply, Matrix.one_apply] at bad

end QCBCompatPreflight.Case29.DAG

namespace QCBCompatPreflight.Case30.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ∀ {l r : ℕ} (A : QuantumBlockEncoding.TensorTrainCanonical.Core l r), A * A.transpose = 1 → (((QuantumBlockEncoding.TensorTrainCanonical.complexCore A) * (QuantumBlockEncoding.TensorTrainCanonical.complexCore A).conjTranspose) * ((QuantumBlockEncoding.TensorTrainCanonical.complexCore A) * (QuantumBlockEncoding.TensorTrainCanonical.complexCore A).conjTranspose) = (QuantumBlockEncoding.TensorTrainCanonical.complexCore A) * (QuantumBlockEncoding.TensorTrainCanonical.complexCore A).conjTranspose) :=
by
  intro l r A hA
  have hU := QuantumBlockEncoding.TensorTrainCanonical.complexCore_isometry A hA
  calc
    ((QuantumBlockEncoding.TensorTrainCanonical.complexCore A) * (QuantumBlockEncoding.TensorTrainCanonical.complexCore A).conjTranspose) *
        ((QuantumBlockEncoding.TensorTrainCanonical.complexCore A) * (QuantumBlockEncoding.TensorTrainCanonical.complexCore A).conjTranspose) =
        (QuantumBlockEncoding.TensorTrainCanonical.complexCore A) * ((QuantumBlockEncoding.TensorTrainCanonical.complexCore A).conjTranspose * (QuantumBlockEncoding.TensorTrainCanonical.complexCore A)) *
          (QuantumBlockEncoding.TensorTrainCanonical.complexCore A).conjTranspose := by simp only [Matrix.mul_assoc]
    _ = (QuantumBlockEncoding.TensorTrainCanonical.complexCore A) * (QuantumBlockEncoding.TensorTrainCanonical.complexCore A).conjTranspose := by
      rw [hU, Matrix.mul_one]

end QCBCompatPreflight.Case30.DAG

namespace QCBCompatPreflight.Case31.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ∀ {n : ℕ} (f : QuantumBlockEncoding.PrimitiveBasis (n + 1) → ℝ), QuantumBlockEncoding.RealAmplitudePreparation.normSq (QuantumBlockEncoding.RealAmplitudePreparation.marginal f) = QuantumBlockEncoding.RealAmplitudePreparation.normSq f :=
by
  exact QuantumBlockEncoding.RealAmplitudePreparation.normSq_marginal

end QCBCompatPreflight.Case31.DAG

namespace QCBCompatPreflight.Case32.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ¬ (∀ (f g : QuantumBlockEncoding.PrimitiveBasis 1 → ℝ), QuantumBlockEncoding.RealAmplitudePreparation.marginal (fun w => f w + g w) = (fun b => QuantumBlockEncoding.RealAmplitudePreparation.marginal f b + QuantumBlockEncoding.RealAmplitudePreparation.marginal g b)) :=
by
  intro h
  let f : QuantumBlockEncoding.PrimitiveBasis 1 → ℝ := fun w => if w 0 = 0 then 1 else 0
  have bad := congrFun (h f (fun w => -f w)) (fun i : Fin 0 => Fin.elim0 i)
  norm_num [QuantumBlockEncoding.RealAmplitudePreparation.marginal, QuantumBlockEncoding.RealAmplitudePreparation.pairNorm, f, Fin.snoc_zero] at bad

end QCBCompatPreflight.Case32.DAG

namespace QCBCompatPreflight.Case33.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ∀ {coefficient : Type} {selector : Type} {system : Type} [Fintype coefficient] [DecidableEq coefficient] [Fintype selector] [DecidableEq selector] [Fintype system] [DecidableEq system] (permutation : selector → system ≃ system) (row column : system × (coefficient × selector)), Matrix.reindexAlgEquiv ℂ ℂ ((Equiv.prodAssoc coefficient selector system).symm.trans (Equiv.prodComm (coefficient × selector) system)) (QuantumBlockEncoding.Robin.ComplexLCU.selectLift permutation) row column = if row = (permutation column.2.2 column.1, (column.2.1, column.2.2)) then (1 : ℂ) else 0 :=
by
  intro coefficient selector system fc dc fs ds fx dx permutation row column
  rcases row with ⟨xr, cr, sr⟩
  rcases column with ⟨xc, cc, sc⟩
  simp [Matrix.reindexAlgEquiv_apply, Matrix.reindex_apply,
    Matrix.submatrix_apply, Equiv.prodAssoc, Equiv.prodComm,
    QuantumBlockEncoding.Robin.ComplexLCU.selectLift,
    QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix,
    QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv,
    and_comm, and_left_comm, and_assoc]

end QCBCompatPreflight.Case33.DAG

namespace QCBCompatPreflight.Case34.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ¬ (∀ (permutation : Bool → Bool ≃ Bool) (row column : Bool × (Bool × Bool)), Matrix.reindexAlgEquiv ℂ ℂ ((Equiv.prodAssoc Bool Bool Bool).symm.trans (Equiv.prodComm (Bool × Bool) Bool)) (QuantumBlockEncoding.Robin.ComplexLCU.selectLift permutation) row column = if row = (permutation column.2.1 column.1, (column.2.1, column.2.2)) then (1 : ℂ) else 0) :=
by
  intro claim
  have entry := claim
    (fun s => if s then Equiv.swap false true else Equiv.refl Bool)
    (true, (true, false)) (false, (true, false))
  simpa [Matrix.reindexAlgEquiv_apply, Matrix.reindex_apply,
    Matrix.submatrix_apply, Equiv.prodAssoc, Equiv.prodComm,
    QuantumBlockEncoding.Robin.ComplexLCU.selectLift,
    QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix,
    QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv] using entry

end QCBCompatPreflight.Case34.DAG

namespace QCBCompatPreflight.Case35.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ∀ {coefficient : Type} {selector : Type} {system : Type} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [fx : Fintype system] [dx : DecidableEq system] (permutation : selector → system ≃ system), (@QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dx (fun s => (permutation s).symm) * @QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dx permutation = 1) ∧ (@QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dx permutation * @QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dx (fun s => (permutation s).symm) = 1) :=
by
  intro coefficient selector system fc dc fs ds fx dx permutation
  have undo (p : selector → system ≃ system) :
      QuantumBlockEncoding.Robin.ComplexLCU.selectLift
          (coefficient := coefficient) (fun s => (p s).symm) *
        QuantumBlockEncoding.Robin.ComplexLCU.selectLift p = 1 := by
    change QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix
          (QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv
            (coefficient := coefficient) (fun s => (p s).symm)) *
        QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix
          (QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv p) = 1
    rw [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul]
    have cancel :
        (QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv
          (coefficient := coefficient) p).trans
          (QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv
            (fun s => (p s).symm)) = Equiv.refl _ := by
      ext ⟨c, s, x⟩ <;>
        simp [QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv]
    rw [cancel]
    ext row column
    simp [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix,
      Matrix.one_apply]
    rfl
  exact ⟨undo permutation, by simpa using undo (fun s => (permutation s).symm)⟩

end QCBCompatPreflight.Case35.DAG

namespace QCBCompatPreflight.Case36.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ¬ (∀ (permutation : Bool → Bool ≃ Bool), @QuantumBlockEncoding.Robin.ComplexLCU.selectLift Unit Bool Bool inferInstance inferInstance inferInstance (fun s => (permutation (!s)).symm) * @QuantumBlockEncoding.Robin.ComplexLCU.selectLift Unit Bool Bool inferInstance inferInstance inferInstance permutation = 1) :=
by
  intro claim
  have equality := claim
    (fun s : Bool => if s then Equiv.swap false true else Equiv.refl Bool)
  dsimp only [QuantumBlockEncoding.Robin.ComplexLCU.selectLift] at equality
  rw [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul] at equality
  have entry := congrArg
    (fun matrix : Matrix (Unit × (Bool × Bool)) (Unit × (Bool × Bool)) ℂ =>
      matrix ((), (false, true)) ((), (false, false))) equality
  simpa [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix,
    QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv,
    Equiv.trans_apply, Equiv.swap_apply_def, Matrix.one_apply] using entry

end QCBCompatPreflight.Case36.DAG

namespace QCBCompatPreflight.Case37.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ¬ (∀ {coefficient : Type} {selector : Type} {system : Type} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [fx : Fintype system] [dx : DecidableEq system] (first second : selector → system ≃ system), @QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dx first * @QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dx second = @QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dx (fun s => (first s).trans (second s))) :=
by
  intro claim
  let first : Bool → Fin 3 ≃ Fin 3 :=
    fun s => if s then Equiv.refl (Fin 3) else Equiv.swap 0 1
  let second : Bool → Fin 3 ≃ Fin 3 :=
    fun s => if s then Equiv.refl (Fin 3) else Equiv.swap 1 2
  have equality := claim (coefficient := Unit) first second
  dsimp only [QuantumBlockEncoding.Robin.ComplexLCU.selectLift] at equality
  rw [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul] at equality
  have entry := congrArg
    (fun matrix : Matrix (Unit × (Bool × Fin 3)) (Unit × (Bool × Fin 3)) ℂ =>
      matrix ((), (false, 2)) ((), (false, 0))) equality
  simpa [first, second,
    QuantumBlockEncoding.Robin.ComplexLCU.selectLift,
    QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix,
    QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv,
    Equiv.trans_apply, Equiv.swap_apply_def] using entry

end QCBCompatPreflight.Case37.DAG

namespace QCBCompatPreflight.Case38.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ∀ {coefficient : Type} {selector : Type} {system : Type} [fc : Fintype coefficient] [dc : DecidableEq coefficient] [fs : Fintype selector] [ds : DecidableEq selector] [fx : Fintype system] [dx : DecidableEq system] (first second : selector → system ≃ system), @QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dx second * @QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dx first = @QuantumBlockEncoding.Robin.ComplexLCU.selectLift coefficient selector system dc ds dx (fun s => (first s).trans (second s)) :=
by
  intro coefficient selector system fc dc fs ds fx dx first second
  change QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix
        (QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv
          (coefficient := coefficient) second) *
      QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix
        (QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv first) =
    QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix
      (QuantumBlockEncoding.Robin.ComplexLCU.controlledSystemEquiv
        (fun s => (first s).trans (second s)))
  rw [QuantumBlockEncoding.Robin.ComplexLCU.equivPermutationMatrix_mul]
  rfl

end QCBCompatPreflight.Case38.DAG

namespace QCBCompatPreflight.Case39.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ∀ (k : ℕ) (p q : Polynomial ℝ), p.natDegree ≤ 2 * k + 1 → q.natDegree ≤ 2 * k + 1 → (∀ j ≤ k, (Polynomial.derivative^[j] p).eval (-1) = (Polynomial.derivative^[j] q).eval (-1)) → (∀ j ≤ k, (Polynomial.derivative^[j] p).eval 0 = (Polynomial.derivative^[j] q).eval 0) → p = q :=
by
  have qcb_step_jet104_jet_iff : ∀ (p q : Polynomial ℝ) (a : ℝ) (k : ℕ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval a = (Polynomial.derivative^[j] q).eval a) ↔ (Polynomial.X - Polynomial.C a) ^ (k + 1) ∣ p - q :=
    by
      intro p q a k
      constructor
      · intro h
        have ht : Polynomial.X ^ (k + 1) ∣ Polynomial.taylor a (p - q) := by
          apply Polynomial.X_pow_dvd_iff.mpr
          intro j hj
          have he : (j.factorial : ℝ) * (Polynomial.taylor a (p - q)).coeff j = 0 := by
            rw [← QuantumBlockEncoding.HermitePolynomial.eval_iterate_derivative]
            simp only [Polynomial.iterate_derivative_sub, Polynomial.eval_sub,
              h j (by omega), sub_self]
          exact (mul_eq_zero.mp he).resolve_left (by exact_mod_cast Nat.factorial_ne_zero j)
        have hm := map_dvd (Polynomial.taylorAlgHom (-a)) ht
        simpa [Polynomial.taylor_taylor, ← sub_eq_add_neg] using hm
      · intro h j hj
        exact QuantumBlockEncoding.HermitePolynomial.jet_eq_of_pow_dvd_sub p q a k j hj h
  have qcb_step_jet104_left : ∀ (k : ℕ) (p q : Polynomial ℝ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval (-1) = (Polynomial.derivative^[j] q).eval (-1)) → QuantumBlockEncoding.HermitePolynomial.leftModulus k ∣ p - q :=
    by
      intro k p q h
      exact (qcb_step_jet104_jet_iff p q (-1) k).mp h
  have qcb_step_jet104_right : ∀ (k : ℕ) (p q : Polynomial ℝ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval 0 = (Polynomial.derivative^[j] q).eval 0) → QuantumBlockEncoding.HermitePolynomial.rightModulus k ∣ p - q :=
    by
      intro k p q h
      exact (qcb_step_jet104_jet_iff p q 0 k).mp h
  have qcb_step_jet104_coprime : ∀ (k : ℕ), IsCoprime (QuantumBlockEncoding.HermitePolynomial.leftModulus k) (QuantumBlockEncoding.HermitePolynomial.rightModulus k) :=
    by
      intro k
      unfold QuantumBlockEncoding.HermitePolynomial.leftModulus
        QuantumBlockEncoding.HermitePolynomial.rightModulus
      apply IsCoprime.pow
      exact Polynomial.isCoprime_X_sub_C_of_isUnit_sub (by norm_num)
  have qcb_step_jet104_product : ∀ (k : ℕ) (p q : Polynomial ℝ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval (-1) = (Polynomial.derivative^[j] q).eval (-1)) → (∀ j ≤ k, (Polynomial.derivative^[j] p).eval 0 = (Polynomial.derivative^[j] q).eval 0) → (QuantumBlockEncoding.HermitePolynomial.leftModulus k) * (QuantumBlockEncoding.HermitePolynomial.rightModulus k) ∣ p - q :=
    by
      intro k p q hl hr
      exact (qcb_step_jet104_coprime k).mul_dvd
        (qcb_step_jet104_left k p q hl) (qcb_step_jet104_right k p q hr)
  have qcb_step_jet104_degree : ∀ (k : ℕ), ((QuantumBlockEncoding.HermitePolynomial.leftModulus k) * (QuantumBlockEncoding.HermitePolynomial.rightModulus k)).natDegree = 2 * k + 2 :=
    by
      intro k
      unfold QuantumBlockEncoding.HermitePolynomial.leftModulus
        QuantumBlockEncoding.HermitePolynomial.rightModulus
      rw [Polynomial.natDegree_mul (pow_ne_zero _ (Polynomial.X_sub_C_ne_zero _))
        (pow_ne_zero _ (Polynomial.X_sub_C_ne_zero _))]
      simp only [Polynomial.natDegree_pow, Polynomial.natDegree_X_sub_C, mul_one]
      omega
  have qcb_step_jet104_annihilate : ∀ (k : ℕ) (d : Polynomial ℝ), d.natDegree ≤ 2 * k + 1 → (QuantumBlockEncoding.HermitePolynomial.leftModulus k) * (QuantumBlockEncoding.HermitePolynomial.rightModulus k) ∣ d → d = 0 :=
    by
      intro k d hb hdiv
      by_contra hne
      have hd := Polynomial.natDegree_le_of_dvd hdiv hne
      rw [qcb_step_jet104_degree k] at hd
      omega
  intro k p q hp hq hl hr
  apply sub_eq_zero.mp
  exact qcb_step_jet104_annihilate k (p - q)
    ((Polynomial.natDegree_sub_le p q).trans (max_le hp hq))
    (qcb_step_jet104_product k p q hl hr)

end QCBCompatPreflight.Case39.DAG

namespace QCBCompatPreflight.Case40.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_assessment_root : ¬ (∀ (k : ℕ) (p q : Polynomial ℝ), p.natDegree ≤ 2 * k + 2 → q.natDegree ≤ 2 * k + 2 → (∀ j ≤ k, (Polynomial.derivative^[j] p).eval (-1) = (Polynomial.derivative^[j] q).eval (-1)) → (∀ j ≤ k, (Polynomial.derivative^[j] p).eval 0 = (Polynomial.derivative^[j] q).eval 0) → p = q) :=
by
  have qcb_step_jet104_jet_iff : ∀ (p q : Polynomial ℝ) (a : ℝ) (k : ℕ), (∀ j ≤ k, (Polynomial.derivative^[j] p).eval a = (Polynomial.derivative^[j] q).eval a) ↔ (Polynomial.X - Polynomial.C a) ^ (k + 1) ∣ p - q :=
    by
      intro p q a k
      constructor
      · intro h
        have ht : Polynomial.X ^ (k + 1) ∣ Polynomial.taylor a (p - q) := by
          apply Polynomial.X_pow_dvd_iff.mpr
          intro j hj
          have he : (j.factorial : ℝ) * (Polynomial.taylor a (p - q)).coeff j = 0 := by
            rw [← QuantumBlockEncoding.HermitePolynomial.eval_iterate_derivative]
            simp only [Polynomial.iterate_derivative_sub, Polynomial.eval_sub,
              h j (by omega), sub_self]
          exact (mul_eq_zero.mp he).resolve_left (by exact_mod_cast Nat.factorial_ne_zero j)
        have hm := map_dvd (Polynomial.taylorAlgHom (-a)) ht
        simpa [Polynomial.taylor_taylor, ← sub_eq_add_neg] using hm
      · intro h j hj
        exact QuantumBlockEncoding.HermitePolynomial.jet_eq_of_pow_dvd_sub p q a k j hj h
  have qcb_step_jet104_degree : ∀ (k : ℕ), ((QuantumBlockEncoding.HermitePolynomial.leftModulus k) * (QuantumBlockEncoding.HermitePolynomial.rightModulus k)).natDegree = 2 * k + 2 :=
    by
      intro k
      unfold QuantumBlockEncoding.HermitePolynomial.leftModulus
        QuantumBlockEncoding.HermitePolynomial.rightModulus
      rw [Polynomial.natDegree_mul (pow_ne_zero _ (Polynomial.X_sub_C_ne_zero _))
        (pow_ne_zero _ (Polynomial.X_sub_C_ne_zero _))]
      simp only [Polynomial.natDegree_pow, Polynomial.natDegree_X_sub_C, mul_one]
      omega
  have qcb_step_hboundary_degree : ∀ (k : ℕ) (c : ℝ), c ≠ 0 → (Polynomial.C c * (QuantumBlockEncoding.HermitePolynomial.leftModulus k * QuantumBlockEncoding.HermitePolynomial.rightModulus k)).natDegree = 2 * k + 2 :=
    by
      intro k c hc
      rw [Polynomial.natDegree_C_mul hc, qcb_step_jet104_degree k]
  have qcb_step_hboundary_nonzero : ∀ (k : ℕ) (c : ℝ), c ≠ 0 → Polynomial.C c * (QuantumBlockEncoding.HermitePolynomial.leftModulus k * QuantumBlockEncoding.HermitePolynomial.rightModulus k) ≠ 0 :=
    by
      intro k c hc
      apply mul_ne_zero (Polynomial.C_ne_zero.mpr hc)
      exact mul_ne_zero
        (pow_ne_zero _ (Polynomial.X_sub_C_ne_zero (-1 : ℝ)))
        (pow_ne_zero _ (Polynomial.X_sub_C_ne_zero (0 : ℝ)))
  have qcb_step_hboundary_left_jet : ∀ (k : ℕ) (c : ℝ) (j : ℕ), j ≤ k → (Polynomial.derivative^[j] (Polynomial.C c * (QuantumBlockEncoding.HermitePolynomial.leftModulus k * QuantumBlockEncoding.HermitePolynomial.rightModulus k))).eval (-1) = 0 :=
    by
      intro k c j hj
      have hdiv : (Polynomial.X - Polynomial.C ((-1) : ℝ)) ^ (k + 1) ∣
          Polynomial.C c * (QuantumBlockEncoding.HermitePolynomial.leftModulus k * QuantumBlockEncoding.HermitePolynomial.rightModulus k) - 0 := by
        refine ⟨Polynomial.C c * QuantumBlockEncoding.HermitePolynomial.rightModulus k, ?_⟩
        dsimp [QuantumBlockEncoding.HermitePolynomial.leftModulus]
        ring
      have he := (qcb_step_jet104_jet_iff
        (Polynomial.C c * (QuantumBlockEncoding.HermitePolynomial.leftModulus k * QuantumBlockEncoding.HermitePolynomial.rightModulus k)) 0 ((-1)) k).mpr hdiv j hj
      simpa only [Polynomial.iterate_derivative_zero, Polynomial.eval_zero] using he
  have qcb_step_hboundary_right_jet : ∀ (k : ℕ) (c : ℝ) (j : ℕ), j ≤ k → (Polynomial.derivative^[j] (Polynomial.C c * (QuantumBlockEncoding.HermitePolynomial.leftModulus k * QuantumBlockEncoding.HermitePolynomial.rightModulus k))).eval 0 = 0 :=
    by
      intro k c j hj
      have hdiv : (Polynomial.X - Polynomial.C (0 : ℝ)) ^ (k + 1) ∣
          Polynomial.C c * (QuantumBlockEncoding.HermitePolynomial.leftModulus k * QuantumBlockEncoding.HermitePolynomial.rightModulus k) - 0 := by
        refine ⟨Polynomial.C c * QuantumBlockEncoding.HermitePolynomial.leftModulus k, ?_⟩
        dsimp [QuantumBlockEncoding.HermitePolynomial.rightModulus]
        ring
      have he := (qcb_step_jet104_jet_iff
        (Polynomial.C c * (QuantumBlockEncoding.HermitePolynomial.leftModulus k * QuantumBlockEncoding.HermitePolynomial.rightModulus k)) 0 (0) k).mpr hdiv j hj
      simpa only [Polynomial.iterate_derivative_zero, Polynomial.eval_zero] using he
  have qcb_step_hboundary_family : ∀ (k : ℕ) (c : ℝ), c ≠ 0 → (Polynomial.C c * (QuantumBlockEncoding.HermitePolynomial.leftModulus k * QuantumBlockEncoding.HermitePolynomial.rightModulus k) ≠ 0 ∧ (Polynomial.C c * (QuantumBlockEncoding.HermitePolynomial.leftModulus k * QuantumBlockEncoding.HermitePolynomial.rightModulus k)).natDegree = 2 * k + 2 ∧ (∀ j ≤ k, (Polynomial.derivative^[j] (Polynomial.C c * (QuantumBlockEncoding.HermitePolynomial.leftModulus k * QuantumBlockEncoding.HermitePolynomial.rightModulus k))).eval (-1) = 0) ∧ (∀ j ≤ k, (Polynomial.derivative^[j] (Polynomial.C c * (QuantumBlockEncoding.HermitePolynomial.leftModulus k * QuantumBlockEncoding.HermitePolynomial.rightModulus k))).eval 0 = 0)) :=
    by
      intro k c hc
      exact ⟨qcb_step_hboundary_nonzero k c hc,
        qcb_step_hboundary_degree k c hc,
        qcb_step_hboundary_left_jet k c,
        qcb_step_hboundary_right_jet k c⟩
  intro h
  obtain ⟨hne, hdegree, hleft, hright⟩ := qcb_step_hboundary_family 0 1 (by norm_num)
  have he := h 0
    (Polynomial.C (1 : ℝ) * (QuantumBlockEncoding.HermitePolynomial.leftModulus 0 * QuantumBlockEncoding.HermitePolynomial.rightModulus 0))
    (0 : Polynomial ℝ)
    (by omega)
    (by simp)
    (fun j hj => by simpa only [Polynomial.iterate_derivative_zero, Polynomial.eval_zero] using hleft j hj)
    (fun j hj => by simpa only [Polynomial.iterate_derivative_zero, Polynomial.eval_zero] using hright j hj)
  exact hne he

end QCBCompatPreflight.Case40.DAG

namespace QCBCompatPreflight.Case41.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_sp_pair_square : ∀ (a b : ℝ), QuantumBlockEncoding.RealAmplitudePreparation.pairNorm a b ^ 2 = a ^ 2 + b ^ 2 :=
by
  intro a b
  unfold QuantumBlockEncoding.RealAmplitudePreparation.pairNorm
  exact Real.sq_sqrt (add_nonneg (sq_nonneg a) (sq_nonneg b))

set_option maxHeartbeats 400000 in
theorem qcb_step_sp_last_bit_sum : ∀ {n : ℕ} (g : QuantumBlockEncoding.PrimitiveBasis (n + 1) → ℝ), (∑ w, g w) = ∑ b : QuantumBlockEncoding.PrimitiveBasis n, (g (Fin.snoc b 0) + g (Fin.snoc b 1)) :=
by
  intro n g
  rw [← (QuantumBlockEncoding.RealAmplitudePreparation.lastBasisEquiv n).symm.sum_comp]
  simp only [Fintype.sum_prod_type, QuantumBlockEncoding.RealAmplitudePreparation.lastBasisEquiv_symm_apply, Fin.sum_univ_two]

set_option maxHeartbeats 400000 in
theorem qcb_step_sp_marginal_square : ∀ {n : ℕ} (f : QuantumBlockEncoding.PrimitiveBasis (n + 1) → ℝ) (b : QuantumBlockEncoding.PrimitiveBasis n), QuantumBlockEncoding.RealAmplitudePreparation.marginal f b ^ 2 = f (Fin.snoc b 0) ^ 2 + f (Fin.snoc b 1) ^ 2 :=
by
  intro n f b
  exact qcb_step_sp_pair_square _ _

set_option maxHeartbeats 400000 in
theorem qcb_step_sp_root : ∀ {n : ℕ} (f : QuantumBlockEncoding.PrimitiveBasis (n + 1) → ℝ), QuantumBlockEncoding.RealAmplitudePreparation.normSq (QuantumBlockEncoding.RealAmplitudePreparation.marginal f) = QuantumBlockEncoding.RealAmplitudePreparation.normSq f :=
by
  intro n f
  unfold QuantumBlockEncoding.RealAmplitudePreparation.normSq
  simp_rw [qcb_step_sp_marginal_square]
  exact (qcb_step_sp_last_bit_sum (fun w => f w ^ 2)).symm

end QCBCompatPreflight.Case41.DAG

namespace QCBCompatPreflight.Case41.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ {n : ℕ} (f : QuantumBlockEncoding.PrimitiveBasis (n + 1) → ℝ), QuantumBlockEncoding.RealAmplitudePreparation.normSq (QuantumBlockEncoding.RealAmplitudePreparation.marginal f) = QuantumBlockEncoding.RealAmplitudePreparation.normSq f :=
by
  intro n f
  have pairSquare : ∀ (a b : ℝ), QuantumBlockEncoding.RealAmplitudePreparation.pairNorm a b ^ 2 = a ^ 2 + b ^ 2 := by
    intro a b
    unfold QuantumBlockEncoding.RealAmplitudePreparation.pairNorm
    exact Real.sq_sqrt (add_nonneg (sq_nonneg a) (sq_nonneg b))
  have lastBitSum : ∀ (g : QuantumBlockEncoding.PrimitiveBasis (n + 1) → ℝ),
      (∑ w, g w) = ∑ b : QuantumBlockEncoding.PrimitiveBasis n, (g (Fin.snoc b 0) + g (Fin.snoc b 1)) := by
    intro g
    rw [← (QuantumBlockEncoding.RealAmplitudePreparation.lastBasisEquiv n).symm.sum_comp]
    simp only [Fintype.sum_prod_type, QuantumBlockEncoding.RealAmplitudePreparation.lastBasisEquiv_symm_apply, Fin.sum_univ_two]
  unfold QuantumBlockEncoding.RealAmplitudePreparation.normSq
  simp only [QuantumBlockEncoding.RealAmplitudePreparation.marginal, pairSquare]
  exact (lastBitSum (fun w => f w ^ 2)).symm

end QCBCompatPreflight.Case41.Control0

namespace QCBCompatPreflight.Case41.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ {n : ℕ} (f : QuantumBlockEncoding.PrimitiveBasis (n + 1) → ℝ), QuantumBlockEncoding.RealAmplitudePreparation.normSq (QuantumBlockEncoding.RealAmplitudePreparation.marginal f) = QuantumBlockEncoding.RealAmplitudePreparation.normSq f :=
by exact QuantumBlockEncoding.RealAmplitudePreparation.normSq_marginal

end QCBCompatPreflight.Case41.Control1

namespace QCBCompatPreflight.Case42.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_la_equal_rows : ∀ {N : ℕ} (A : _root_.Matrix (Fin N) (Fin N) ℝ) (i j : Fin N), i ≠ j → ((A.updateRow j (A i)).updateRow i (A i)).det = 0 ∧ ((A.updateRow j (A j)).updateRow i (A j)).det = 0 :=
by
  intro N A i j distinct
  constructor
  · apply _root_.Matrix.det_zero_of_row_eq distinct
    simp [distinct.symm]
  · apply _root_.Matrix.det_zero_of_row_eq distinct
    simp [distinct.symm]

set_option maxHeartbeats 400000 in
theorem qcb_step_la_swapped_rows : ∀ {N : ℕ} (A : _root_.Matrix (Fin N) (Fin N) ℝ) (i j : Fin N), i ≠ j → ((A.updateRow j (A i)).updateRow i (A j)).det = -A.det :=
by
  intro N A i j distinct
  have swapEq : (A.updateRow j (A i)).updateRow i (A j) =
      A.submatrix (Equiv.swap i j) id := by
    ext row col
    by_cases hi : row = i <;> by_cases hj : row = j <;>
      simp_all [_root_.Matrix.updateRow_apply, _root_.Matrix.submatrix_apply,
        Equiv.swap_apply_def]
  rw [swapEq, _root_.Matrix.det_permute, Equiv.Perm.sign_swap distinct]
  simp

set_option maxHeartbeats 400000 in
theorem qcb_step_la_rotation_update : ∀ {N : ℕ} (A : _root_.Matrix (Fin N) (Fin N) ℝ) (i j : Fin N), i ≠ j → ∀ theta : ℝ, QuantumBlockEncoding.AdjacentGivens.rotateRows A i j theta = (A.updateRow i (Real.cos (theta / 2) • A i + (-Real.sin (theta / 2)) • A j)).updateRow j (Real.sin (theta / 2) • A i + Real.cos (theta / 2) • A j) :=
by
  intro N A i j distinct theta
  ext row col
  by_cases hi : row = i <;> by_cases hj : row = j <;>
    simp_all [QuantumBlockEncoding.AdjacentGivens.rotateRows, _root_.Matrix.updateRow_apply, sub_eq_add_neg]

set_option maxHeartbeats 400000 in
theorem qcb_step_la_unit_factor : ∀ theta : ℝ, Real.cos (theta / 2) * Real.cos (theta / 2) - (-Real.sin (theta / 2)) * Real.sin (theta / 2) = 1 :=
by
  intro theta
  nlinarith [Real.sin_sq_add_cos_sq (theta / 2)]

set_option maxHeartbeats 400000 in
theorem qcb_step_la_two_row_mix : ∀ {N : ℕ} (A : _root_.Matrix (Fin N) (Fin N) ℝ) (i j : Fin N), i ≠ j → ∀ (a b c d : ℝ), ((A.updateRow i (a • A i + b • A j)).updateRow j (c • A i + d • A j)).det = (a * d - b * c) * A.det :=
by
  intro N A i j distinct a b c d
  obtain ⟨sameI, sameJ⟩ := qcb_step_la_equal_rows A i j distinct
  have original : (A.updateRow j (A j)).updateRow i (A i) = A := by simp
  have swapDet := qcb_step_la_swapped_rows A i j distinct
  simp only [_root_.Matrix.det_updateRow_add, _root_.Matrix.det_updateRow_smul]
  rw [_root_.Matrix.updateRow_comm A distinct, _root_.Matrix.updateRow_comm A distinct]
  simp only [_root_.Matrix.det_updateRow_add, _root_.Matrix.det_updateRow_smul,
    sameI, sameJ, original, swapDet]
  ring

set_option maxHeartbeats 400000 in
theorem qcb_step_la_root : ∀ {N : ℕ} (A : _root_.Matrix (Fin N) (Fin N) ℝ) (i j : Fin N), i ≠ j → ∀ theta : ℝ, (QuantumBlockEncoding.AdjacentGivens.rotateRows A i j theta).det = A.det :=
by
  intro N A i j distinct theta
  rw [qcb_step_la_rotation_update A i j distinct theta, qcb_step_la_two_row_mix A i j distinct,
    qcb_step_la_unit_factor theta, one_mul]

end QCBCompatPreflight.Case42.DAG

namespace QCBCompatPreflight.Case42.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ {N : ℕ} (A : _root_.Matrix (Fin N) (Fin N) ℝ) (i j : Fin N), i ≠ j → ∀ theta : ℝ, (QuantumBlockEncoding.AdjacentGivens.rotateRows A i j theta).det = A.det :=
by
  intro N A i j distinct theta
  have sameI : ((A.updateRow j (A i)).updateRow i (A i)).det = 0 := by
    apply _root_.Matrix.det_zero_of_row_eq distinct
    simp [distinct.symm]
  have sameJ : ((A.updateRow j (A j)).updateRow i (A j)).det = 0 := by
    apply _root_.Matrix.det_zero_of_row_eq distinct
    simp [distinct.symm]
  have original : (A.updateRow j (A j)).updateRow i (A i) = A := by simp
  have swapEq : (A.updateRow j (A i)).updateRow i (A j) =
      A.submatrix (Equiv.swap i j) id := by
    ext row col
    by_cases hi : row = i <;> by_cases hj : row = j <;>
      simp_all [_root_.Matrix.updateRow_apply, _root_.Matrix.submatrix_apply,
        Equiv.swap_apply_def]
  have swapDet : ((A.updateRow j (A i)).updateRow i (A j)).det = -A.det := by
    rw [swapEq, _root_.Matrix.det_permute, Equiv.Perm.sign_swap distinct]
    simp
  have mix : ∀ (a b c d : ℝ),
      ((A.updateRow i (a • A i + b • A j)).updateRow j (c • A i + d • A j)).det =
        (a * d - b * c) * A.det := by
    intro a b c d
    simp only [_root_.Matrix.det_updateRow_add, _root_.Matrix.det_updateRow_smul]
    rw [_root_.Matrix.updateRow_comm A distinct, _root_.Matrix.updateRow_comm A distinct]
    simp only [_root_.Matrix.det_updateRow_add, _root_.Matrix.det_updateRow_smul,
      sameI, sameJ, original, swapDet]
    ring
  have eqRows : QuantumBlockEncoding.AdjacentGivens.rotateRows A i j theta =
      (A.updateRow i (Real.cos (theta / 2) • A i + (-Real.sin (theta / 2)) • A j)).updateRow j
        (Real.sin (theta / 2) • A i + Real.cos (theta / 2) • A j) := by
    ext row col
    by_cases hi : row = i <;> by_cases hj : row = j <;>
      simp_all [QuantumBlockEncoding.AdjacentGivens.rotateRows, _root_.Matrix.updateRow_apply, sub_eq_add_neg]
  have unitFactor : Real.cos (theta / 2) * Real.cos (theta / 2) -
      (-Real.sin (theta / 2)) * Real.sin (theta / 2) = 1 := by
    nlinarith [Real.sin_sq_add_cos_sq (theta / 2)]
  rw [eqRows, mix, unitFactor, one_mul]

end QCBCompatPreflight.Case42.Control0

namespace QCBCompatPreflight.Case42.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ {N : ℕ} (A : _root_.Matrix (Fin N) (Fin N) ℝ) (i j : Fin N), i ≠ j → ∀ theta : ℝ, (QuantumBlockEncoding.AdjacentGivens.rotateRows A i j theta).det = A.det :=
by exact QuantumBlockEncoding.AdjacentGivens.rotateRows_det

end QCBCompatPreflight.Case42.Control1

namespace QCBCompatPreflight.Case43.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_sp007_step_collapse : ∀ {B : Type u} [Fintype B] {n : ℕ} (U : QuantumBlockEncoding.SequentialBondPreparation.Stage B) (v : QuantumBlockEncoding.SequentialBondPreparation.BondState n B) (x : QuantumBlockEncoding.PrimitiveBasis (n + 1)) (b : B), QuantumBlockEncoding.SequentialBondPreparation.step U v (x, b) = ∑ a : B, U (x (Fin.last n), b) (0, a) * v (Fin.init x, a) :=
by
  intro B _ n U v x b
  simp [QuantumBlockEncoding.SequentialBondPreparation.step, _root_.Matrix.mulVec, dotProduct,
    Fintype.sum_prod_type, QuantumBlockEncoding.SequentialBondPreparation.freshZero]

set_option maxHeartbeats 400000 in
theorem qcb_step_sp007_transfer_root : ∀ {B : Type u} [Fintype B] [DecidableEq B] (U : ℕ → QuantumBlockEncoding.SequentialBondPreparation.Stage B) (K : ℕ → QuantumBlockEncoding.SequentialBondPreparation.Core B), (∀ (t : ℕ) (bit : Fin 2) (b a : B), U t (bit, b) (0, a) = K t (bit, b) a) → ∀ (boundary : B → ℂ) (n : ℕ) (x : QuantumBlockEncoding.PrimitiveBasis n) (b : B), QuantumBlockEncoding.SequentialBondPreparation.run U boundary n (x, b) = (QuantumBlockEncoding.SequentialBondPreparation.transfer K n x).mulVec boundary b :=
by
  intro B _ _ U K cleanColumns boundary n x b
  induction n generalizing b with
  | zero => simp [QuantumBlockEncoding.SequentialBondPreparation.run, QuantumBlockEncoding.SequentialBondPreparation.transfer]
  | succ n ih =>
    rw [QuantumBlockEncoding.SequentialBondPreparation.run, qcb_step_sp007_step_collapse]
    simp_rw [cleanColumns, ih]
    rw [QuantumBlockEncoding.SequentialBondPreparation.transfer, ← _root_.Matrix.mulVec_mulVec]
    rfl

end QCBCompatPreflight.Case43.DAG

namespace QCBCompatPreflight.Case43.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ {B : Type u} [Fintype B] [DecidableEq B] (U : ℕ → QuantumBlockEncoding.SequentialBondPreparation.Stage B) (K : ℕ → QuantumBlockEncoding.SequentialBondPreparation.Core B), (∀ (t : ℕ) (bit : Fin 2) (b a : B), U t (bit, b) (0, a) = K t (bit, b) a) → ∀ (boundary : B → ℂ) (n : ℕ) (x : QuantumBlockEncoding.PrimitiveBasis n) (b : B), QuantumBlockEncoding.SequentialBondPreparation.run U boundary n (x, b) = (QuantumBlockEncoding.SequentialBondPreparation.transfer K n x).mulVec boundary b :=
by
  have collapse : ∀ {B : Type u} [Fintype B] {n : ℕ} (U : QuantumBlockEncoding.SequentialBondPreparation.Stage B) (v : QuantumBlockEncoding.SequentialBondPreparation.BondState n B) (x : QuantumBlockEncoding.PrimitiveBasis (n + 1)) (b : B), QuantumBlockEncoding.SequentialBondPreparation.step U v (x, b) = ∑ a : B, U (x (Fin.last n), b) (0, a) * v (Fin.init x, a) := by
    intro B _ n U v x b
    simp [QuantumBlockEncoding.SequentialBondPreparation.step, _root_.Matrix.mulVec, dotProduct,
      Fintype.sum_prod_type, QuantumBlockEncoding.SequentialBondPreparation.freshZero]
  intro B _ _ U K cleanColumns boundary n x b
  induction n generalizing b with
  | zero => simp [QuantumBlockEncoding.SequentialBondPreparation.run, QuantumBlockEncoding.SequentialBondPreparation.transfer]
  | succ n ih =>
    rw [QuantumBlockEncoding.SequentialBondPreparation.run, collapse]
    simp_rw [cleanColumns, ih]
    rw [QuantumBlockEncoding.SequentialBondPreparation.transfer, ← _root_.Matrix.mulVec_mulVec]
    rfl

end QCBCompatPreflight.Case43.Control0

namespace QCBCompatPreflight.Case43.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ {B : Type u} [Fintype B] [DecidableEq B] (U : ℕ → QuantumBlockEncoding.SequentialBondPreparation.Stage B) (K : ℕ → QuantumBlockEncoding.SequentialBondPreparation.Core B), (∀ (t : ℕ) (bit : Fin 2) (b a : B), U t (bit, b) (0, a) = K t (bit, b) a) → ∀ (boundary : B → ℂ) (n : ℕ) (x : QuantumBlockEncoding.PrimitiveBasis n) (b : B), QuantumBlockEncoding.SequentialBondPreparation.run U boundary n (x, b) = (QuantumBlockEncoding.SequentialBondPreparation.transfer K n x).mulVec boundary b :=
by exact QuantumBlockEncoding.SequentialBondPreparation.run_eq_transfer

end QCBCompatPreflight.Case43.Control1

namespace QCBCompatPreflight.Case44.DAG
set_option maxHeartbeats 400000 in
theorem qcb_step_sp008_probability_bridge : ∀ {I : Type u} [Fintype I] (v : I → ℂ), (QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass v).re = ∑ i : I, Complex.normSq (v i) :=
by
  intro I _ v
  simp [QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass, Complex.normSq_apply,
    Complex.mul_re]

set_option maxHeartbeats 400000 in
theorem qcb_step_sp008_step_mass : ∀ {B : Type u} [Fintype B] [DecidableEq B] {n : ℕ} (U : QuantumBlockEncoding.SequentialBondPreparation.Stage B) (v : QuantumBlockEncoding.SequentialBondPreparation.BondState n B), U ∈ _root_.Matrix.unitaryGroup (Fin 2 × B) ℂ → QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass (QuantumBlockEncoding.SequentialBondPreparation.step U v) = QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass v :=
by
  intro B _ _ n U v hU
  have regroup : QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass (QuantumBlockEncoding.SequentialBondPreparation.step U v) =
      QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass ((QuantumBlockEncoding.SequentialBondPreparation.liftStage n U).mulVec (QuantumBlockEncoding.SequentialBondPreparation.freshZero v)) := by
    exact (QuantumBlockEncoding.SequentialBondPreparation.stepBasisEquiv n B).sum_comp
      (fun z => star (((QuantumBlockEncoding.SequentialBondPreparation.liftStage n U).mulVec (QuantumBlockEncoding.SequentialBondPreparation.freshZero v)) z) *
        ((QuantumBlockEncoding.SequentialBondPreparation.liftStage n U).mulVec (QuantumBlockEncoding.SequentialBondPreparation.freshZero v)) z)
  have padding : QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass (QuantumBlockEncoding.SequentialBondPreparation.freshZero v) = QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass v := by
    simp [QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass, QuantumBlockEncoding.SequentialBondPreparation.freshZero, Fintype.sum_prod_type]
  rw [regroup, QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass_mulVec _ _ (QuantumBlockEncoding.SequentialBondPreparation.liftStage_unitary n U hU), padding]

set_option maxHeartbeats 400000 in
theorem qcb_step_sp008_run_mass : ∀ {B : Type u} [Fintype B] [DecidableEq B] (U : ℕ → QuantumBlockEncoding.SequentialBondPreparation.Stage B) (boundary : B → ℂ), (∀ t : ℕ, U t ∈ _root_.Matrix.unitaryGroup (Fin 2 × B) ℂ) → ∀ n : ℕ, QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass (QuantumBlockEncoding.SequentialBondPreparation.run U boundary n) = QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass boundary :=
by
  intro B _ _ U boundary unitary n
  induction n with
  | zero => simp [QuantumBlockEncoding.SequentialBondPreparation.run, QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass, Fintype.sum_prod_type]
  | succ n ih => rw [QuantumBlockEncoding.SequentialBondPreparation.run, qcb_step_sp008_step_mass _ _ (unitary n), ih]

set_option maxHeartbeats 400000 in
theorem qcb_step_sp008_probability_root : ∀ {B : Type u} [Fintype B] [DecidableEq B] (U : ℕ → QuantumBlockEncoding.SequentialBondPreparation.Stage B) (initial : B), (∀ t : ℕ, U t ∈ _root_.Matrix.unitaryGroup (Fin 2 × B) ℂ) → ∀ n : ℕ, (∑ z : QuantumBlockEncoding.PrimitiveBasis n × B, Complex.normSq (QuantumBlockEncoding.SequentialBondPreparation.run U (QuantumBlockEncoding.SequentialBondPreparation.basisBoundary initial) n z)) = 1 :=
by
  intro B _ _ U initial unitary n
  rw [← qcb_step_sp008_probability_bridge, qcb_step_sp008_run_mass U _ unitary]
  simp [QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass, QuantumBlockEncoding.SequentialBondPreparation.basisBoundary]

end QCBCompatPreflight.Case44.DAG

namespace QCBCompatPreflight.Case44.Control0
set_option maxHeartbeats 400000 in
theorem root : ∀ {B : Type u} [Fintype B] [DecidableEq B] (U : ℕ → QuantumBlockEncoding.SequentialBondPreparation.Stage B) (initial : B), (∀ t : ℕ, U t ∈ _root_.Matrix.unitaryGroup (Fin 2 × B) ℂ) → ∀ n : ℕ, (∑ z : QuantumBlockEncoding.PrimitiveBasis n × B, Complex.normSq (QuantumBlockEncoding.SequentialBondPreparation.run U (QuantumBlockEncoding.SequentialBondPreparation.basisBoundary initial) n z)) = 1 :=
by
  have bridge : ∀ {I : Type u} [Fintype I] (v : I → ℂ), (QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass v).re = ∑ i : I, Complex.normSq (v i) := by
    intro I _ v
    simp [QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass, Complex.normSq_apply,
      Complex.mul_re]
  have massStep : ∀ {B : Type u} [Fintype B] [DecidableEq B] {n : ℕ} (U : QuantumBlockEncoding.SequentialBondPreparation.Stage B) (v : QuantumBlockEncoding.SequentialBondPreparation.BondState n B), U ∈ _root_.Matrix.unitaryGroup (Fin 2 × B) ℂ → QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass (QuantumBlockEncoding.SequentialBondPreparation.step U v) = QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass v := by
    intro B _ _ n U v hU
    have regroup : QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass (QuantumBlockEncoding.SequentialBondPreparation.step U v) =
        QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass ((QuantumBlockEncoding.SequentialBondPreparation.liftStage n U).mulVec (QuantumBlockEncoding.SequentialBondPreparation.freshZero v)) := by
      exact (QuantumBlockEncoding.SequentialBondPreparation.stepBasisEquiv n B).sum_comp
        (fun z => star (((QuantumBlockEncoding.SequentialBondPreparation.liftStage n U).mulVec (QuantumBlockEncoding.SequentialBondPreparation.freshZero v)) z) *
          ((QuantumBlockEncoding.SequentialBondPreparation.liftStage n U).mulVec (QuantumBlockEncoding.SequentialBondPreparation.freshZero v)) z)
    have padding : QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass (QuantumBlockEncoding.SequentialBondPreparation.freshZero v) = QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass v := by
      simp [QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass, QuantumBlockEncoding.SequentialBondPreparation.freshZero, Fintype.sum_prod_type]
    rw [regroup, QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass_mulVec _ _ (QuantumBlockEncoding.SequentialBondPreparation.liftStage_unitary n U hU), padding]
  have massRun : ∀ {B : Type u} [Fintype B] [DecidableEq B] (U : ℕ → QuantumBlockEncoding.SequentialBondPreparation.Stage B) (boundary : B → ℂ), (∀ t : ℕ, U t ∈ _root_.Matrix.unitaryGroup (Fin 2 × B) ℂ) → ∀ n : ℕ, QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass (QuantumBlockEncoding.SequentialBondPreparation.run U boundary n) = QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass boundary := by
    intro B _ _ U boundary unitary n
    induction n with
    | zero => simp [QuantumBlockEncoding.SequentialBondPreparation.run, QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass, Fintype.sum_prod_type]
    | succ n ih => rw [QuantumBlockEncoding.SequentialBondPreparation.run, massStep _ _ (unitary n), ih]
  intro B _ _ U initial unitary n
  rw [← bridge, massRun U _ unitary]
  simp [QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass, QuantumBlockEncoding.SequentialBondPreparation.basisBoundary]

end QCBCompatPreflight.Case44.Control0

namespace QCBCompatPreflight.Case44.Control1
set_option maxHeartbeats 400000 in
theorem root : ∀ {B : Type u} [Fintype B] [DecidableEq B] (U : ℕ → QuantumBlockEncoding.SequentialBondPreparation.Stage B) (initial : B), (∀ t : ℕ, U t ∈ _root_.Matrix.unitaryGroup (Fin 2 × B) ℂ) → ∀ n : ℕ, (∑ z : QuantumBlockEncoding.PrimitiveBasis n × B, Complex.normSq (QuantumBlockEncoding.SequentialBondPreparation.run U (QuantumBlockEncoding.SequentialBondPreparation.basisBoundary initial) n z)) = 1 :=
by
  intro B _ _ U initial unitary n
  have massOne := QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass_run_basisBoundary U initial unitary n
  have bridge : (QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass (QuantumBlockEncoding.SequentialBondPreparation.run U (QuantumBlockEncoding.SequentialBondPreparation.basisBoundary initial) n)).re =
      ∑ z : QuantumBlockEncoding.PrimitiveBasis n × B,
        Complex.normSq (QuantumBlockEncoding.SequentialBondPreparation.run U (QuantumBlockEncoding.SequentialBondPreparation.basisBoundary initial) n z) := by
    simp [QuantumBlockEncoding.SequentialBondPreparation.amplitudeMass, Complex.normSq_apply, Complex.mul_re]
  rw [← bridge]
  simpa using congrArg Complex.re massOne

end QCBCompatPreflight.Case44.Control1

