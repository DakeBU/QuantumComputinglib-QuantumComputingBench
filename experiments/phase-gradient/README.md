# Reusing a finite-gate phase gradient

This experiment implements the finite-gate extension of
[P1](../../benchmarks/quantumcomputingbench/tracks/non-lean/packages/3703ef46-1a1d-47ab-a991-dc9d94a0f386/QUESTIONS.md#p1--a-reversible-finite-bit-phase-supplier-with-a-reusable-gradient-catalyst).
It addresses one case of the open logical compiler question in
[the state preparation roadmap](../../website/research/state-preparation-wiki.json).
The output is a chronological circuit and a conservative error and resource
ledger. The argument below and the executable checks are experimental.
The general construction has no Lean or hardware certification here.

## Run it

From the repository root, with Python 3.11+ and the standard library, run

~~~sh
python -B -m unittest discover -s experiments/phase-gradient -v
python -B experiments/phase-gradient/examples.py
~~~

In that directory the following example computes q(x)=x with a retained
copy of x, makes eight coherent calls separated by Hadamards on x, and
applies the actual inverse of the gradient preparation at the end.

~~~python
from fractions import Fraction
from gradient import bits_for, build

m = 4
supplier = (("cx", 0, m+1), ("cx", m+1, 1))
plan = build(1, m, 1, supplier, bits=bits_for(m, Fraction(1, 8)))
options = dict(between=[("h", 0)], topology="line", reset=True)
budget = plan.costs(8, **options)
gates = plan.circuit(8, **options)  # iterator, wires start at zero
assert budget["squared_error_upper"] <= Fraction(1, 64)
~~~

The registers in order are X (n bits), Q (m), W (w), Y (m), one separate
padding register per inexact factor, then clean scratch. Each word is
little-endian. The input may have any normalized data state, including
entanglement with an untouched reference. All other wires start at zero.
The caller supplies an explicit X/CX/CCX list B on X,Q,W satisfying

$$
 B|x,0,0\rangle=|x,q_x,\gamma_x\rangle,\qquad 0\le q_x<2^m .
$$

The implementation checks wire and gate syntax. The caller must establish
the clean-input promise separately. An empty word works, with trivial phase.
The interleaved block must use only X-register wires. A tuple gives the
opcode followed by controls, if any, then the target. The default
`all` and bidirectional `line` outputs use X, H, Z, S, S†, T, T† and CX,
with S and T the literal phases of π/2 and π/4. The diagnostic `logical`
mode also retains CCX and controlled H (CH). Its T count covers only
explicit T and T† occurrences.

## Why the phase and workspace are correct

For M=2^m, write the ideal positive-frequency state as

$$
 G_m=M^{-1/2}\sum_{y=0}^{M-1}e^{2\pi i y/M}|y\rangle
 =\bigotimes_{j=0}^{m-1}g_{m-j},\qquad
 g_k=(|0\rangle+e^{2\pi i/2^k}|1\rangle)/\sqrt2 ,
$$

where factor j is on wire Y_j. One use applies B, adds Q into Y
modulo M, then reverses B. Reindexing by y+q modulo M extracts
the **negative** phase exp(−2πi q/M) because the exponential is periodic.
Every x retains the same Q and W values during addition, even on an
imperfect gradient. The actual inverse of B therefore clears both registers
exactly by linearity. Discarding the record instead can destroy coherence
between different q or garbage words.

For each input bit j set in Q, increment the suffix of Y starting at j.
Visit targets t from the high end down to j. Control on Q_j and all bits
Y_j through Y_(t−1). These are still the pre-increment bits, so precisely
the carries and the lowest bit flip. The high carry falls off the word.
For k≥2 controls, compute the conjunction of the first k−1 along a chain,
flip with the last control and reverse the chain. The k−2 clean scratch
bits return to zero. For one control use CX. A suffix of length h thus
costs one CX and the sum of 2k−3 for k from 2 to h, namely (h−1)² CCX.
The whole adder costs m CX and m(m−1)(2m−1)/6 CCX.

## Approximation without discarded amplitudes

For k=1,2,3 apply H and respectively Z, S, T. For higher k choose p≥1
and put N=2^p and D=N². In [synthesis.py](synthesis.py) the function
`digits` uses exact integers. Start with the bracket [0,0] for cos(π/2).
At each of k−3 steps send the endpoints L,U in units of 1/D to

$$
 L'=\lfloor\sqrt{D(D+L)/2}\rfloor,\qquad
 U'=\lceil\sqrt{D(D+U)/2}\rceil .
$$

The map on [0,1] before rounding is the positive half-angle map
√((1+x)/2), with derivative at most 1/2. Thus the final bracket
contains cos(4π/2^k) and has width at most 4/D after scaling back.
Use the integer parts of √(D/2), √((D+L)/4), √((D−U)/4) as a,b,c.
Then a/N and (b+ic)/N approximate the two amplitudes of g_k from below
in each real component. A square root changes by at most the square root
of the argument change. The bracket costs at most 1/N before flooring,
which costs at most another 1/N. The three bounds are 1/N, 2/N and 2/N.

The remaining squared numerator R=D−a²−b²−c² is between zero and D−1.
Write R in base four. For a digit d at position i, append d amplitudes
2^i/N, then pad with zeros to the next power of two. This normalizes
exactly using at most 3p extra labels. The local register has
s≤ceil(log₂(2+3p)) bits. Its low bit is Y_j. Every extra occupied label
has nonzero padding, which remains part of the state throughout reuse.

## Exact preparation of the padded vector

Write δ=1+i. For Gaussian integer numerators v over N, start with
u=i^p v over δ^(2p). At level ℓ the sum of squared norms of the
numerators is 2^ℓ. When ℓ>0, pair the even number of odd-norm entries.
Untouched entries have equal real and imaginary parity, so divide their
numerators by δ to express them at level ℓ−1. On each ordered odd pair
multiply the second coordinate by i if needed so that both entries agree
componentwise modulo two. Call the resulting entries u,w. Apply

$$
 V=e^{-i\pi/4} H=\frac1{1+i}
 \begin{pmatrix}1&1\\1&-1\end{pmatrix}
$$

on that pair only. Its new numerators at level ℓ−1 are (u+w)/(2i) and
(u−w)/(2i), both integral. Unitarity gives the next norm sum. At level
zero remove the single surviving Gaussian unit by a coordinate phase and
flip its label to zero. Reversing the reduction with adjoints prepares
the literal vector, including phase.

For indices a<b choose their highest differing bit t. Move b through its
lower differing bits by equality-controlled flips until only t differs.
The path stays on the t=1 side and fixes a. Compute equality with a off
t into a clean flag. Apply T† on the flag, then CH from it to t. Undo
the equality and the path. The flag predicate ignores t, so every
spectator is restored. Dropping the scalar phase would change a
superposition with a spectator. For a single-coordinate phase use
equality on all bits, phase the flag and reverse the computation.
A flag and its clean ladder need at most max(1,s−1) scratch bits.

[The lowering pass](gates.py) implements CH by applying the matrix
B₀=SHTHS† on the target, then CX, then B₀†. Multiplication gives
B₀=exp(iπ/8) R_y(π/4), hence B₀† X B₀=H. Each CH uses one CX, four
H, four S or S†, and two T or T†. Each CCX uses six CX, two H and
seven T or T† in the order of
[primitiveCCXProgram](../../QuantumBlockEncoding/PrimitiveMacros.lean).
On a line each distance-h CX costs 6(h−1)+1 adjacent CX after moving
its control next to the target by swaps and undoing them.

## Error after reuse and reset

Compare each approximate factor with the ideal padded by zeros. Its
overlap z satisfies |1−z|≤3/N by Cauchy–Schwarz on the first two
amplitudes and the component bounds. The ideal has no other support.
Since |z|≤1, the product of all overlaps differs from one by at most
3r/N, with r=max(0,m−3). Hence the squared norm error is at most
η²=min(4,6r/N).

All subsequent uses and interleaved data operations form the same unitary
on both inputs. Their full output distance stays at most η for **any**
number of calls. With `reset=False` the comparison state is ideal data
tensored with the ideal padded gradient. Exact separability does not
follow. Already for one bit, controlled addition on a data superposition
and a catalyst with both X eigencomponents can entangle the registers.

With `reset=True` compare first against ideal data tensored with the
actually prepared state, at cost at most another η. Applying the actual
preparation adjoint to both gives distance at most 2η from the ideal
clean output. The squared bound is min(4,24r/N). Thus `bits_for`
chooses p with 2^p ε²≥24r for exact rational 0<ε≤1, or zero for r=0.
Only gradient and padding cleanup can be approximate. Every supplier
and ladder must still obey its exact contract.

## Resources and evidence

For L≥1 charge one preparation, L copies of B, adder and B†, L−1
data blocks and optionally one preparation adjoint. The live width is
n+2m+w plus the sum of padding widths and the maximum scratch need
across the adder and all factors. An inexact factor uses O(p) labels
and 2p levels, with O(s²) logical gates per pair, so preparation costs
O(r p² log²(p+2)+m) gates before routing. Computing the brackets also
uses O(m²) integer square roots across the factors on O(p)-bit integers.
Classical generation stores the preparation and one use explicitly.
`costs` tallies each distinct component once and multiplies by its
occurrences. Summing their unit-duration, wire-disjoint schedule depths
gives an upper bound. Optimal routing and error-correction overhead
remain outside this estimate.

The table uses the example supplier above, ε=1/8 and final reset.
T includes T† and is unchanged by routing. Depth columns are upper bounds.

| m | p | L | Wires | All gates | All depth | T | Line gates | Line depth | Error² bound |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 0 | 1 | 9 | 94 | 53 | 37 | 652 | 514 | 0 |
| 3 | 0 | 8 | 9 | 675 | 403 | 282 | 5,139 | 4,091 | 0 |
| 4 | 11 | 1 | 16 | 21,800 | 12,389 | 9,384 | 141,296 | 101,795 | 3/256 |
| 4 | 11 | 8 | 16 | 23,333 | 13,320 | 10,070 | 160,553 | 116,033 | 3/256 |
| 5 | 12 | 1 | 21 | 51,849 | 29,259 | 22,398 | 529,683 | 386,296 | 3/256 |
| 5 | 12 | 8 | 21 | 55,069 | 31,219 | 23,868 | 588,637 | 431,236 | 3/256 |

Tests use exact arithmetic in the eighth-root basis for small primitive
and synthesis columns. They exhaust classical adder inputs up to six bits
and check the three-bit trace against
[modularAdd3ReversibleProgram](../../QuantumBlockEncoding/ModularAdder3.lean).
Separate floating-point checks compare full output amplitudes for three
uses with two data Hadamards. They include nonzero supplier garbage,
both cleanup modes and all three circuit representations.
