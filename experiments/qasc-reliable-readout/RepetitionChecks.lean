import ReliableEstimate

namespace AmplifiedOutput

example : middle 2 [100, 0, 3, 4, 3] = 3 := by
    unfold middle
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide
example : middle 1 [2, 0, 2] = 2 := by
    unfold middle
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide

example : medianRisk 0 1 (1 / 4) 0 1 = 1 / 4 := by
  have a : middle 0 [0] = 0 := by
    unfold middle
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide
  have b : middle 0 [1] = 1 := by
    unfold middle
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide
  norm_num [medianRisk, grouped, countMean, outlier, a, b]

example : medianRisk 1 1 (1 / 4) 0 1 = 5 / 32 := by
  have a : middle 1 [0, 0, 0] = 0 := by
    unfold middle
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide
  have b : middle 1 [0, 0, 1] = 0 := by
    unfold middle
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide
  have c : middle 1 [0, 1, 0] = 0 := by
    unfold middle
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide
  have d : middle 1 [1, 0, 0] = 0 := by
    unfold middle
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide
  have e : middle 1 [0, 1, 1] = 1 := by
    unfold middle
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide
  have f : middle 1 [1, 0, 1] = 1 := by
    unfold middle
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide
  have g : middle 1 [1, 1, 0] = 1 := by
    unfold middle
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide
  have h : middle 1 [1, 1, 1] = 1 := by
    unfold middle
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide
  norm_num [medianRisk, grouped, countMean, outlier, a, b, c, d, e, f, g, h]

end AmplifiedOutput
