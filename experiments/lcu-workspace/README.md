# LCU with an explicit unprepare and physical work registers

This experiment follows the [fourth backlog item](../../benchmarks/quantumcomputingbench/tracks/non-lean/packages/3703ef46-1a1d-47ab-a991-dc9d94a0f386/BACKLOG.md)
and the PREPARE–SELECT construction loop in the
[state preparation roadmap](../../website/research/state-preparation-wiki.json).
It compiles three samplers for a fixed one-qubit linear combination of
unitaries (LCU). It also implements two ways an unprepare can fail, one
repair for misaligned wires and a reversible matching routine for two
different explicit tables. Every result here concerns this circuit family.
This is experimental Python, with no new Lean or hardware qualification.

## Run

From the repository root use Python 3.11+ and the standard library.

~~~sh
python -B experiments/lcu-workspace/examples.py
python -B -m unittest discover -s experiments/lcu-workspace -v
~~~

In this directory, the following constructs a circuit and a certificate.

~~~python
from fractions import Fraction
from lcu import build
from certificate import certify

p = build([2, 4, 1, 3], [(0, 0, 0), (1, 0, 1), (0, 1, 3), (1, 1, 2)], 3)
result = certify(p, bits=48)
assert result["scaled_error"][1] < Fraction(1, 5)
assert result["min_success"][0] == Fraction(157, 512)
trace = p.circuit("line")   # chronological tuples, control wires before the target
cost = p.costs("line")
~~~

## Freeze the target

Let r=2^b ≥1. Supply r nonnegative integer weights w_j of positive
sum α, and r triples (x,z,t) with binary x,z and t in {0,1,2,3}.
The j-th term is U_j=i^t X^x Z^z. Zero weights can pad a shorter list.
The unnormalized target is A=∑ w_j U_j. The advertised block is A/α.
For an input vector v on system wire zero, Jv inserts zeros on **all**
other wires. Compare the actual block B=J†WJ to A/α in induced Euclidean
operator norm. Success for unit v has probability ‖Bv‖². Rejected branches
can contain work and can interfere with future operations if retained.

In wire order the remaining registers are the right address, an optional
separate left address, a b-bit label (omitted for direct selection), a
selection flag and a clean conjunction ladder. Words are little-endian.
A p-bit coin gives k=b+p address bits and N=2^k addresses. The width is
1+k (or 1+2k), plus the label width, one flag and max(0,k−2) ladder bits.
The one-label, zero-coin case has the empty address and one sample.

## What the actual unprepare certifies

Write L=QJ for a unitary preparation Q and let D be the implemented
unprepare on the **same physical space**. Define e=‖DL−J‖ and
f=‖J†D−L†‖. For a unitary D, taking the adjoint and multiplying by D
gives f=e. Testing DJ alone can miss a phase of −1 on the actual prepared
column. For a linear contraction D the general inequality is f≤√(2e).
Indeed on a unit vector v the squared adjoint error is at most
2−2 Re⟨Jv,DLv⟩≤2e. With J the first coordinate, Q=I and D having
first row (1−e,√(2e−e²)) and a zero second row, equality holds.
A contraction describes a linear amplitude map before any renormalization.

For ideal isometries L₀,R₀, actual right isometry R and ideal and actual
SELECT contractions S,T, the following bound only tests T on the ideal
right range.

$$
\|J^\dagger DTR-L_0^\dagger S R_0\|
\le \min\{2,\ f + \|L-L_0\| + \|R-R_0\| + \|(T-S)R_0\|\}.
$$

Replace R first, then T, then the actual clean row and finally L. All
remaining factors are contractions. Multiplication by α converts the
normalized error into a block-encoding error for A. The circuit below
gives more specific bounds by contracting the records exactly.

## Integral sampler and actual gates

