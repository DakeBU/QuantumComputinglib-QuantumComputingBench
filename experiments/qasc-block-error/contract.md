# Accepted branch under a global operator error

Scope for the next two obligations in the
[Chapter 9 handoff](../qasc-ch9/result.md). Keep the original
[exact statement](../qasc-ch9/StatementSeal.md) and its source bindings
unchanged. This is an independent mathematical extension of that local
interface, with no new claim of coverage of a textbook statement.

* Fix $H=\mathbb C^{2^n}$ and $K=\mathbb C^{2^m}$ for $n,m\ge0$.
  The signal is the high index, including all workspace. Let $Jb$
  have $b$ in the first signal sector and zeros elsewhere. Use column
  action and inner products conjugate linear in the first argument.
* For the forward problem take a square unitary $U$ on $K\otimes H$, a unit
  vector $b$ on $H$, a square target $A$ on $H$, a positive real
  scale $\alpha$ and absolute error $\epsilon\ge0$. Require
  $\|A-\alpha J^\dagger UJ\|_{2\to2}\le\epsilon$ over **all** inputs.
  No promise $\|A\|\le\alpha$ is added. Distinguish this inequality
  from an error on $A/\alpha$.
* Derive the clean and rejected maps jointly. Give the two
  probabilities for the projective test $JJ^\dagger,I-JJ^\dagger$.
  Report scaled overlap, normalized fidelity (squared modulus) and
  representative distance when defined. Never normalize a zero vector.
  Count only fresh independent retries with one preparation, one
  application of $U$ and one measurement each.
* Derive a sharp joint envelope using only $\|Ab\|,\alpha,\epsilon$
  and the observed success probability when available. Separate
  universal achievability from constraints on a fixed matrix or
  register size. Include tests at zero, equality, exactness and
  saturation of the contraction bound.
* For a fixed target, decide whether a prescribed scaled clean output
  $y$ can come from **some** contraction $C/\alpha$ with the global
  error bound and $Cb=y$. This extension permits at least one signal
  qubit for dilation. It is independent of testing any particular $U$.
  The finite decision procedure takes Gaussian-rational data with
  denominators cleared. The aim is exact feasibility, including
  boundary equality. No synthesis cost or efficient oracle is assumed.

The [existing Lean consumer](../qasc-ch9/ExactConsumer.lean) defines
`cleanInput` and `cleanOutput` using `productIndex`, `basisKet` and
`applyVec`. Its `cleanOutput_eq_blockAction` uses the existing
`signalSystemBlockProjection`, and `exactConsumer` uses the zero branch,
positive scale and normalized input. Those interfaces determine the
ordering and exact specialization here. No production Lean declarations
are changed or loaded as axioms. The [diagonal experiment](../spw-diagonal/metrics.py)
uses population weights for a supplied diagonal plan. It cannot check a
general coherent residual from the individual column errors.
