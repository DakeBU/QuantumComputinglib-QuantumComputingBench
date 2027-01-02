# Proof dependencies and alternative arguments

## Independent plan

AI agent `/root/twirlplan42` derived the projection and commuting-eigenvector
steps without the implementation. The proposed converse takes a nonzero
proper invariant orbit span $W$. Unitarity makes the orthogonal projection
onto $W$ commute with the representation. It cannot be both fixed and equal
to $(\dim W/d)I$. The checked converse uses the image of a twirled
rank-one matrix and avoids choosing a projection.

Another independent route applies the trace formula to $E_{jk}$ and
evaluates the $(i,\ell)$ entry. It gives

$$
\frac1{|G|}\sum_g (U_g)_{ij}\overline{(U_g)_{\ell k}}
  =\frac{\delta_{i\ell}\delta_{jk}}{d}.
$$

The $d^2$ nonzero orthogonal coefficient functions are linearly independent
in $\mathbb C^G$. The checked route uses Choi rank, which also gives the
precise possible Kraus lengths for an arbitrary map with the trace formula.

## Checked routes

| Step | Inputs used together |
| --- | --- |
| [Channel](AverageChannel.lean) | Finite enumeration, square root scaling, Kraus positivity and cyclic trace |
| [Projection](AverageChannel.lean) | Left multiplication bijection, representation product, unitarity and normalization |
| [Orbit criterion](OrbitSpan.lean) | Complex eigenvalue existence, invariant eigenspace, commutation, trace preservation, nonzero norm and rank-one image |
| [Length and group bound](GroupBound.lean) | Action on units, full-rank positive Choi matrix, finite Kraus criterion and group enumeration |

The two routes share the orientation of the action and the Choi indexing
risk. Left multiplication must reindex the entire group including any
repeated representing matrices. No quotient by the kernel is taken.
The indices $(i,j)$ and $(\ell,k)$ in the independent calculation use
output before input, as does the compiled Choi matrix. Only the last
three claims assume positive dimension.

The graph follows compiled values from both the projection theorem and
the group bound. It distinguishes type references from proof references
and stops at imported modules. Only the checked routes are Lean claims.