[alias_table.py](alias_table.py) takes the floors of Nw_j/α and gives
the remaining addresses to the largest fractional remainders, ties in
ascending j order. The resulting counts c_j sum to N. Each deviation
from the quota is less than one. Thus ∑|c_j/N−w_j/α|<r/N, with the
actual rational sum in `table.error_l1`.

Each row j has 2^p slots. Put its own label into the first keep[j] slots,
and its donor label alias[j] into the rest. To fill a short row, take
its deficit from an overfull donor and reclassify that donor. Remaining
mass always equals capacity times the number of unfilled rows, so such
a donor exists until all remaining rows are exactly full. This yields
one common assignment f(a), with a=j+r u and u the coin. Preprocessing
uses O(r log r) integer comparisons and O(r) stored integers with widths
depending on log α, b and p. No coherent memory oracle is assumed.

Apply H to the address bits. [lcu.py](lcu.py) then uses one of three traces.

* `direct` enumerates the addresses, controls the requested system term
  on each address and needs no label. This mode uses a shared address.
* `table` computes Q ← Q xor f(a) by equality-controlled flips for the
  set output bits at each address. SELECT uses equality on Q.
* `alias` copies the row j into Q by CX, then toggles the bits of
  j xor alias[j] where u≥keep[j]. The suffix is partitioned into
  disjoint aligned intervals of length 2^h. An interval test fixes the
  row and the high p−h coin bits. Advancing by the lowest set bit of
  each positive endpoint increases its trailing-zero count. At most
  max(1,p) intervals suffice per row, including the all-coin case.
  SELECT again uses Q. This route never enumerates the N addresses.

Equality uses X around zero controls and a clean conjunction ladder.
The SELECT flag takes the phase i^t, controls Z by H–CX–H and then X by
CX, and uncomputes on unchanged controls. The two XOR lookups are each
self-inverse on clean scratch. After alignment, apply the lookup on the
left address to erase the label when the records match, then apply H
on the left address. Direct selection just uses H at this stage.

Direct selection has O(N) equality tests. Flat lookup has O(Nb) controlled
flips per pass and alias lookup has O(rb max(1,p)). The latter two also
charge up to r controlled system terms. Each equality costs O(k+1)
logical gates. The code emits the actual lists lazily. Enumerating the
flat or direct trace can be expensive at high p even though computing
its predicted clean block is inexpensive.

## Address overlap and the failed implementations

For `placement="shared"`, the right and left samplers use the same address
wires. At a given label j the work is the normalized sum over its addresses.
For any two local work lists, insert zero on missing physical wires and
respect each list's bit order. This embeds each local basis isometrically.
In the inner product only assignments zero outside the wire intersection
can survive. With ideal weights q_j, branch phases ω_j and unit records
l_j,r_j on the union, projecting through SELECT gives

$$
 B=\sum_j q_j\omega_j\langle l_j,r_j\rangle U_j .
$$

The worst error relative to matching records is ∑ q_j |1−⟨l_j,r_j⟩|
over arbitrary independent unitaries, by aligning the coefficient errors
with scalar phases. Fixed system terms may cancel. The present sampler
uses q_j=c_j/N and includes the phases in the terms.

In this experiment the reference left column L is the right preparation.
D includes the alignment stage and the left inverse. Put s_a=−1 at
`flip_address` if supplied, and +1 elsewhere. This optional Z on an
equality flag tests a coherent sign fault. The following formulas include
the full return test, obtained by contracting the same circuit with
SELECT omitted.

| Placement | Projected block | e² |
|---|---|---|
| shared | ∑ s_a U_{f(a)} / N | 2−2∑ s_a / N |
| disjoint | s₀ U_{f(0)} / N | 2−2s₀/N |
| swap | ∑ s_a U_{f(a)} / N | 2−2∑ s_a / N |

For disjoint addresses the clean projection requires both the right and
left address indices to be zero. Only one pair survives. A SWAP on
each corresponding wire pair restores the common-address formula at
three CX per pair before routing. A single wrong sign in a shared
address gives e²=4/N, yet changes the rounded block by exactly 2/N
in operator norm. The full return error and the projected error measure
different actions.

