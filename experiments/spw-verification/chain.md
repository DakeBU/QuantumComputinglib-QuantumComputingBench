# Exact ticket selection on a binary path

`ticket_chain.Chain` takes an ordered table of eight positive integers or
`Fraction` values per wire. It stores an immutable snapshot. For $n\ge 1$,
mask $s=\sum_{i=0}^{n-1}2^i s_i$ has weight

$$
w(s)=\prod_{i=0}^{n-1} t_i(4s_{i-1}+2s_i+s_{i+1}),
\qquad s_{-1}=s_n=0.
$$

The table index reads left, center, right. Selection compares wire 0 first.
For example the two-wire masks occur in order $0,2,1,3$.

## Four masses per cut

Let $d_i$ be the least common multiple of all eight reduced denominators in row
$i$. Set $A_i(j)=d_i t_i(j)$ and $D=\prod_i d_i$. A mask owns $D w(s)$
integer tickets, even if the total weight reduces to a fraction with a smaller
denominator.

For a pair $(a,b)=(s_{i-1},s_i)$ define $Q_i(a,b)$ as the sum of scaled
products from row $i$ onward over all completions. The right boundary gives
$Q_n(a,b)=\mathbf{1}_{b=0}$. Partitioning completions by the next bit gives

$$
Q_i(a,b)=\sum_{r=0}^1 A_i(4a+2b+r)Q_{i+1}(b,r).
$$

This proves the suffix recurrence by backwards induction. The left boundary
makes $T=Q_0(0,0)+Q_0(0,1)$ the exact ticket count. The attributes
`denominator`, `tickets` and `total` equal $D,T,T/D$ respectively.

## Intervals and selection

Split $[0,T)$ after $Q_0(0,0)$ tickets to choose the first bit. Before
choosing bit $i>0$, the last pair is $(a,b)=(s_{i-2},s_{i-1})$ and $P$
is the product of scaled factors through row $i-2$ (empty product one).
The current interval has length $P Q_{i-1}(a,b)$. The zero child takes its
first $P A_{i-1}(4a+2b)Q_i(b,0)$ tickets. The recurrence assigns the rest
to the one child. Choosing $r$ multiplies $P$ by $A_{i-1}(4a+2b+r)$,
preserving the interval invariant. After the last choice the external zero
fixes the last factor. Each leaf therefore has length $D w(s)$, also for
$n=1$.

`interval(s)` follows the mask and returns the two integer endpoints.
`weight(s)` divides their difference by $D$. `select(ticket)` follows the
unique child containing the ticket, taking the one child at equality with
the split. A uniform integer in $[0,T)$ thus selects $s$ with probability
$w(s)/(T/D)$. The caller supplies the ticket. Independent draws require
fresh randomness. One exact method draws $k=\lceil\log_2 T\rceil$ fair bits
and retries values at least $T$. Its expected cost is $k 2^k/T<2k$ bits
for $T>1$, and zero for $T=1$, with unbounded retries unless $T$ is a power of two. Reduction modulo $T$
can bias the result.

## Additive costs

For signed integer rows $c_i$ in the same indexing, `expect(costs)` computes
the normalized mean of the sum of local costs. Write $M_i$ for the suffix
sum weighted by both the scaled product and the sum of remaining costs.
With $M_n=0$ and $j_r=4a+2b+r$, distributing the cost of the first row gives

$$
M_i(a,b)=\sum_{r=0}^1 A_i(j_r)
  \big(M_{i+1}(b,r)+c_i(j_r)Q_{i+1}(b,r)\big).
$$

The result is $(M_0(0,0)+M_0(0,1))/T$. Indicator rows give the expected
number of wires measured in each basis. For the path labels in column
order `IZXYZIYX`, the X indicator row is `(0,0,1,0,0,0,0,1)`.

## Classical cost and evidence

Construction reads all $8n$ supplied entries and stores $8n$ scaled integers
and $4(n+1)$ suffix masses. Construction and each query use $O(n)$
arithmetic steps, including mask shifts and row access. A cost query snapshots its $8n$ inputs
and rolls four moment entries. Supplying the tables and randomness costs extra.

If each reduced numerator and denominator has at most $B$ bits, every
$d_i$ and $A_i(j)$ is at most $2^{8B}$ by bounding the LCM by a product.
There are at most $2^n$ completions. Thus $K=1+n(8B+1)$ bits suffice for
masses, endpoints and $D$. Storage can grow to $O(nK)$ bits for the chain.
With $C$ bits per cost magnitude, allow
$L=K+C+\lceil\log_2 n\rceil+1$ bits for signed moments. If $H(L)$ bounds
the bit cost of an arithmetic operation on such inputs, including GCD,
division, products and shifts, construction or a query costs $O(nH(L))$
bit operations, with $C=0$ outside the cost query. These are classical
arithmetic bounds for explicit inputs.

Run `python3 -B -m unittest -v test_ticket_chain` in this directory. The
tests compare against direct enumeration at small widths and check a
2048-wire product law analytically. This is executable evidence. Lean
verification, quantum preparation and measurement accuracy remain separate.
