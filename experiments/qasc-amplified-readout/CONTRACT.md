# From a successful amplified branch to measurement error

Freeze 2027-01-02. This experimental Parts III–IV bridge combines the
[amplified output](../qasc-amplified-output/CONTRACT.md) with
[binary state testing](../quantum-foundations/trace-distance/CONTRACT.md).
Use their norms, register order, coherent iterate, squared fidelity,
channel semantics and unnormalized trace.

* For nonzero complex vectors define the trace-one dyad
  $\rho_x=xx^\dagger/\|x\|^2$. Prove positivity, normalization and
  idempotence. Compute $\operatorname{tr}(\rho_x\rho_z)=F(x,z)$ and
  $\rho_x\rho_z\rho_x=F(x,z)\rho_x$.
* Prove the square of the half trace distance between these states is
  $1-F(x,z)$. Bound the squared difference in any one binary outcome
  after a common CPTP map by the same number.
* With the exact hypotheses of the conditional amplified output theorem,
  let $x=Ab$ and $z$ be the nonzero accepted branch at any iterate $k$.
  Bound the absolute probability difference after the same map and test
  by $\varepsilon/\|Ab\|$. Do not supply nonvanishing of the target,
  positivity of the tolerance, fidelity estimates, gap identities or
  contraction bounds as new hypotheses.

The test acts on the output system, with no extra input reference.
The bound is conditional on success. It asserts no success rate,
implementation, gate count, sample complexity or noisy iteration result.