For different explicit address maps f,g, [alignment.py](alignment.py)
returns a permutation π matching as many f(a)=g(π(a)) as possible.
It pairs addresses per label in increasing order then pairs leftovers.
This realizes the smaller multiplicity per label. With N uniform
addresses and right histogram n versus left histogram m, the best
worst-family error against the right distribution is ∑|n_j−m_j|/(2N).
Each missed coefficient has the same sign and identity system terms
attain the bound. Apply `permutation_gates(align(f,g), address, scratch)`
between SELECT and the left inverse on a common register. On separate
registers the SWAP must follow the permutation. The helper stores O(N)
addresses and uses at most N−1 word transpositions. A distance-h swap
takes 2h−1 hypercube edge exchanges with max(0,k−3) clean scratch bits.
This separate routine is for explicit lists and is excluded from the
identical-table costs below.

## A posteriori checks and a fixed comparison

[certificate.py](certificate.py) forms the two-by-two clean block and
residual using Gaussian integer numerators. For M/d with positive d,
put t=tr(M†M) and Δ=t²−4|det M|². The squared singular values are
(t±√Δ)/(2d²). Outward integer roots enclose both extrema of the success
probability for the block. For the residual norm, scale the larger
eigenvalue by 2^(2s) for s requested precision bits. Flooring the inner
root before integer division leaves the floor unchanged. A second
integer root gives the norm's lower grid point. The upper point is
identical only when both square tests are exact, otherwise one unit
higher. The normalized denominator is Nα and the scaled denominator
is N. The termwise bound in `errors()` remains available separately.

The example above has counts (6,13,3,10) and rounding cost 3/80 in
coefficient ℓ¹. With correct alignment the actual normalized error is
1/√2560 and success is 157/512 for every unit input. The next table
uses outward decimal limits. The last row flips address zero.

| Mode | Placement | Width | CCX | T | All gates | Depth | Line gates | Line depth | Error upper | Success lower |
|---|---|---|---|---|---|---|---|---|---|---|
| direct | shared | 10 | 364 | 2,548 | 5,786 | 3,370 | 38,690 | 31,616 | 0.0197643 | 0.3066406 |
| table | shared | 12 | 510 | 3,570 | 7,987 | 4,720 | 76,483 | 63,460 | 0.0197643 | 0.3066406 |
| alias | shared | 12 | 60 | 420 | 957 | 574 | 8,277 | 6,960 | 0.0197643 | 0.3066406 |
| alias | disjoint | 17 | 60 | 420 | 957 | 574 | 11,697 | 9,762 | 0.5371002 | 0.0009765 |
| alias | swap | 17 | 60 | 420 | 972 | 577 | 12,072 | 10,047 | 0.0197643 | 0.3066406 |
| alias | shared, fault | 12 | 74 | 518 | 1,188 | 706 | 10,404 | 8,678 | 0.0765466 | 0.2871093 |

The logical trace uses CCX. The all-to-all and bidirectional line
traces use the [existing literal Clifford+T lowering](../phase-gradient/gates.py).
Each CCX costs seven T or T†, six CX and two H. Line routing restores
placement after every CX. Depth sums the scheduled stage depths at unit
gate durations. This comparison counts one application of the unitary.
It excludes repetition, amplification, fault correction and measurement.
The relative costs depend on the table and placement.

Tests compare all amplitudes of small forward and reverse traces in
the eighth-root basis, including rejected sectors. Other tests check
histograms, matching optima, clean scratch, rank loss and interval
rounding. The [Robin clean projection](../../QuantumBlockEncoding/Robin/ComplexLCUProjection.lean)
provides an exact selector precedent with its own hypothesis list.
The compiler, error analysis and example here are independent extensions.
