# What an explicit band query costs

This Python experiment implements the [charged-access research route](../../website/research/state-preparation-wiki.json)
for two representations of the first row of a cyclic band matrix. It emits
the query itself, then uses it to decide whether a row has a neighbor in
a specified set of columns. The application makes the inverse, final check
and cost of a negative result visible.

From the repository root, use Python 3.11+ with the standard library.

~~~sh
python -B -m unittest discover -s experiments/spw-no-qram -v
python -B experiments/spw-no-qram/examples.py
~~~

From this directory, for example, run

~~~python
from access import compile_access
from search import Detector, workload

a = compile_access(8, 6, affine=(5, 9))
assert a.column(0, 254) == 7
controlled_inverse = a.circuit("line", controlled=True, adjoint=True)
d = Detector(a, row=254, mask=255, pattern=7)
assert d.exact_classical()
one_shot = d.trial(3, "all")
report = workload([(d, 3)], g=6, bits=2)
~~~

## Interface and evidence

Take $n\ge1$, $0\le k\le n$, $N=2^n$ and $r=2^k$. All words have $n$
little-endian bits and arithmetic wraps modulo $N$. Each valid slot
$s<r$ denotes one neighbor. The high $n-k$ bits of its input are zero.
For a permutation $F$ of **all** labels the gate list acts as

$$
|x,y,0\rangle \longmapsto |F(x)+y,y,0\rangle .
$$

The optional control is preserved. At zero it disables the entire map.
The reverse list of logical gates sends the first word $z$ to $F^{-1}(z-y)$.
No matrix values or amplitudes are supplied by this address map.

| Wires from low to high | Role |
| --- | --- |
| $0$ through $n-1$ | Address overwritten in place |
| $n$ through $2n-1$ | Preserved row |
| $2n$ through $3n-1$ | Clean temporary word or conjunction scratch |
| $3n$ | Clean carry |
| $3n+1$ | Clean extra wire for controlled CCX |
| $3n+2$ | External control, or flag in the application |

The target matches the [local definition](../../QuantumBlockEncoding/BandedSparseAccess.lean)
`BandedSparseAccess.accessEquiv_apply`. The valid-slot restriction is
`accessEquiv_clean_slot`. Both presuppose a permutation. The [three-bit
witness](../../QuantumBlockEncoding/BandedSparseAccessPrimitive.lean)
`primitiveAccess3_cleanAction` uses XOR with 3 and seven wires. The
full eight-entry test checks that action with a different implementation
and allocation. The compiler here has no Lean refinement proof. Its
Clifford+T counts use the existing [gate lowering](../phase-gradient/gates.py),
a separate basis from the [Lean primitive compiler](../../QuantumBlockEncoding/ModularAdder3.lean).
The printed paper bounds, a paper-specific compiler and lower-bound source
audit stay open. The following derivations describe the Python traces.

## Two ways to supply the permutation

**Explicit array.** Supply $r$ distinct offsets. Any duplicate would map
orthogonal slot states to the same state at a fixed row and so cannot
use this clean in-place interface. [Close each path separately](sparse.md)
to complete the permutation. This uses $r-c$ label transpositions, with
$c$ the number of cycles already present. Reuse the [address swap
compiler](../lcu-workspace/alignment.py) for the actual gates. All
unspecified labels outside the support are fixed. This implementation
can still cost $O(rn^2)$ logical gates and stores the list explicitly.

**Affine formula.** Supply two words $m,b$ with $m$ odd. Set $F(x)=mx+b$.
Oddness gives a unique inverse multiplier modulo $N$ and distinct columns.
For each set bit $j$ of $m$, add the low $n-j$ input bits into positions
$j$ through $n-1$ of the temporary word. Thus the temporary output is
$mx$. Swap the two words using three CX gates per bit. Reverse the
accumulator for $m^{-1}$ to subtract $m^{-1}(mx)=x$ from the temporary
word. The input now holds the product and the temporary word is clean.
For nonzero $b$, write it with X gates, add it into the product, then
erase it with the same X gates. Skip multiplication entirely for $m=1$.
The source size is $2n$ bits even for $k=n$.

**Adder.** The default SUM and each internal addition use one clean carry.
At a non-top position let $a,b,c$ denote the source, target and incoming
carry. Two CX gates produce $b'=b\oplus a$ and $c'=c\oplus a$. A CCX
writes $a'=a\oplus b'c'$, the majority of $a,b,c$, onto the source wire.
This becomes the next carry. XOR the top source and any incoming carry
into the top target. No overflow bit is needed. Descending the same path,
repeat the CCX to restore $a$, XOR $a$ into $c'$ to restore $c$ and XOR
$c$ into $b'$ to obtain the sum bit. This induction restores every source
wire, including the row, and the initial zero carry.

