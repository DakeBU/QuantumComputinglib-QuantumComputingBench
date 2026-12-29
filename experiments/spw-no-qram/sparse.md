## Completing the offset list

Let \(N=2^n\) and let \(f_0,\ldots,f_{r-1}\) be distinct labels in
\([0,N)\). The circuit overwrites an \(n\)-bit little-endian word,
mapping \(i\) to \(f_i\) for \(i<r\). Each open path closes to its own
head. Labels outside the sources and images stay fixed.

Draw the \(r\) arrows \(i\to f_i\). Both degrees are at most one, so
the components are cycles or paths, including isolated vertices as
zero-edge paths. The heads of nonempty paths are precisely the sources
with no incoming edge. After tracing those paths, each unvisited source
lies on a cycle. For a traversal \(v_0,\ldots,v_k\) listing each vertex
once, execute \((v_0,v_1),\ldots,(v_0,v_k)\) in that order. The first
swap moves \(v_0\) to \(v_1\). Each intermediate \(v_j\) visits \(v_0\)
and then moves to \(v_{j+1}\), and \(v_k\) ends at \(v_0\). Singletons
use no swaps.

If the arrows contain \(c\) cycles, including loops, this uses exactly
\(r-c\) label transpositions. Indeed, a path costs one swap per arrow and
a cycle saves one. There are \(N-r\) paths, one for each vertex with
no outgoing arrow. Any extension retains the \(c\) cycles and can form
at most one further cycle per path. Each transposition either joins two
cycles or splits one by exchanging two successors. Starting from the
identity's \(N\) cycles therefore requires at least \(r-c\) swaps, with
equality only if each path closes separately. This optimum concerns
arbitrary label transpositions. Physical gate costs depend on the pairs.

For each pair, `alignment._transpose` flips differing bits from low to
high to define a path of Hamming length \(h\). A flip conditioned on
all other bits swaps exactly the two adjacent labels. Traversing the
edges forward, then backward omitting the final edge, exchanges just
the endpoints and restores the interior. The \(2h-1\) matches use X
gates around negative controls and an exact controlled X with its
conjunction ladder undone. At most \(\max(0,n-3)\) clean work bits
suffice. With \(n\ge3\) each match uses \(2n-5\) CCX gates. These gates
have no phases, so the clean basis action extends linearly and reversing
the trace realizes the inverse.

For a stored list, `swaps` validates uniqueness in
\(O(r\log(r+1))\) label comparisons, then scans \(O(r)\) entries. It
uses \(O(r)\) label words with each indexing table sized by \(r\).
The materialized gate tuple separately costs \(O(rn^2)\) logical gate
records. This is a mathematical argument and executable check. A Lean
proof of the full compiler remains open.
