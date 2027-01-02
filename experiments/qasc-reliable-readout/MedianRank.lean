import GroupLayout

namespace AmplifiedOutput

private theorem outlier_side {n m : ℕ} (hn : 0 < n) {target radius : ℝ}
    (bad : outlier n target radius m = true) :
    (∀ k ≤ m, outlier n target radius k = true) ∨
      (∀ k ≥ m, outlier n target radius k = true) := by
  have mono : Monotone (fun k : ℕ => (k : ℝ) / n - target) := by
    intro i j hij
    exact sub_le_sub (div_le_div_of_nonneg_right
      (Nat.cast_le.mpr hij) (Nat.cast_pos.mpr hn).le) le_rfl
  simp only [outlier, decide_eq_true_eq, le_abs'] at bad ⊢
  rcases bad with low | high
  · exact Or.inl fun _ hk => Or.inl ((mono hk).trans low)
  · exact Or.inr fun _ hk => Or.inr (high.trans (mono hk))

theorem median_bad {n s : ℕ} (hn : 0 < n) (target radius : ℝ)
    (xs : List ℕ) (h : xs.length = 2 * s + 1)
    (bad : outlier n target radius (middle s xs) = true) :
    s + 1 ≤ xs.countP (outlier n target radius) := by
  let ys := xs.mergeSort (· ≤ ·)
  have sorted : ys.SortedLE := List.sortedLE_mergeSort
  have perm : ys.Perm xs := List.mergeSort_perm _ _
  have len : ys.length = 2 * s + 1 := perm.length_eq.trans h
  have hs : s < ys.length := by omega
  have mid : middle s xs = ys[s] := by
    change ys[s]?.getD 0 = ys[s]
    rw [List.getElem?_eq_getElem hs]
    rfl
  rw [mid] at bad
  rw [← perm.countP_eq]
  rcases outlier_side hn bad with low | high
  · refine le_trans ?_ (List.take_sublist (s + 1) ys).countP_le
    rw [List.countP_eq_length.mpr ?_, List.length_take]
    · omega
    · intro k hk
      obtain ⟨i, hi, rfl⟩ := List.mem_take_iff_getElem.mp hk
      exact low _ (sorted.getElem_le_getElem_of_le (by omega))
  · refine le_trans ?_ (List.drop_sublist s ys).countP_le
    rw [List.countP_eq_length.mpr ?_, List.length_drop]
    · omega
    · intro k hk
      obtain ⟨i, _, rfl⟩ := List.mem_drop_iff_getElem.mp hk
      exact high _ (sorted.getElem_le_getElem_of_le (Nat.le_add_right s i))

end AmplifiedOutput
