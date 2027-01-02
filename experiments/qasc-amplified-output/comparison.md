# Amplified output comparison

All four mathematical statements match the contract and the decoded reading.
The decoder's $B$ denotes the contract's $C$.

1. **`stopped_cost` matches.** Only the uniform mean is bounded. The initial
   value, $2k+1$ charge, continuation term, closed form and $4M$ bound agree
   for every natural cap, including zero.
2. **`success_ray` matches.** The same signal label selects input and output.
   A nonzero branch is a nonzero real multiple of $Cb$, with either sign
   allowed. No assumption excludes $Cb=0$.
3. **`output_quality` matches.** The induced Euclidean norm, positive scale,
   strict error margin and nonzero branch agree. Both the squared overlap
   equality and the infidelity bound $\epsilon^2/\|Ab\|^2$ are preserved.
4. **`certified_trial` matches.** The supplied lower bound gives the same
   ceiling and positive window. The mean includes zero branches. Its two
   bounds, the failure power and both cost conclusions hold for every cap.

## Scope and limits

The decoder leaves the cost exclusions implicit. The charge counts one
initial $U$ and one $U^\dagger$ and $U$ per round. Preparation, reflection,
round selection and certification are outside the count. Independent fresh
trials justify the probabilistic interpretation. The interface formalizes
the recurrence and failure power without a probability model.

This review compared the three texts and consulted linked definitions for
the action, sector and mean. It did not check proofs or run Lean. The AI
formalizer `/root`, AI decoder `/root/decode45` and AI comparator
`/root/compare45` belong to the same model family and may share blind spots.

## SHA-256 of reviewed files

```text
fe63b27a137faf0469a4b452a20ec230a65218cc7f15ce4220ab630a7dc30858  CONTRACT.md
3ee8a71edd3e6979599e7bd169b6f286d04cc5416f19feb19a48aa042f220ec3  INTERFACES.md
9fcec9393f427284ab365a2eb66466f0e0e75026b4a64e170ab3e6b1b8bef115  decoded.md
```
