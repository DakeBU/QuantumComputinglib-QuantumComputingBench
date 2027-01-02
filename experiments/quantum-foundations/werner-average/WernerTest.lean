import WernerBasis

namespace FiniteTwirl
open Matrix FiniteChannel
open scoped ComplexOrder

variable {G : Type} [Group G] [Fintype G] {d : Nat}

private theorem as_channel (U : G →* Mat d) (V : G →* Mat (d * d))
    (hv : ∀ g, V g = tensorSquare (U g)) (X : Mat (d * d)) :
    pairAverage U X = average V X := by
  simp only [pairAverage, average, LinearMap.coe_mk, AddHom.coe_mk, hv]

theorem pair_invariants (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (X : Mat (d * d)) :
    (pairAverage U X).trace = X.trace ∧
    (exchange d * pairAverage U X).trace = (exchange d * X).trace := by
  obtain ⟨V, hv, unitary, _⟩ := pair_representation U hu
  have tr (Y : Mat (d * d)) : (pairAverage U Y).trace = Y.trace := by
    rw [as_channel U V hv]
    exact (average_channel V unitary).2.1 Y
  have move : exchange d * pairAverage U X = pairAverage U (exchange d * X) := by
    simp only [pairAverage, Matrix.mul_smul, Matrix.mul_sum, ← Matrix.mul_assoc,
      exchange_commutes]
  exact ⟨tr X, by rw [move, tr]⟩

theorem werner_test (hd : 1 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1) :
    fourthMoment U = 2 ↔
      ∀ X : Mat (d * d), pairAverage U X = werner d X.trace (exchange d * X).trace := by
  obtain ⟨V, hv, unitary, _⟩ := pair_representation U hu
  have fixed (Y : Mat (d * d)) :
      pairAverage U Y = Y ↔
        ∀ g, tensorSquare (U g) * Y = Y * tensorSquare (U g) := by
    rw [as_channel U V hv, (average_projection V unitary Y).2]
    simp only [hv]
  rw [(fourth_moment_test hd U hu).2.1]
  constructor
  · intro criterion X
    have h : pairAverage U X ∈ pairSpan d := by
      rw [← criterion, ← fixed, as_channel U V hv X, as_channel U V hv]
      exact (average_projection V unitary X).1
    obtain ⟨t, s⟩ := pair_invariants U hu X
    simpa only [t, s] using (reconstruct hd _).mp h
  · intro formula X
    constructor
    · intro h
      exact (reconstruct hd X).mpr (((fixed X).mpr h).symm.trans (formula X))
    · intro h
      exact (fixed X).mp ((formula X).trans ((reconstruct hd X).mp h).symm)

theorem product_average (hd : 1 < d) (U : G →* Mat d) (hu : ∀ g, (U g)ᴴ * U g = 1)
    (hm : fourthMoment U = 2) (A B : Mat d) :
    pairAverage U (jointInput A B) = werner d (A.trace * B.trace) (A * B).trace := by
  obtain ⟨t, s⟩ := product_readout A B
  rw [(werner_test hd U hu).mp hm, t, s]

end FiniteTwirl
