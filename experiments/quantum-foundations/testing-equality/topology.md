# Independent AI plan review

I checked the six statements in [the packet](INTERFACES.md) against
[the plan](CONTRACT.md) and the earlier testing and channel sources.
I found no mathematical defect. I did not inspect the new proofs or run Lean.

The five testing definitions agree with `TestLayout.lean`, including the
real trace pairing, half distance and assignment of the prior to the first
effect. `ChannelLayout.lean` uses complex linear maps, preservation of the
full trace on every input and positivity under every finite amplification.
Zero dimensions are allowed. The empty matrix has trace zero, so no state
of dimension zero satisfies the unit trace hypotheses.

For $A=UU^*$ and $B=VV^*$, cycling the trace gives
$\operatorname{Re}\operatorname{tr}(AB)=\|U^*V\|_F^2$.
Vanishing forces $U^*V=0$, hence $AB=0$. The converse follows by taking
the trace. The shortfall from $\operatorname{tr}P$ is the sum of the
pairings of $I-E$ with $P$ and $E$ with $N$. Both are nonnegative,
so equality forces exactly $EP=P$ and $EN=0$.

Step 3 concerns a difference of positive matrices, which may be indefinite.
Under mass equality the attained variational gain is
$\operatorname{tr}P$. Taking adjoints gives $PE=P$, so $PN=PEN=0$.
Conversely $PN=0$ gives $NP=0$, making $P+N$ the positive square
root of $(P-N)^2$. For the weighted states the trace sum is one.
The difference bound and attained binary optimum therefore make perfect
success equivalent to $p(1-p)\rho\sigma=0$, including both endpoints.

For any orthogonal positive decomposition, linearity and trace preservation
reduce mass equality to the same criterion on the positive images.
The earlier Jordan construction supplies the witnesses for the Hermitian
difference, and its separating effect gives orthogonality as above.
Channel positivity suffices once obtained from the channel hypotheses.
Cancelling the common factor of one half requires no trace constraint.
The final signature asserts existence. The preceding lemma covers every
such decomposition.

## Checks on the hypotheses

With $A=\operatorname{diag}(1,-1)$ and $B=I$, the pairing vanishes
although $AB\ne0$. In dimension one, $(E,P,N)=(2,2,1)$ and $(-1,1,2)$
each give gain $P$ without separation, showing why both bounds on $E$
matter. A scalar difference $i$ admits no positive decomposition.

Taking both scalar inputs equal to 2 and $p=1/2$ gives success one
despite overlap if normalization is dropped.
For unit scalar inputs, $p=2$ and $E=2/3$ do the same outside the prior
interval. The identity map with $P=N=1$ preserves mass despite a nonzero
product. For $P=1,N=0$, the trace-preserving map
$x\mapsto\operatorname{diag}(2x,-x)$ triples mass, while the positive
map $x\mapsto 2x$ doubles it. Both preserve the zero product.

For a case with overlap, take two qubit states with diagonals $(3/4,1/4)$
and $(1/4,3/4)$ and all off-diagonal entries $1/4$. Both determinants
are $1/8$. Dephasing preserves their difference and hence their gap,
although their outputs have nonzero product. A linear recovery would send
the first basis projector to $(3\rho-\sigma)/2$, whose determinant is
$-1/16$. Thus even positive recovery of this pair is impossible.
