# Semantic comparison

All five decoded statements match the frozen contract and the interface packet.
I checked the linked one-use conventions and definitions without consulting the
reference-sharp implementation. This review concerns statement meaning only.

The formalizer was `/root`, the decoder was `/root/decode40` and the independent
comparator was `/root/compare40`. All three are AI agents from the same model family.

## Shared experiment

One positive semidefinite joint input of trace one, possibly mixed, serves
both hypotheses. The system precedes the untouched reference. Both outputs
use the same flattening. The effect $E$ guesses the first channel with prior
$p$, and $I-E$ guesses the second with prior $1-p$. Each gain is the real
part of the trace of the effect times its output. Feasibility uses $p=1/2$.

## Verdicts

1. **`disturbance_channel` matches.** For $d\ge 2$ the sum uses $LXL^\dagger$
   over both flags of every ordered pair, including zero terms. The common
   scale is $1/\sqrt{3(d-1)}$. In $\sum L^\dagger L$ the unscaled off-diagonal
   terms contribute $(d-1)I$ and the differences contribute $2(d-1)I$,
   confirming the normalization. The claim includes positivity under every
   finite amplification and trace preservation on all matrices.
2. **`disturbance_marginal` matches.** The scalar pairing is
   $\operatorname{Tr}(\rho K^\dagger L)$ with $K=I$ first. It tests
   $\rho_{ji}$ for $i\ne j$ and $\rho_{ii}-\rho_{jj}$ up to scale.
   For every complex matrix, trace one together with all zero pairings is
   equivalent to $\rho=I/d$. Neither positivity nor Hermiticity is assumed.
3. **`disturbance_threshold` matches.** Identity comes first. Equal-prior
   perfection holds exactly for $r\ge d$, including equality. The quantifier
   includes $r=0$, where no trace-one input exists.
4. **`perfect_value` matches.** For two channels with $d,r>0$ and no added
   bound on $f$, one is an attained maximum exactly at $p=0$, at $p=1$,
   or under equal-prior feasibility. The endpoints permit a constant guess.
   This equivalence alone makes no claim of attainment below one.
5. **`sharp_reference` matches.** For $d\ge2$, $r>0$ and $0\le p\le1$,
   one attained maximum $a$ satisfies both classifications. It equals one
   exactly for either endpoint or $r\ge d$. The gap $1-a$ is strictly
   positive exactly for $0<p<1$ and $r<d$. No uniform gap is asserted.

## Verified SHA-256 digests

```text
3dddf49ad45bd248e135ebdd0830127f411515d19e5054238b9e3fb33cfdf384  CONTRACT.md
f27aca6d99694fd4c26566501b269a29cea3aaaaf9b322ec28d69ecffe92bf00  INTERFACES.md
1ed9c3f7791720ff4c21935a7a1f8b7880a43a181e596605a1438b6dc1c9e96e  decoded.md
```
