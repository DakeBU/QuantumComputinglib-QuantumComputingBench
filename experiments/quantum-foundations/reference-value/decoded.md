# Decoding the four statements

AI decoder `/root/decode38`

SHA256 of `INTERFACES.md`
`0d062589de9608b3773a3af275551418f1c35837b672c5863a3bfa3b9f1a1a16`

## Common setting

All dimensions $d,f,r,s$ are natural numbers. Each statement quantifies universally over its dimensions, two complex-linear maps $\Phi,\Psi\colon M_d(\mathbb C)\to M_f(\mathbb C)$ and a real prior $0\le p\le1$. Both maps are completely positive and trace preserving. Complete positivity means that extending the map by the identity on any finite reference preserves positive semidefiniteness. Trace preservation holds on every input matrix. The prior of $\Phi$ is $p$ and that of $\Psi$ is $1-p$.

For a reference of dimension $t$, the system index comes first. Write $Y_\Phi(X)$ for the output of $\Phi\otimes\mathrm{id}_t$ on $X$, and likewise for $\Psi$. In indices,

$$
[Y_\Phi(X)]_{(a,k),(b,\ell)}
=\left[\Phi\!\left((X_{(i,k),(j,\ell)})_{i,j}\right)\right]_{a,b}.
$$

The readout flattens the output and reference indices together using the same finite product equivalence for rows and columns. It keeps the reference available for measurement.

Let $O_t$ denote the set of attainable real success probabilities for one use with this reference. An element has the form

$$
p\,\operatorname{Re}\operatorname{Tr}(E Y_\Phi(X))
+(1-p)\,\operatorname{Re}\operatorname{Tr}((I-E)Y_\Psi(X)).
$$

Here $X$ ranges over all positive semidefinite matrices of trace one on $\mathbb C^d\otimes\mathbb C^t$, including mixed states. The same input is used for both maps. The joint output effect $E$ ranges over all $ft$-dimensional matrices with $E$ and $I-E$ positive semidefinite. Outcome $E$ guesses $\Phi$.

For any vector $v$ on the input and reference, put $X_v=vv^\dagger$ and

$$
R(v)_{ij}=\big[\operatorname{Tr}_{\mathrm{ref}}X_v\big]_{ij}
=\sum_{k=0}^{t-1}v_{ik}\overline{v_{jk}}.
$$

The rank is the complex matrix rank of this input marginal. For unit vectors it is the Schmidt rank. The unit condition is $\sum_{i,k}\overline{v_{ik}}v_{ik}=1$. Write

$$
S_t(v)=\frac{1+\left\|pY_\Phi(X_v)-(1-p)Y_\Psi(X_v)\right\|_1}{2},
\qquad
\|H\|_1=\operatorname{Re}\operatorname{Tr}|H|.
$$

This is the trace norm with the absolute value taken on the operator. For a unit vector the formula gives the optimal binary success probability for that input. The definition keeps the constant $1$ even for unnormalized vectors.

## 1. `same_value`

For every $v\in\mathbb C^d\otimes\mathbb C^r$ and $w\in\mathbb C^d\otimes\mathbb C^s$,

$$
R(v)=R(w)\quad\Longrightarrow\quad S_r(v)=S_s(w).
$$

Thus the entire input marginal determines the score. The hypothesis is equality of the marginal matrices, which is stronger than equality of their ranks. The vectors need not be unit vectors, and the reference dimensions can be unrelated. The statement compares scalar scores without identifying the two output spaces or tests.

## 2. `rank_ceiling`

For every real $b$,

$$
\big(\forall u\in O_r,\ u\le b\big)
\quad\Longleftrightarrow\quad
\Big(\forall v\in\mathbb C^d\otimes\mathbb C^d,\
\|v\|_2=1\ \land\ \operatorname{rank}R(v)\le r
\ \Longrightarrow\ S_d(v)\le b\Big).
$$

To bound every success probability at reference dimension $r$, it is necessary and sufficient to bound the scores of the indicated pure probes with reference dimension $d$. The rank restriction applies to the input marginal. This identifies the upper bounds of two sets and does not assert equality of the sets or attainment of $b$.

## 3. `budget_values`

For every $d>0$ and $0<r\le s$, there exist reals $a,b$ such that

$$
a=\max O_r,\qquad b=\max O_s,\qquad a\le b,\qquad
d\le r\ \Longrightarrow\ a=b.
$$

Each maximum belongs to its set, so an admissible input and test attain it. Increasing the reference dimension can only improve or preserve the optimum. It is constant from dimension $d$ onward. The statement permits earlier saturation and does not require a strict improvement at any dimension.

## 4. `saturation_witness`

For $d>0$, $r>0$ and every real $b$ already known to be the greatest element of $O_d$,

$$
b=\max O_r
\quad\Longleftrightarrow\quad
\exists v\in\mathbb C^d\otimes\mathbb C^d,\quad
\|v\|_2=1,\quad \operatorname{rank}R(v)\le r,\quad S_d(v)=b.
$$

A single optimal pure probe at reference dimension $d$ with sufficiently small marginal rank certifies saturation at $r$. Conversely saturation guarantees such a probe. The condition concerns existence, so other optimal probes may have larger rank. There is no hypothesis $r\le d$.

## Boundary cases and interpretation

- The first two statements allow zero dimensions. In the first, a zero-dimensional factor forces its vector to be zero. Equal marginals then force both vectors to vanish since $\operatorname{Tr}R(v)=\|v\|_2^2$. Both scores are $1/2$.
- In the second, if $d=0$ or $r=0$, then $O_r$ is empty. There is no qualifying unit vector on the right, since a unit vector has a trace-one marginal of positive rank. Both conditions hold for every real $b$.
- No positive output dimension is stated separately. When $d>0$ and $f=0$, trace preservation is impossible. For $r\ge d$ the rank restriction is automatic.
- At $p=0$ or $p=1$ a constant guess attains success one whenever there is an admissible input. Every unit probe then scores one. For an arbitrary vector at either endpoint the score is $(1+\|v\|_2^2)/2$.
- The definitions fix the tensor order, prior convention, and score normalization. I found no unresolved ambiguity. In particular, the budget specifies the dimension of the reference in $O_r$, while the witness uses a reference of dimension $d$ and a rank bound of at most $r$.
