# Character mixing comparison

All six decoded statements agree with the contract and the Lean interfaces.
I found no change in hypotheses, quantifiers, normalization or conclusions.

The action is an ordinary unital representation of a finite group with
$U_g^*U_g=I$. Its kernel may be nontrivial. The average counts every group
element, including those with identical matrices. The Choi matrix is
unnormalized, with the output index first. The decoder's $R_\Phi$ is the
contract's $D_\Phi=J_\Phi-I_{d^2}/d$, and $m(U)=S$.

1. **Average purity** gives $S/|G|$ for every dimension.
2. **Centered trace** subtracts one for every trace-preserving complex
   linear map when $d>0$. No positivity assumption appears.
3. **Zero residual** is equivalent to $\Phi(X)=(\operatorname{tr}X/d)I_d$
   for all inputs. The map may be any square complex linear map.
4. **Mixing defect** gives $S/|G|-1$ when $d>0$. As in 1 and 2, the squared
   Frobenius norm is expressed as a trace in $\mathbb C$.
5. **Character criterion** equates spanning by the orbit of every nonzero
   vector over $\mathbb C$ with $S=|G|$ in $\mathbb R$ when $d>0$.
6. **Strict group bound** assumes that same orbit condition and $d>1$,
   yielding the strict inequality $d^2<|G|$.

At $d=0$, only 1 and 3 apply. Total division makes 3 meaningful, and
vacuous orbit spanning would invalidate 5 since $S=0<|G|$. At $d=1$ the
trivial group attains equality in the size comparison, explaining the
restriction in 6. The statements make no claims about projective actions,
channel discrimination or rates.

## Review scope

An AI reviewer compared the three files below and checked the relevant
definitions in `TwirlLayout.lean` and `ChannelLayout.lean`. This was a
statement-level comparison. No human sign-off is implied. The reviewer
did not inspect proof bodies, repository history or external sources.

## SHA-256 of reviewed inputs

```text
1a622db42bc5fdceabb67de044e018ea3ae3d171eb98dd5f7531deb2bf9bdb7f  CONTRACT.md
623d6407f6944d3ab4cf0c48c1eae51856982cb20f5acfb6cc7215e6afaa65f7  INTERFACES.md
b18cb8025d9bf066d2971dec843d8e0ddc736af015684287c051db494a21978d  decoded.md
```
