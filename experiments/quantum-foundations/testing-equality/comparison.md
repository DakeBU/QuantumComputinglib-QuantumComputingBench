# Independent AI review of the six signatures

I compared the blind reading in `decoded.md` with `INTERFACES.md`, `CONTRACT.md` and the five earlier Lean files. **All six readings preserve the hypotheses and quantifier scopes.** This comparison covers the statements only.

The five testing definitions and their namespace, scopes and dimension variables match `TestLayout.lean` literally. The packet summarizes `ChannelLayout.lean` accurately. The complex-linear map may change dimension. TP preserves complex trace on every input and CP tests every finite reference type. The reconstruction drops the real-part symbol on traces of positive summands, whose traces are real.

| Signature | Comparison with the earlier result |
| --- | --- |
| `gain_zero_iff` | `gain_nonneg` has the same two positivity hypotheses after renaming. Neither factor needs an upper bound. |
| `saturate_iff` | As in `split_bound`, the test is given. Both product conditions concern that test. Input orthogonality is absent. |
| `mass_add_iff` | The binders match `difference_le`. Orthogonality characterizes equality for arbitrary positive summands. |
| `perfect_iff` | The binders match `binary_optimum`, including both unit traces and the closed prior interval. Only the left side quantifies over tests. Either endpoint suffices. |
| `positive_equality` | The map hypotheses match `positive_contraction`. In place of an arbitrary Hermitian input, the caller supplies orthogonal positive parts. The conclusion tests their images. |
| `channel_equality` | The binders match `channel_contraction` for any Hermitian pair. The existential covers the decomposition and the equivalence. The product uses the images of the parts, even when the original outputs overlap. |

The contract explains how to apply `positive_equality` to every valid decomposition. The channel signature itself supplies witnesses for one decomposition. The reconstruction states that existential claim without inferring uniqueness or recovery. I did not audit the new proofs or independently verify how the blind review was conducted.
