# Additional boundary case

Frozen after the independent plan review and before formalizing its
counterexample. This is a separate consequence of the example in
[topology.md](topology.md). The earlier six-statement review excludes it.
Use the same scalar, test, channel and distance conventions. There are
no input assumptions. The recovery obstruction includes positive
complex-linear maps without requiring trace preservation.

```lean
theorem preserved_without_recovery :
    ∃ (ρ σ : Mat 2) (Φ : Process 2 2),
      ρ.PosSemidef ∧ σ.PosSemidef ∧ ρ.trace = 1 ∧ σ.trace = 1 ∧
      CP Φ ∧ TP Φ ∧ gap ρ σ = 1 / 2 ∧ gap (Φ ρ) (Φ σ) = gap ρ σ ∧
      Φ ρ * Φ σ ≠ 0 ∧
      ¬ ∃ R : Process 2 2, (∀ X, X.PosSemidef → (R X).PosSemidef) ∧
        R (Φ ρ) = ρ ∧ R (Φ σ) = σ
```

Keep the two off-diagonal entries equal to one quarter. Use diagonals
in the ratios three to one and one to three, respectively. Both states
are positive sums of a common rank-one term and half a basis projector.
Dephasing leaves their difference unchanged. Half of its trace norm is
one half. The outputs have overlapping support. Three times the first
output minus the second is positive, whereas the same input combination
has negative determinant. Any proposed positive linear recovery must
preserve the positivity of this combination.
