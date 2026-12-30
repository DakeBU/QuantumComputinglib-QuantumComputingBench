# Statement reconstruction

Agent decode30 received the statement packet alone.

All matrices are finite-dimensional and complex. A test is an effect \(0\le E\le I\), with complementary outcome \(I-E\). Its gain on \(H\) is \(\operatorname{Re}\operatorname{Tr}(EH)\). Mass is the trace norm \(\|H\|_1=\operatorname{Tr}\sqrt{H^\dagger H}\), using the ordinary unnormalized trace. Gap is \(\tfrac12\|\rho-\sigma\|_1\).

Each of the first three claims bounds every test and guarantees that an orthogonal projection attains the bound. None identifies a particular optimizer or asserts uniqueness.

- **Variational.** For any Hermitian \(H\), the maximum gain is \((\|H\|_1+\operatorname{Tr}H)/2\), the sum of its positive eigenvalues. No positivity or trace constraint is imposed on \(H\).
- **Binary optimum.** For positive semidefinite trace-one states with prior probabilities \(p\) and \(1-p\), guessing \(\rho\) on outcome \(E\) and \(\sigma\) otherwise gives maximum average success probability \((1+\|p\rho-(1-p)\sigma\|_1)/2\). Both endpoint priors are allowed. With equal priors this becomes \((1+\mathrm{gap})/2\), so the advantage over random guessing is half the gap.
- **Gap test.** For Hermitian inputs of equal trace, the maximum signed gain difference, first input minus second, equals their gap. Complementing the test reverses the sign, so the absolute difference has the same maximum. For states this measures the largest difference in outcome probabilities. The claim also covers indefinite inputs without a probability interpretation.
- **Positive contraction.** Every positive trace-preserving complex-linear map between the indicated matrix spaces weakly decreases trace norm on Hermitian inputs. Complete positivity is unnecessary here.
- **Channel contraction.** Every completely positive trace-preserving map weakly decreases gap for any Hermitian pair, even with unequal traces. The statement concerns the map itself and does not explicitly quantify over reference systems or optimize over channel inputs.
