# Repeated estimator

## Counts and medians

For natural counts \(k\), sample size \(n\), and real target \(u\) and radius \(R\), mark \(k\) bad iff \(|k/n-u|\ge R\), including equality. Division by zero returns zero. For real \(p\), `countMean` weights counts from \(n\) binary trials by multiplying weights \(1-p,p\) for failure and success. Zero trials give count zero. Write \(q=\text{tailRisk}(n,p,u,R)\) for the weighted bad indicator. `grouped` uses product weights across \(t\) groups, evaluating at the empty list when \(t=0\).

- **median_bad.** For every \(n>0\), natural \(s\), and list of \(2s+1\) naturals, if the ascending entry at zero-based index \(s\) is bad, at least \(s+1\) entries are bad. The missing-entry default zero is unused.
- **exponential_count.** For all natural \(n,t\) and real \(p,u,R\), the grouped mean of \(3^B\), where \(B\) counts bad groups, equals \((1+2q)^t\). This identity allows weights outside the probability range.
- **median_tail.** If \(n>0\), \(0\le p\le1\), and \(q\le1/4\), then for every natural \(s\), the probability of a bad median among \(2s+1\) independent binomial counts lies in \([0,(3/4)^s/2]\).

## reliable_estimator

For arbitrary natural dimensions \(d,s,f\), take complex \(d\times d\) matrix \(A\), unitary \(U\) of dimension \(sd\), signal index \(a<s\), and unit vector \(b\in\mathbb C^d\). Assume real \(\alpha>0\), \(\|A-\alpha U_{aa}\|_{op}\le\varepsilon<r\le\|Ab\|_2\), using the signal block at \(a\). Allow any complex-linear completely positive trace-preserving matrix map \(\Phi:d\to f\) and effect \(0\le E\le I_f\).

Set \(M=\lceil\alpha/(r-\varepsilon)\rceil\) and \(g(x)=\operatorname{Re}\operatorname{tr}(E\Phi(xx^*/\|x\|_2^2))\), with zero density at zero. Let \(x_k\) be the signal-\(a\) restriction of `run` at step \(k\) from `cleanInput a b` with that signal sector marked. Write \(h_k=\|x_k\|_2^2\). Starting with \(\theta_0=C_0=0\), average uniformly over \(0\le k<M\) to obtain

\[
(\theta_{m+1},C_{m+1})=\operatorname{avg}_k\big(h_k g(x_k)+(1-h_k)\theta_m,\;2k+1+(1-h_k)C_m\big).
\]

For all natural \(N,j\) (including zero), natural \(n>0\), and real \(\eta>0\) satisfying \(n\eta^2\ge1\), take \(2j+1\) independent groups of \(n\) Bernoulli reports with parameter \(\theta_N\). The probability that their median frequency differs from \(g(Ab)\) by at least \(\varepsilon/r+(3/4)^N+\eta\) lies in \([0,(3/4)^j/2]\). Total expected calls satisfy \((2j+1)nC_N\le4(2j+1)nM\).

## Input SHA-256 digests relative to experiments/

```text
d41323e1882371411f8eca7d5bb36d388196470883503c24f10c1085d89921a5  qasc-reliable-readout/INTERFACES.md
e0ad1fc0514a3669dac8c8f4e9beb2abd2dd56400597984338bd25850e59d4da  qasc-capped-estimator/EstimatorLayout.lean
91b0c0d702c5c1c758c536bf30be68049d62edff53aafdc32d09bea9616e22d0  qasc-amplified-output/OutputLayout.lean
853dd8e5a122bdb2b2880bcea2a2c590c22a20bf3c6d55a2235950e9a5267d9e  qasc-amplified-readout/ReadoutLayout.lean
031007f4a1bc0f5df07788d51c5ab2e79421b748bfa3e15695e5afa9b906cc99  qasc-random-window/WindowLayout.lean
2d422aeef6aa6168a18c4c063250e971602e3b6a96a7051850303d02225ec013  quantum-foundations/trace-distance/TestLayout.lean
4d1ba9c3e0ed22483225915f91f28f9bab2e972ee7692b7d0b08b84b39cf3802  quantum-foundations/channels/ChannelLayout.lean
```
