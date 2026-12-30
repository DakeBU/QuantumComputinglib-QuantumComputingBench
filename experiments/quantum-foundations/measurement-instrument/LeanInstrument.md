# Mixed input and a recorded signal

This staged interface formalizes the finite [instrument calculation](README.md#from-a-coherent-tuple-to-a-state-update)
and connects two existing experimental consumers. It makes no new source
or publication claim. The input is a complex density matrix on a finite
system, with ordinary trace one. A column vector acts as a ket. The
outcome is recorded, while alternatives within the outcome are discarded.

## Contract

Use finite outcome and alternative types, with zero padding allowed.
For operators from input space to output space, set

$$
E_i=\sum_a K_{ia}^\dagger K_{ia},\quad
Y_i=\sum_a K_{ia}\rho K_{ia}^\dagger,\quad
p_i=\operatorname{Re}\operatorname{tr}(Y_i).
$$

Assume $\sum_i E_i=I$. Derive positivity of each branch and the
**complex** identity $\operatorname{tr}(E_i\rho)=\operatorname{tr}(Y_i)=p_i$.
Prove $0\le p_i\le1$, $\sum_i p_i=1$, the density property after
discarding the record, $p_i=0\iff Y_i=0$ and the density property of
$Y_i/p_i$ under $p_i>0$. An effect need not vanish when this input
gives zero probability. Never normalize a zero branch.

For a unitary on signal and system, fix any input signal $a$ and use
one Kraus operator per recorded signal $j$ with entries
$K_j[u,v]=U[jd+u,ad+v]$. Deduce completeness from unitarity.
Specialize the mixed result to the pure input $bb^\dagger$.
For $j=a$, recover the actual clean output $c$ from the
[exact consumer](../../qasc-ch9/ExactConsumer.lean), including
$Y_a=cc^\dagger$ and $p_a=\sum_i |c_i|^2$. Connect the positive branch
to the projector on the normalized vector. Use the
[existing pure-state lemma](../../qit-first-slice/FirstSlice.lean).

This contract excludes disturbance optimization, implementation costs,
unitary synthesis and mixed-state fidelity estimates. It does not turn
the underlying experimental modules into production dependencies.

## Auxiliary system

Allow any finite ancillary index set $R$. Replace each $K$ by
$K\otimes I_R$, keeping the system first. Prove that this acts as
the original branch tensored with the identity on product matrices,
and that the sum of effects is still the identity. Establish positivity
and total trace preservation on arbitrary joint inputs, including
entangled states. Product inputs alone would not establish this.

## Proof map and replay

| File | Check |
| --- | --- |
| [MixedInstrument.lean](MixedInstrument.lean) | Rectangular Kraus maps, positivity, complex trace, probabilities and conditioning |
| [ExtendedInstrument.lean](ExtendedInstrument.lean) | System-first tensor order and completeness with an arbitrary finite spectator |
| [SignalOperators.lean](SignalOperators.lean) | Column inner products of the full unitary, reindexed by the recorded signal and system |
| [SignalInstrument.lean](SignalInstrument.lean) | Recorded distribution and equality with the normalized pure projector on the accepted branch |
| [InstrumentChecks.lean](InstrumentChecks.lean) | A nonzero effect with zero weight and two implementations of the same effect with orthogonal outputs |

The index of the branch represents the classical record. There is no
separate matrix for the classical register. In the extension,
`extended_complete` and `discard_trace` give trace preservation even
for matrices without positivity. The positivity clause of
`extended_instrument` takes a positive semidefinite input.

The key distinction in the qubit checks is visible on input
$Q=|1\rangle\langle1|$. If the alternatives are the two coordinate
projectors, discarding their labels leaves $Q$ unchanged. Replacing
the second projector by $|0\rangle\langle1|$ returns
$|0\rangle\langle0|$. The aggregate effect is the identity in both cases.

Run from the repository root using the pinned toolchain.

~~~sh
lake build QuantumBlockEncoding.ConcreteSemantics Mathlib.Analysis.Matrix.PosDef \
  Mathlib.LinearAlgebra.Matrix.Kronecker Mathlib.Tactic.FinCases
lake env python3 -B experiments/quantum-foundations/measurement-instrument/check_instrument.py
~~~

The [runner](check_instrument.py) checks both input digests and compiles
the seven sources in a fresh directory with warnings treated as errors.
It then inspects all 23 public theorem roots in a new Lean process.
Only `propext`, `Classical.choice` and `Quot.sound` are permitted.
The separate repository gate checks production modules.
