import Contraction

/-! Metric laws on Hermitian inputs without a trace constraint. -/

namespace StateTesting
open Matrix FiniteChannel
open scoped ComplexOrder

variable {d f : Nat}

theorem mass_nonneg {H : Mat d} (h : H.IsHermitian) : 0 ≤ mass H := by
  obtain ⟨P,N,_,hp,hn,_,total,_⟩ := jordan h
  rw [total]
  exact add_nonneg (Complex.nonneg_iff.mp hp.trace_nonneg).1
    (Complex.nonneg_iff.mp hn.trace_nonneg).1

private theorem zero_of_trace {P : Mat d} (hp : P.PosSemidef) (ht : P.trace.re ≤ 0) :
    P = 0 := by
  obtain ⟨h,i⟩ := Complex.nonneg_iff.mp hp.trace_nonneg
  exact hp.trace_eq_zero_iff.mp (Complex.ext (le_antisymm ht h) i.symm)

theorem mass_zero_iff {H : Mat d} (h : H.IsHermitian) : mass H = 0 ↔ H = 0 := by
  constructor
  · intro hz
    obtain ⟨P,N,_,hp,hn,split,total,_⟩ := jordan h
    have p := (Complex.nonneg_iff.mp hp.trace_nonneg).1
    have n := (Complex.nonneg_iff.mp hn.trace_nonneg).1
    rw [split, zero_of_trace hp (by linarith only [hz,total,n]),
      zero_of_trace hn (by linarith only [hz,total,p]), sub_zero]
  · intro hz
    subst H
    exact le_antisymm (by
      simpa using difference_le (P := (0 : Mat d)) (N := (0 : Mat d))
        PosSemidef.zero PosSemidef.zero) (mass_nonneg h)

theorem gap_zero_iff {A B : Mat d} (ha : A.IsHermitian) (hb : B.IsHermitian) :
    gap A B = 0 ↔ A = B := by
  simp [gap, mass_zero_iff (ha.sub hb), sub_eq_zero]

private theorem reverse_le {A B : Mat d} (ha : A.IsHermitian) (hb : B.IsHermitian) :
    gap A B ≤ gap B A := by
  obtain ⟨P,N,_,hp,hn,h,total,_⟩ := jordan (hb.sub ha)
  have hr : A - B = N - P := by rw [← neg_sub B A, h, neg_sub]
  rw [gap, gap, total, hr, add_comm]
  exact div_le_div_of_nonneg_right (difference_le hn hp) (by norm_num)

theorem gap_symm {A B : Mat d} (ha : A.IsHermitian) (hb : B.IsHermitian) :
    gap A B = gap B A := le_antisymm (reverse_le ha hb) (reverse_le hb ha)

theorem triangle {A B C : Mat d} (ha : A.IsHermitian) (hb : B.IsHermitian)
    (hc : C.IsHermitian) : gap A C ≤ gap A B + gap B C := by
  obtain ⟨E,he,_,opt⟩ := (variational (ha.sub hc)).2
  have ab := (variational (ha.sub hb)).1 E he
  have bc := (variational (hb.sub hc)).1 E he
  simp only [gain_sub, trace_sub, Complex.sub_re] at opt ab bc
  unfold gap
  linarith only [opt,ab,bc]

theorem state_bounds {ρ σ : Mat d} (hρ : ρ.PosSemidef) (hσ : σ.PosSemidef)
    (tρ : ρ.trace = 1) (tσ : σ.trace = 1) :
    0 ≤ gap ρ σ ∧ gap ρ σ ≤ 1 := by
  have h := difference_le hρ hσ
  rw [tρ, tσ, Complex.one_re] at h
  unfold gap
  exact ⟨div_nonneg (mass_nonneg (hρ.isHermitian.sub hσ.isHermitian)) (by norm_num),
    by linarith only [h]⟩

theorem absolute_test {ρ σ : Mat d} (hρ : ρ.IsHermitian) (hσ : σ.IsHermitian)
    (t : ρ.trace = σ.trace) :
    (∀ E, IsTest E → |gain E ρ - gain E σ| ≤ gap ρ σ) ∧
    ∃ E, IsTest E ∧ E * E = E ∧ |gain E ρ - gain E σ| = gap ρ σ := by
  obtain ⟨bound, E, he, idem, opt⟩ := gap_test hρ hσ t
  constructor
  · intro F hf
    have h := (gap_test hσ hρ t.symm).1 F hf
    rw [gap_symm hσ hρ] at h
    exact abs_le.mpr ⟨by linarith only [h], bound F hf⟩
  · exact ⟨E, he, idem, by rw [opt, gap, abs_of_nonneg
      (div_nonneg (mass_nonneg (hρ.sub hσ)) (by norm_num))]⟩

end StateTesting
