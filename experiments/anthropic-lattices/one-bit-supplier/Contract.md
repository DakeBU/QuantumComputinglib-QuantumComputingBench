# One remembered bit · local construction contract v1

Status: **STATEMENT_SEALED, WIP**. This experiment advances the [conditional-mass task](../../../website/research/state-preparation-wiki.json)
(setting `setting:costed-conditional-mass-rotation-tree`). It is an original local
specialization of the cumulative-weight interface, **not** a claim about
lattice Gaussians, an upstream speedup, novelty or a new QA admission.

## Source and construction, before the proof

**A. Law.** For each natural width g, start with an implicit predecessor 0.
Visit public wires g−1 down to 0. If the predecessor is 0, choose a fresh
fair bit. If it is 1, output 0 deterministically. Remember the output bit
for the next step. This specifies probabilities, not a measurement-based
algorithm. For width zero there is one empty word. For width two the
probabilities in increasing numeric index are (1/4, 1/4, 1/2, 0). This is
neither an independent product nor uniform over strings without adjacent ones.

**B. Endpoints.** On the integer grid of denominator 1 the root interval is
[0,1]; indices past it get [1,1]. At depth b, prefix r has endpoints [l,u]
with denominator 2^b. Its two children have endpoints [2l,t],[t,2u] with
denominator 2^(b+1). If r is even, t=l+u; otherwise t=2u. The low bit of the
*prefix index* is the last chronological bit. This includes r=0 at depth zero.
Zero-width intervals have two zero-width children. No division by a parent
is part of this definition. F_g(j) is the left endpoint divided by 2^g,
constant 1 past the grid. This extends to all natural indices.

**C. Target.** With no input except g and |0^g⟩, a deterministic unitary must
give the complex amplitude +√(F_g(j+1)−F_g(j)) for every little-endian basis
index j. The equality fixes absolute and relative phase. No measurement,
ancilla, garbage, oracle, inverse, postselection, success flag, error tolerance
or assumption of a programmable table. The claim is only about the first
column. Each step keeps the already prepared controls and writes one fresh
zero wire; the newest output is the next control.

**D. Comparator.** The pinned [upstream bisection](https://github.com/anthropics/formal-math/blob/487d55985d80f85f6b749248c513ec43eae38336/lattices/proof/QL/Quantum/Built/Prepare/Grover.lean#L340-L358)
specifies the ideal column for monotone rational F and positive total.
Use the [local adapter](../../../QuantumBlockEncoding/LatticeCDF.lean)
at F_g. Its rotation tree enumerates all prefixes, with 2^g−1 RY and
2(2^g−1−g) CX. Its canonical zero-parent angle need not equal the new
circuit's angle there. Compare **weighted columns**, not angle tables or
full unitaries. The local specialization does not import the upstream
approximation or word-RAM theorem. See the [intake and attribution](../../../research-wiki/external-lean-libraries/anthropic-lattices/README.md).

**E. Shortcut.** First apply standard RY(π/2), only for g>0. Each later
layer is a one-control RY with angles (π/2,0) for predecessor (0,1):
chronologically RY(π/4), CX, RY(π/4), CX on the new target with the
predecessor controlling each CX. For control one, X conjugates a Y rotation
to its inverse. For zero, the two rotations add. Reverse the chronological
wire numbering at emission, not by applying physical SWAPs. Nearest-neighbour
logical gates suffice. The machine does not evaluate F on a quantum register.

**F. Costs.** At g>0 count 2g−1 RY, 2(g−1) CX, depth at most 4g−3;
all zero at g=0. The denominator and endpoints use ≤g+1 bits on-grid.
One evaluation follows one ancestor per level, not an amplitude table.
Accounting for producer recursion, storage, gate serialization, and an
actual finite alphabet implementation are separate from these statements.
No Clifford+T synthesis, hardware noise, physical-time or compiler-runtime
certificate follows from the logical list counts.

## Frozen signatures and definition audit

[Statement.lean](Statement.lean), SHA-256 of UTF-8 LF bytes
`f2cc052f48c0585aa69cf89c1cd90af0471858b94ebf9c20e965290f4bc8801a`,
binds all literal definitions and the four final propositions in order
(`window_ok`, `cdf_ok`, `column`, `resources`; universally close g : ℕ).
Base `c5d9d26e6aaf38cce385e0e16677f5be8c6068d1`, Lean 4.33.0, uses
its unchanged manifest and library. Type-checking propositions proves none.

Binder expansion: g (SOURCE, every natural), prefix r (SOURCE, every
natural including the constant extension), x (SOURCE, all g-bit basis
strings). Carrier Fin g → Fin 2, natural arithmetic with truncated
subtraction, ℚ and its real embedding, nonnegative square root, ℂ and
standard matrix indices are TYPING. No Prop bundle or hidden hypotheses.
Monotonicity, normalization, positivity, step law and counts must be
derived. No RULED or EXCESS inputs. Each definition is literal: window
and cdf implement B, stage and chronological implement E in time order,
circuit is the fixed physical placement in E. No choice or quotient.
Any change to these requires a new seal and topology audit.
