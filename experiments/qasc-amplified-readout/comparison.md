# Amplified readout statement review

I read the contract first, then compared the interface and its independent decoding against it. I checked the relevant definitions in `OutputLayout.lean`, `ChannelLayout.lean` and `TestLayout.lean`, and the statement of `output_quality` in the amplified output interface. All four input hashes in the decoding match. This review covers statements only. I did not inspect proofs or follow transitive imports.

| Reviewed file | SHA-256 |
| --- | --- |
| `CONTRACT.md` | `b626d67ce5f90be9162eb8a8b1c1db83734d135004a0520eb764198cc312bc7d` |
| `INTERFACES.md` | `7eb426947b254ab6169488b504656cf982e85ed62ee1327b156d993ffa30c3d6` |
| `decoded.md` | `5a47b26a4bc52f11b0fd566382f7232fcdb1e17ac2d22239852a685ebc79e250` |

**No discrepancies found.** The dyad divides by the squared Euclidean norm. For nonzero inputs, `ray_state` gives positivity, unit trace and idempotence. Both identities in `ray_overlap` use the squared normalized overlap. The trace is unnormalized. The factor of one half in `pure_gap` applies before squaring the trace distance.

`readout_distance` bounds the squared absolute difference for one common output effect after one common complex-linear CPTP map. Finite references enter the definition of complete positivity only. The effect acts on the output alone.

`amplified_readout` retains every `output_quality` hypothesis through the nonzero branch at arbitrary $k$, adding only the channel and test conditions. The operator norm bound implies $\varepsilon\ge0$, and the strict margin then forces $Ab\ne0$. Neither fact, nor any fidelity, gap or contraction estimate, appears as an extra premise. The branch uses the same coherent run and system coordinate order. The final bound is unsquared, $\varepsilon/\|Ab\|$, conditional on success. It makes no claim about success probability, implementation, cost, sample complexity or noise.
