# Independent semantic comparison

AI reviewer `/root/compare35`. I compared the local problem, the three
signatures and their linked definitions with the independent decoding by
`/root/decode35`. This review covers statements only. I read no proof bodies.

## Verdict

All three signatures match the problem and the decoding. The dimensions
and finite indices are typing data. The only channel premises are trace
preservation on every matrix and either the given Kraus action on every
matrix or complete positivity on all finite extensions.

`amplify` applies the channel once to the system at fixed reference indices.
`readout` reindexes both axes in system-first order. `Perfect` requires one
joint effect with positive complement and equal-prior success exactly one.
`Feasible` supplies the positive semidefinite trace-one input, allowing mixtures.

- `pure_iff` takes any unit vector. Its projector removes global phase.
  Tracing out the reference gives the system marginal used in every complex
  equation $\operatorname{tr}(\rho K_i^\dagger L_j)=0$.
- `dimension_iff` quantifies over all representing families. For each budget
  $r$, the rank bound applies to an existential input state $\rho$, without
  restricting the marginal of every successful mixture. Neither equivalence
  selects a preferred Kraus family or purification.
- `reference_bound` dispenses with the families. Dimension $d$ suffices
  whenever any finite reference works. The bound makes no claim of minimality.

Empty input or reference spaces admit no normalized joint state. At $r=0$,
the rank bound also rules out a trace-one witness.

## Separate qubit proposal

The proposed `qubit_separation` requires both maps of the same qubit pair
to be completely positive and trace preserving. It requires success at
dimension two and excludes every input and test at dimension one, including
mixed inputs. This captures the separation. Its existential conclusion
leaves the pair unspecified. The additional test still requires checking
the identity and the family $3Z/5, 4|0\rangle\langle1|/5, 4|1\rangle\langle0|/5$
as witnesses and deriving their separation via `dimension_iff`. The blind
decoding covered only the three signatures above.

## SHA-256 inputs

```text
536fbd2ab4c7581fcdf7eb4827e86c4ac45992740cf6f5a495cd4ae0400a71e2  CONTRACT.md
f3019f9b32281abef71b47f4f4018873a30a0cd4204e5bf4411927426fb260b8  INTERFACES.md
4f0d640b254ba3c8dc5500f2e3538868a45342cc8f60e0aa4b5b7bc7db2d8070  decoded.md
```
