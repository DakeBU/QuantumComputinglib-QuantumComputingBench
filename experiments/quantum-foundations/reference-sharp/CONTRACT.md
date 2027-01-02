# Does the reference bound ever need the full input dimension?

Local Part III problem, frozen 2027-01-02. For every integer $d$ at least
two, compare the identity channel with the following fixed channel.
For every ordered pair $i,j$ of basis labels take two Kraus operators.
One is $E_{ij}$ if the indices differ and zero otherwise. The other is
$E_{ii}-E_{jj}$. Divide each by $\sqrt{3(d-1)}$. The $E$'s are matrix
units. Zero operators are kept to allow uniform indexing.

Prove complete positivity and trace preservation. Prove that, among all
complex matrices of trace one, only $I/d$ has zero trace pairing with
every one of the specified Kraus operators. Deduce that one use with
equal priors can distinguish these channels perfectly exactly when the
reference dimension reaches $d$, including the empty-reference boundary.

For general finite channels with positive input and reference dimensions,
show that the optimal success is one exactly for deterministic priors
or perfect feasibility with equal priors. For the specified pair prove
attainment, with a strict gap below one exactly for interior priors and
reference dimensions strictly below $d$.

## Scope of the packet

Use [the same single-use conventions](../one-use/CONTRACT.md). The
first hypothesis is identity for the example. System and reference
are ordered, the reference is untouched and joint inputs can be mixed.
The zero-product test is a scalar trace pairing, with the first family
consisting of one identity matrix. The index bijection only enumerates
the explicitly specified sum. No spectral, rank or normalization result
is required of the caller.

The displayed operations, real scaling and channel are literal
definitions. Dimensions, matrix fields and finite indices are typing
data. The bounds on dimensions and priors, and channel conditions
for the general test, come from the problem. The generator formula
outside $d\ge2$ has no physical claim here. The question concerns
the need for reference dimensions and does not require a quantitative
lower bound on the gap or a circuit implementation.
