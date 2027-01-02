# Blind semantic comparison

All five statements match the frozen contract and the decoded reading. I found no discrepancy in hypotheses, quantifiers, operation order or conclusions.

| Contract item | Verdict | Basis |
| --- | --- | --- |
| 1. `reflection` | Match | Conjugation carries the mirror at $x$ to the mirror at $Ux$ for arbitrary $x,z$. Only $U$ must be unitary. |
| 2. `signed_amplitudes` | Match | Every round, including zero, compares complex amplitudes by multiplication. The selected coordinates use sines and the others use cosines. Both retain signs. |
| 3. `amplified_weight` | Match | Total weight remains one and the selected weight is $\sin^2((2k+1)\theta)$. Both endpoints are included even where a signed identity becomes vacuous. |
| 4. `known_weight` | Match | For $p>0$ the ceiling is at least one, so natural subtraction gives the specified $k$. Both bounds agree. The schedule uses $k+1$ forward calls and $k$ adjoint calls. |
| 5. `clean_sector` | Match | The same arbitrary signal label embeds the normalized system column and selects the output indices. The angle uses the squared norm of the actual clean output. No other sector is constrained. |

The decoder’s observations about zero rounds and endpoint states agree with the definitions and claims. The positive-weight guarantee excludes $p=0$.

## Scope and provenance

This comparison covers statements and the linked definitions of `applyVec`, `cleanInput` and `cleanOutput`. I did not inspect implementations or verify proofs. The signed statement avoids quotients, but its type alone cannot certify a proof technique. The call count follows from the literal recurrence. The inequality does not model implementation costs, input preparation or estimation of $p$.

The AI formalizer `/root`, decoder `/root/decode43` and comparator `/root/compare43` share a model family. Separate readings can share blind spots.

## Input SHA-256 digests

```text
f6fae35b7098fcdfce6331b91f2a28e7669fe89ffb954618a145eb928b6fdd11  CONTRACT.md
affbad9145061bcbba0ec7306d4e528113db4235421842f8fd99143168182dae  INTERFACES.md
b7ed2481da0e447a87a64fed2b2d879d214e668e456849303cf682a5bf7a549b  decoded.md
```