An addition of width $d$ uses $R(1)=1$ gate or $R(d)=6d-4$ for $d>1$,
including $2(d-1)$ CCX. For the default affine query let
$A(u)=\sum_{j:u_j=1} R(n-j)$. Its logical length is exactly

$$
R(n)+[m\ne1]\left(A(m)+3n+A(m^{-1})\right)
+[b\ne0]\left(R(n)+2\operatorname{popcount}(b)\right).
$$

Hence $O(n^2)$ gates suffice. Choosing `method="increment"` substitutes the
[existing increment ladder](../phase-gradient/gradient.py) for the final
row SUM only. It processes row bits separately, from high target to low
within each increment, so all carry tests see the old lower bits.

For logical counts $(X,C,D)$ of X, CX and CCX the controlled counts are
$(0,X,C+3D)$. Each new three-control X computes a conjunction, uses it
and erases it. The listed register roles have disjoint wires. The
logical permutations introduce no phase, so the basis formulas extend to
superpositions. In `all` mode each CCX contributes 15 gates including
seven T or adjoint T. In `line` mode each distance-$d$ CX after lowering
costs $1+6(d-1)$ adjacent CX, including restoration of placement. The
inverse is formed **before** lowering. The ledger counts every emitted
instruction, including those inside negative-control matches.

For $n\ge2$, $A(u)\le3n^2-n-1$. Both accumulators attain this bound
simultaneously at $m=N-1$, its own inverse. Setting $b=N-1$ also maximizes
the constant load. The resulting $6n^2+15n-10$ logical gates give a
tight worst case for **this** affine ripple construction. At $n=1$ the
maximum is four. These figures exclude routing.

## A downstream decision with a fixed error budget

The classical inputs are the same in both algorithms. Given a row $y$,
mask $w$ and pattern $v$ with no ones outside $w$, decide whether some
slot has $((F(s)+y)\bmod N)\mathbin{\&}w=v$. Return one bit.
Promise the fraction $p$ of good slots is zero or at least $2^{-g}$,
with $0\le g\le k$. Taking $g=k$ works without further information.
Require one-sided error at most $2^{-B}$ per decision, $B\ge1$.

1. Initialize all wires to zero, write the row with X, apply H on the
   low $k$ address bits and prepare the flag in $|-\rangle$.
2. Repeat $j$ times. Query, flip the flag on a match and undo the query.
   This gives the marked sign with the slot restored. Surround a
   zero-slot match on the same flag with $H^{\otimes k}$ to implement
   $I-2|u\rangle\langle u|$ for uniform $u$. The sign relative to the
   usual opposite reflection contributes only the global phase $(-1)^j$.
3. Undo flag preparation. Run the same query, test and inverse on the
   now-zero flag, then erase the row. Only slot and flag can remain live.
   Measure that flag. Verification costs a full forward and inverse even
   at $j=0$. No controlled query is needed here.

The two reflections on the normalized good/bad basis give a rotation
through $2\theta$ up to the above sign, where $\sin^2\theta=p$.
Indeed the marked sign negates the good component, then the reflection
subtracts twice the projection along $(\sin\theta,\cos\theta)$.
Starting at that vector yields success $\sin^2((2j+1)\theta)$.
For $p=0,1$ the answer is exact directly.

Pair one plain trial with one independent uniform $j$ in $[0,M)$ for
$M=2^{\lceil g/2\rceil}$. For $2^{-g}\le p\le1/2$, summing the cosines
gives mean success

$$
\frac12-\frac{\sin(4M\theta)}{4M\sin(2\theta)}
\ge\frac12-\frac1{4\sqrt2}>\frac14,
$$

since $M\sin(2\theta)=2M\sqrt{p(1-p)}\ge\sqrt2$. Above $1/2$ the
plain trial suffices for this bound. OR all flags from $3B$ fresh pairs.
The failure bound $(3/4)^{3B}<2^{-B}$ uses independent preparations and
coins. Outside the promise the same trace runs without this guarantee.

### What the ledger includes

Run all trials without early stopping. Let $J$ be the sum of the random
iteration counts. Each direction of the query and the test runs $6B+J$
times. The slot reflection runs $J$ times. Each other block runs $6B$
times. Use $3B(M-1)$ for worst-case $J$ and half of that for the exact
mean. Multiplying these counts by emitted block costs gives all gate
counts, plus an upper bound on depth with block barriers. Also charge
$3B\lceil g/2\rceil$ random bits, $6B$ full-width zero preparations,
$6B$ measurements and $6B-1$ classical ORs. In particular the all-to-all
affine ripple gate bound is $O(B(1+M)n^2)$ including verification.

