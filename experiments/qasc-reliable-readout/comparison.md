# Independent AI statement review

I read the frozen contract before the interfaces and decoding, then checked the inherited sampling and cost conventions against the preceding contracts and definitions. All seven input digests in the decoding match.

## Critical issues

None found. The four statements agree with the contract and decoding.

- `median_bad` uses ascending counts at zero-based index $s$ among $2s+1$ entries. The length excludes the fallback zero. Ties count with multiplicity, and the absolute deviation test includes equality. Counts need no upper bound here.
- `exponential_count` iterates the finite Bernoulli count recurrence over independent groups. The moment is $(1+2q)^t$ for the same bad indicator. Arbitrary real weights and zero trials extend the algebraic identity beyond the sampling regime.
- `median_tail` bounds the actual sorted median event, including its lower bound zero. It requires positive sample size, a probability in $[0,1]$, and single-group tail at most $1/4$. No concentration premise appears.
- `reliable_estimator` uses the same clean block, normalized input, channel, effect and certified window $M=\lceil\alpha/(r-\varepsilon)\rceil$ throughout. The hypotheses include $\alpha>0$ and $\|A-\alpha U_{aa}\|_{\rm op}\le\varepsilon<r\le\|Ab\|_2$. The sampling parameter is the capped report probability. The target is the ideal readout. Exhaustion reports zero even at cap zero. With $n>0$, $\eta>0$ and $n\eta^2\ge1$, the radius $\varepsilon/r+(3/4)^N+\eta$, failure bound $(3/4)^j/2$ and expected query bound $4(2j+1)nM$ match, including $j=0$.

## Scope

The decoding leaves query exclusions implicit. Only calls to $U$ and $U^\dagger$ count. Preparation, reflection, random selection and certification are excluded. Product weights model fresh independent sampling. This AI comparison checks written statements only. It does not verify proofs, Lean elaboration, physical implementation or human agreement.

## SHA-256

```text
eceaa117dfd28f84b4564ce6af1fc36dc9d5efcbbf45ee9e20a3ac52b39d83f0  CONTRACT.md
d41323e1882371411f8eca7d5bb36d388196470883503c24f10c1085d89921a5  INTERFACES.md
09a6f1cbccbcaedeacb5905e0b29d4ef2a2ed55ff1354b610df871484002be57  decoded.md
```
