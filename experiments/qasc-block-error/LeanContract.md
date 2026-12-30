# Staged Lean contract for the measured block

This is a formalization of the forward part of the
[local experiment](contract.md). The starting point is the
[exact consumer](../qasc-ch9/ExactConsumer.lean) at SHA-256
`cc07aed9366c36ff665e5d52d9d0b97baab399a90fcc7e681884d4a9d984e412`.
The existing [source seal](../qasc-ch9/StatementSeal.md) is unchanged.
No additional textbook coverage or canonical admission is claimed.

## Inputs and required conclusions

Use finite signal and system dimensions $s,d$, sector $a:\mathrm{Fin}\ s$
and index $ad+i$ throughout. For qubits take $s=2^m$, $d=2^n$ and
$a=0$. Work over the complex numbers with column action. The inner
product conjugates its first argument.

* The input $b$ has squared Euclidean norm one. The full matrix $U$
  belongs to the standard unitary group on $sd$ coordinates.
* The matrix $B$ is the existing signal-system projection of $U$.
  Require $\|A-\alpha B\|_{2\to2}\le\epsilon$ for a positive real
  $\alpha$. The nonnegative error is absolute in the units of $A$.
  The norm bound itself implies $\epsilon\ge0$.
* Read $c$ from the existing clean output, $x=Ab$, $y=\alpha c$,
  $r=\|x\|$ and $p=\sum_i|c_i|^2$. The rejected coordinates are the
  complement of the sector image.

The required Lean conclusions are conservation of accepted plus
rejected weight, $p\le1$, Euclidean output error at most $\epsilon$, and

$$
\left(\frac{\max(0,r-\epsilon)}{\alpha}\right)^2\le p\le
\min\left(1,\left(\frac{r+\epsilon}{\alpha}\right)^2\right).
$$

Under $\epsilon<r$, prove positive success and

$$
1-\frac{|\langle x,y\rangle|^2}{\|x\|^2\|y\|^2}
\le \frac{\epsilon^2}{r^2}.
$$

No division by a zero branch enters the conditional conclusion.
No bound on $\|A\|$ beyond what follows from the hypotheses is assumed.
Fidelity uses the squared pure-state convention.

## Evidence boundaries

The probability argument needs unitarity on the entire clean input,
including all residual coordinates. The error argument needs a global
operator bound first, then the branch action identity and a vector
norm estimate. The fidelity argument uses the same two vectors.
Changing any of these into extra premises would weaken the contract.
In particular a norm on an unbundled function space could measure the
maximum entry and would not implement the required operator bound.

The [retry contract](RetryContract.md) separately counts attempts
under fresh preparation. Fixed-output completion, mixed inputs, synthesis
and optimality of the scalar bounds stay outside this consumer target.
No source binder, graph admission, publication record or test set is
modified by the staged proofs.

## Reproduce the Lean checks

From the repository root with the pinned toolchain and its dependencies, run

~~~sh
lake build QuantumBlockEncoding.ConcreteSemantics
lake env python3 -B experiments/qasc-block-error/check_lean.py
~~~

The [runner](check_lean.py) verifies the upstream file digest, compiles
the ten files in dependency order into a fresh temporary directory,
treats warnings as errors and checks the printed axiom lists of twelve
named roots against `propext`, `Classical.choice` and `Quot.sound`.
This focused command is separate from the repository-wide Lean gate.

## Proof map

| File | Contribution |
| --- | --- |
| [CleanProbability.lean](CleanProbability.lean) | Inject the input into the clean coordinates. Use $U^\dagger U=I$ on that vector and partition the weights by the sector image and its complement. |
| [ApproximateConsumer.lean](ApproximateConsumer.lean) | Derive $\|B\|\le1$ and $\|A\|\le\alpha+\epsilon$. Apply the global error operator to the input and use the reverse triangle inequality for the probability interval. |
| [ConditionalGeometry.lean](ConditionalGeometry.lean) | Bound the two-vector Gram determinant, then optimize the observed fidelity bound over the allowed scaled output norm. |
| [JointGeometry.lean](JointGeometry.lean) | Connect the complex overlap to the distance of the actual normalized representatives and to squared fidelity. |
| [ConditionalConsumer.lean](ConditionalConsumer.lean) | Apply both geometry results to the clean action. In the observed case, use $\|y\|=\alpha\sqrt p$ and cancel the positive scale before comparing normalized vectors. |
| [MeasuredChecks.lean](MeasuredChecks.lean) | Check coherent addition, cancellation at equality, a scale below the target norm and a phase flip. |

The [fresh-trial extension](RetryContract.md) adds the stopping law,
the contrast with two recycling protocols and the application to the
accepted branch. Its four audited roots are included in the same replay.

The projection is a function of two finite indices. Applying
`Matrix.of` to it **before** scaling selects the matrix structure
without changing any entry. The scope `Matrix.Norms.L2Operator`
selects the induced Euclidean norm. `WithLp.toLp 2` views vectors
with that same geometry. In the coherent addition check each column
has norm one, but their sum has squared norm four on input weight two.
An entrywise or per-column error check would miss this failure.

The formalization also supplies two refinements of the required bounds.

* Under the strict margin, `conditionalConsumer` minimizes the overlap
  lower bound at $t=\min(\alpha,\sqrt{r^2-\epsilon^2})$. Its squared
  value is a lower bound on fidelity even when the cap binds.
* With $r>0$ and $p>0$, `observedConsumer` needs no strict margin.
  It bounds squared representative distance and fidelity jointly.
  A sign flip has squared distance four and squared fidelity one.

The proofs use the shared experimental consumer directly and leave its
source bindings intact. The declarations here are staged outside the
production graph. Source review, integration, publication and reader
approval remain separate.