`workload` accepts epochs of (detector, reuse count). Each replacement
pays for the complete rebuild. Both sides store the offsets or two
coefficients plus row, mask and pattern. The quantum controller stores
the seven compiled blocks once. With $P$ emitted instructions, each uses
four opcode bits and three wire fields. Reserve $L=\lceil\log_2(P+1)\rceil$
bits per block length and $L+1$ bits for a unary encoding of $L$. The
totals charge writes, storage and repeated execution separately. The
dimensions, representation, topology and schedule parameters are shared
configuration. This is a specified instruction format, independent of
Python object sizes.

Building the affine blocks also scans the words, computes the odd inverse
and visits the set shifts. A conservative schoolbook bit bound for the
inverse is $O(n^3)$ by Euclidean division. Visiting and emitting logical
or all-to-all instructions costs $O(n^2)$ records with $O(\log(n+1))$
bits per wire index. The array route adds sorting and swapping as detailed
in [the extension argument](sparse.md). Routing can multiply output size
by $O(n)$. Rebuilding on every update can dominate. The ledger keeps
input and program writes, quantum gates and classical operations in their
own units. It excludes controller loop overhead, timing, error correction,
I/O latency and interpreter costs. It assumes ordinary indexed classical
memory and no physical QRAM.

### Matched classical alternatives

Check $\min(r,B2^g)$ slots. If this equals $r$, scan once. Otherwise
sample independently with replacement, using $k$ coin bits per slot.
The latter misses with probability at most $e^{-B}\le2^{-B}$. For this
fixed-length comparator, charge one indexed $n$-bit read for array data
and one addition of the row. For affine data use one addition per set
shift into zero plus additions for bias and row. Charge $n$ full adder
cells per addition with two XOR, two AND and one OR per cell. The mask
and comparison take $n$ AND, $n$ XNOR and $n-1$ reduction AND. Finally
OR all check results. Constants and shifts are hardwired after loading.

`exact_classical` gives a second alternative. For affine data enumerate
the $2^{n-\operatorname{popcount}(w)}$ compatible columns if fewer than
$r$. For each $z$ test whether $m^{-1}(z-y-b)\bmod N<r$. Otherwise scan
the slots. The inverse route pays for one odd inverse then $O(n^2)$ bit
operations per column using schoolbook arithmetic. Its ledger reports
the upper bound on checks separately. A fully specified column requires
only one inverse image. When $k=n$ every compatible pattern is reachable.
Repeated identical decisions can cache a single answer per epoch on either
side. Cached classical counts include this option, with correlated errors
for the sampled method. Fresh decisions instead use independent trials.

## Reproducible comparison and limits

For $F(s)=5s+9$, $y=N-2$, $w=N-1$, $v=7$, $g=k$, $B=2$, the two
representations agree on all valid slots. Their completions can differ.
The table uses all-to-all Clifford+T and counts one forward query, one
controlled variant priced separately, and a fresh decision.

| $n,k$ | Representation and SUM | Query gates | Query T | Controlled T | Mean decision gates |
| --- | --- | ---: | ---: | ---: | ---: |
| 8,6 | Affine ripple | 1,507 | 602 | 3,297 | 109,854 |
| 8,6 | Affine increment | 3,375 | 1,484 | 5,789 | 233,142 |
| 8,6 | Array ripple | 81,682 | 36,134 | 108,612 | 5,401,404 |
| 32,30 | Affine ripple | 13,231 | 5,390 | 27,909 | 2,793,061,782 |

The small formula removes an exponential list, yet the single-column
classical shortcut still applies. This comparison establishes neither a
quantum speedup nor a gate optimum. In the two-epoch example, three uses
followed by a replacement and two more uses cost 80 classical input bits
written, 145,210 program bits written and 603,918 mean quantum gates with
60 flag measurements. Two cached exact classical checks suffice.

Independent AI review reconstructed three anonymous circuit families
from their gate lists alone, including the sign convention and clean
work, across 1,536 basis cases and 12 search traces. A separate code
review checked both adders and controls through width five, sampled
lowered and routed traces, and identified the caching and inversion
comparators and a test input outside its promise. The corrected test
uses mask 6. The committed tests cover exact signed logical amplitudes,
finite numerical primitive checks, incomplete paths, boundary masks,
wide words and ledger consistency. No model scores, Lean compilation or
production graph change follows from these checks.
