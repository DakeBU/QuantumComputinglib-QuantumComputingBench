# A coherent, signed shift of one sampled Hermite profile

A quantum parameter can translate a grid without choosing a separate
preparation circuit for each possible shift. This
[controlled preparation experiment](../../website/research/state-preparation-wiki.json)
uses a single Hermite column, a reversible adder and a phase on the sum.
It includes an explicit [joint tensor construction](joint_grid.md) and
[a gate emitter](coherent.py). The composition and the executable checks
have no new Lean certification.

## Input and output

Let $m\ge1$, $N=2^m$, $k\ge0$ and let $L>0$ be rational. Put
$f(x)=H_k(\pi L(2x/N-1))$ on the integer grid
$0\le x<N$, with the [same splice](../spw-structured/README.md#literal-target-and-access)
and $Z=\|f\|_2\ge f(N/2)=1$. Write $a_i,j_i$ for bits of weight $2^i$.
The desired action on **every** unit parameter vector is

$$
\sum_a c_a |a\rangle|0^m\rangle|0^q\rangle
\longmapsto
\sum_{a,j} c_a \frac{(-1)^{\sum_i a_i j_i}}{Z}
 f((j-a)\bmod N)\,|a\rangle|j\rangle|0^q\rangle .
$$

Public data wires are $0,\ldots,m-1$, parameter wires $m,\ldots,2m-1$
and work begins at $2m$. Each register is little endian. Kets name
registers in parameter, data, work order. This is a cyclic shift of
discrete samples. There is no claim about a translated continuum
function outside the sampling interval. The phase depends on the output
index. For $m=1,a=1$, putting the sign before addition would negate the
entire branch while leaving the $a=0$ branch unchanged.

The joint supplier has paired-site bond at most $2(2k+5)$, with a
polynomial-bit rational approximation and a uniform error allowance.
For fixed $k=0,L=1/32$, even a row error of $1/4$ can require bond
at least $3N/4$ when all parameter bits precede all output bits.
[The ordering argument](joint_grid.md#why-the-order-matters) explains
why the circuit uses a single shared column and arithmetic.

## Construction and wire restoration

Use [ConstructiveHermitePreparation.prepare_spec](../../QuantumBlockEncoding/ConstructiveHermitePreparation.lean)
with $n=m-1$, and place its local work above the parameter. Its selected
input gives $f/Z$ with **all** $q=\lceil\log_2(2k+6)\rceil$ work bits
zero. This is the exact-real mathematical base. The executable emitter
uses a separately checked numerical base described below.

For $m=1$ add the parameter into the data with one CX. Otherwise use
the first returned work bit as carry zero. A forward step on bits
$(A,X,C)$ of the addend, data and incoming carry applies the two CXs
from $A$ to $X,C$ and a Toffoli from the changed $C,X$ into $A$.
With arithmetic modulo two the new $A$ is

$$
A+(C+A)(X+A)=AX+AC+CX,
$$

the majority bit. The other bits now hold $X+A,C+A$. At site $i>0$,
$C$ is the preceding addend wire, which the previous step made into
the required carry. Apply the steps through $i=m-2$. Two CXs update
the most significant data bit using its addend and incoming carry.
Discard overflow by never computing it.

Return through the same sites from high to low. The local Toffoli
undoes the majority overwrite, restoring $A$. A CX from $A$ to the
carry wire restores $C$. A CX from $C$ to the data leaves $X+A+C$.
This restores the preceding step's outgoing carry before undoing that
step. Induction returns all addend wires and the carry while writing
$j=(x+a)\bmod N$. No copies or resets occur. The final $m$ CZ gates
give exactly the displayed sign. This proves the column on every
parameter basis word, with phases fixed. Linearity gives the full action.

## Lowering and cost

The emitted alphabet is RY, H, T, T-adjoint and CX, with
$T=\operatorname{diag}(1,e^{i\pi/4})$. For bits $u,v,w$, the integer identity

$$
u+v+w-(u\oplus v)-(u\oplus w)-(v\oplus w)
 +(u\oplus v\oplus w)=4uvw
$$

follows from $u\oplus v=u+v-2uv$. The six CX gates in the phase
subroutine expose the four nonsingleton parities and restore all wires.
Four T and three T-adjoint gates apply the indicated signed coefficients.
Thus the diagonal is exactly CCZ, including its global phase. Conjugate
the target by H to obtain Toffoli. A CZ uses H, CX, H.

For $t=2(m-1)$ Toffolis and $c=1$ if $m=1$, $c=4(m-1)+2$ otherwise,
the physical suffix uses $c+6t+m$ CX, $2t+2m$ H and $7t$ T or
T-adjoint. There is no extra clean wire beyond $q$. Each primitive
occupies at most one serial layer on all-to-all hardware. The exact
base adds at most $48m(2k+6)^3$ RY/CX gates. The actual numerical
prefix is counted separately. Preparing the suffix list takes linear
many operations on wire labels of $O(\log(m+1))$ bits. Reversing the
list and taking gate adjoints gives the inverse with the same aggregate
counts. There is no call to a parameter oracle, postselection or
amplification. The parameter itself may be entangled with an outside
register. Preparing it, reading out observables, connectivity, external
controlled access and synthesizing the arbitrary base angles in a
fault-tolerant gate set require separate costs.

## Uniform error and its limitations

Let $u$ and $\widetilde u$ be exact and implemented base columns
including all work. Before the suffix the restricted difference map is
$z\mapsto z\otimes(\widetilde u-u)$ up to a fixed wire permutation.
Its operator norm is exactly $\|\widetilde u-u\|_2$. Applying the same
unitary suffix preserves this equality. Even if the carry is dirty in
part of the numerical column, that part is already included in the
bound. The proof never assumes that addition is correct on a dirty
carry. It also holds after tensoring with an arbitrary reference identity. For a unit
pure input the trace distance of the outputs is bounded by this vector
error, and discarding registers cannot increase trace distance.

For an aligned exact base trace with $g>0$ rotations, rounding each
angle within $2\epsilon/g$ suffices for column error $\epsilon$ by
the RY derivative norm $1/2$ and unitary telescoping. Zero rotations
incur no angle error. This conditional estimate does not bound QR error.
For a particular numerical trace, use the
[full-column checker](../spw-structured/trace_certificate.md).
The wrapper validates the entire fixed suffix and forbids parameter
access in the prefix before unmapping its wires. It charges the
rational grid approximation, normalization, discrepancy of the
implemented column, and interval of replay uncertainty once, without
a factor $2^m$. Further per-gate implementation errors add by
telescoping. This supplies an a posteriori certificate, with no
assumption that the numerical emitter will meet any chosen tolerance.

## Reproduce

From the repository root run the following commands.

~~~sh
python -B experiments/spw-controlled/coherent.py
python -B -m unittest discover -s experiments/spw-controlled -v
~~~

For $m=5,k=1,L=2/3$, one run rounded to multiples of $2^{-32}$ radians
and verified at 64 bits used 396 RY, 665 CX, 26 H, 32 T and 24 T-adjoint
gates, with three work wires. The uniform action error bound was below
$4.0\times10^{-10}$. This example depends on the emitted trace. The
tests check explicit phases, complex superpositions, adjoints, singular
values of the complete restricted error map, carry cleanup, long borrows
and rejection of invalid prefixes and suffixes.
