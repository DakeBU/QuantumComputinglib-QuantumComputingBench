# Independent decoding of the public Lean targets

An AI agent decoded the two JSON files below. The only additional mathematical inputs were the definitions in `TensorTrainCanonical.lean` (lines 18, 249–251 and 258–262) and `SequentialBondPreparation.lean` (line 29). The agent saw no proofs or reference descriptions and did not check provability in Lean.

| File | SHA-256 |
| --- | --- |
| `train/obligations.json` | `513bc8ba653bcb8f1bad146d0992c9a28bf402dee2de05bad4f2dd3037a0cf9f` |
| `dev/obligations.json` | `d40ab882db6d576f3e9b151213a404dcee90ab6401f8c7bf03e9fc2e8edaa1c5` |

All sizes are natural numbers, including zero. Write $[n]=\{i\in\mathbb N\mid i<n\}$ for `Fin n`. Matrix $1$ means the identity of the indicated size.

## Train

### Standalone root

Both of the following hold, with independent quantifiers.

1. For every $N,r$ and real $N\times r$ matrix $V$, if $V^\top V=I_r$, then $r\le N$.
2. For every $N,r$ and injection $e:[r]\to[N]$, there is a $j\in[N]$ with $e(i)\ne j$ for every $i\in[r]$ if and only if $r<N$. Also, if $r=N$, then $e$ is surjective.

### Dependencies and boundaries

- `dimension` is clause 1. It assumes orthonormal columns.
- `vacancies` says that for every such injection, $\lvert[N]\setminus e([r])\rvert=N-r$, with natural subtraction. This count gives both the existence test and the equal-size conclusion in `placement` (clause 2).
- `root` combines `dimension` and `placement`. The injection is arbitrary and independent of $V$. The count itself is intermediate.

For $r=0$, the empty family of columns qualifies and every position is vacant. At $N=r=0$ there is no vacant position and the empty injection is surjective. When $r>N$ there is no injection and no matrix satisfying the Gram condition.

## Dev

### Standalone root

For sizes $\ell,r,B$, let $A$ be a real matrix with rows $i\in[\ell]$ and columns $(s,j)\in[2]\times[r]$. Define the complex $2B\times B$ matrix $P$ by

$$
P_{(s,b),a}=
\begin{cases}
A_{a,(s,b)} & a<\ell\text{ and }b<r,\\
0 & \text{otherwise},
\end{cases}
\quad s\in[2],\quad a,b\in[B].
$$

For $\ell\le B$, let $Q$ keep all rows and the first $\ell$ columns of $P$ in order. For $v\in\mathbb C^\ell$, let $Ev\in\mathbb C^B$ agree with $v$ on $[\ell]$ and vanish elsewhere. A dagger denotes conjugate transpose. The root asserts all three claims.

1. For every $\ell,r,B$ with $\ell\le B$ and $r\le B$, and every such $A$ with $AA^\top=I_\ell$, one has $Q^\dagger Q=I_\ell$.
2. For every $\ell,r,B$ with $\ell\le B$ and $r\le B$, every such $A$ with $AA^\top=I_\ell$, and every $v\in\mathbb C^\ell$, the output $w=P(Ev)$ satisfies the complex equality
   $$
   \sum_{y\in[2]\times[B]}\overline{w_y}w_y
   =\sum_{i\in[\ell]}\overline{v_i}v_i.
   $$
3. With $\ell=r=1$ and $B=2$, there exists a real $1\times 2$ core $A$ satisfying $AA^\top=I_1$ for which the full padded matrix satisfies $PP^\dagger\ne I_4$.

### Dependencies and boundaries

- `active` is clause 1. It gives orthonormal columns for $Q$.
- `embed` says $P(Ev)=Qv$ for every $\ell,r,B$ with $\ell\le B$, every core $A$ and every complex $v$ of length $\ell$. It requires neither $r\le B$ nor row orthonormality. When $r>B$, only the coordinates with $b<B$ occur in $P$.
- `mass` (clause 2) uses `embed` to express the output through $Q$ and `active` to preserve the squared norm. The input need not be normalized.
- `failure` (clause 3) is independent. It concerns the product on the output space, $PP^\dagger$, and makes no assertion about $P^\dagger P$.
- `root` conjoins `active`, `mass` and `failure`. The embedding identity is intermediate.

At $\ell=0$, $Q$ has no columns and both sums vanish. At $\ell=B$, $Q=P$. The row condition cannot hold for $\ell>2r$, including $r=0<\ell$. If $B=0$, the two bounds in clauses 1 and 2 force $\ell=r=0$.
