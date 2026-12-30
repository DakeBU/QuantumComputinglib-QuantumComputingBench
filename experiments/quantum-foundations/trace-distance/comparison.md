# Statement review

Agent compare30 compared the statement packet and reconstruction to the
[Chapter 1](https://cs.uwaterloo.ca/~watrous/TQI/TQI.1.pdf) and
[Chapter 3](https://cs.uwaterloo.ca/~watrous/TQI/TQI.3.pdf) sources
without the implementation. This is a statement review only.

The source-blind reconstruction recovers all five claims. I found no mismatch with the frozen scope. Two distinctions matter when reporting the result.

**Normalization.** `mass` agrees with Watrous (1.181) on square matrices. Watrous calls the full norm of a state difference its trace distance. `gap` is half that quantity. Equal priors therefore give success \((1+\mathrm{gap})/2\) and advantage \(\mathrm{gap}/2\) over random guessing.

**Binary discrimination.** `binary_optimum` captures Theorem 3.4 in both directions. For every pair of positive semidefinite trace-one matrices of the same size and every \(p\in[0,1]\), all binary measurements obey the bound and some projective measurement attains it. The effects \(E,I-E\) exhaust the choices. Positivity makes \(E\) Hermitian, so idempotence gives complementary orthogonal projections. Taking real parts preserves the pairing. Neither distinctness nor full rank is required.

`variational` retains the signed trace term for arbitrary Hermitian inputs. `gap_test` permits indefinite pairs of equal trace. Its explicit maximum is signed. The absolute version in the reconstruction follows by complementing the effect.

**Contraction.** Watrous (3.241) covers every input matrix. `positive_contraction` retains all positive trace-preserving complex-linear maps between independently sized spaces but restricts inputs to Hermitian matrices. `channel_contraction` follows for arbitrary Hermitian pairs, including unequal traces. Neither statement supplies the full induced norm identity or a channel discrimination result.

The packet permits dimension zero, which the reconstruction leaves implicit. No trace-one state exists there.
