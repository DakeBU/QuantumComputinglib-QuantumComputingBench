# Source-blind reconstruction of the rotation-tree interfaces

Identity: `agent-task:rotation-context-decoder`.

Sole mathematical input: `experiments/anthropic-lattices/rotation-tree/blind-context.md`.

Input packet SHA-256: `113aa72a1ae6be5a937787da27c91bc1a582a7fb03a6ae4e0c8fd5689dc83145`.

The packet identifies a checked module by SHA-256 `8d0c7fe6bd19551522169aa3b4ba0124d3f180db36df38bd5d4aa72a8181104c`; that module was not read or independently checked in this reconstruction. Only the designated packet was read for mathematical evidence. The following decodes its declarations and their mathematical consequences; it is not a new proof, a source comparison, or a verification of the stated proofs.

## 1. Basis, state, matrix, and execution conventions

For every natural number n, write B_n = (Fin n -> Fin 2). A basis label is a bit assignment to the n explicitly numbered wires, not an integer with an unspecified binary encoding. There are 2^n labels. In particular, B_0 has one element, the empty assignment; it is not an empty indexing set. Write 0_n for the all-zero assignment.

A matrix entry U(x,y) has output label x and input label y. Thus the output on the all-zero input is the entire vector psi_U(x) = U(x,0_n), indexed by every x in B_n. Matrix products act on columns. A chronological gate list [g_1,...,g_k] evaluates to U(g_k)...U(g_1); in particular, left ++ right means execute left and then right.

The supplied one-wire rotation convention is exactly

    Ry(alpha) = [[cos(alpha/2), -sin(alpha/2)],
                 [sin(alpha/2),  cos(alpha/2)]].

Its action on the zero input is (cos(alpha/2), sin(alpha/2)), with no additional phase. Its second column has the indicated minus sign. These conventions matter: the logical scalar angle alpha is twice the angle appearing in the sine and cosine.

The gate syntax has X, RY, RZ, and CX constructors on explicit wire labels. The compiler used here is specified to emit RY/CX instructions. The displayed interfaces use their exact mathematical evaluations. ExactAngle includes arbitrary-real expressions as well as the listed rational and algebraic/trigonometric expression forms; it is not restricted to a finite gate alphabet or a finite-precision numerical representation.

## 2. Compiler interface and logical angle location

The ambient compiler equality is universally quantified over natural numbers qubits and controls, a function wires : Fin controls -> Fin qubits, a target : Fin qubits, a witness that wires(c) != target for every control c, and an angle table angles : B_controls -> ExactAngle. For every such choice, the compiled circuit's complete evaluated matrix equals controlledRyBlockMatrix for that data. The displayed assumptions do not separately require distinct control wires. No definition of the general controlled matrix for repeated controls is supplied, so no extra general repeated-control behavior is reconstructed here.

The rotation tree uses only the special case qubits = b+1, controls = b, wires = Fin.castSucc, and target = Fin.last b. Its complete matrix is block diagonal in the prefix p in B_b. For output a and input d in B_(b+1), its entry is zero when init(a) != init(d), and otherwise is

    Ry(eval(angles(init(a))))(a(last b), d(last b)).

Thus each logical angle belongs to one assignment of all earlier wires 0,...,b-1 and rotates the new highest wire b. It is not an angle located on an extra ancilla or in a phase register. The error hypotheses below compare these logical table entries before their decomposition into RY/CX instructions. They do not compare the angles of individual emitted instructions.

The comparison is ordinary absolute difference of real angle evaluations, not a distance modulo a period. Equal or close matrices obtained from different real representatives do not automatically satisfy the displayed near hypothesis. In particular, Ry(alpha+2*pi) = -Ry(alpha), so treating a 2*pi change as zero angle error would generally discard phase information that this metric retains.

## 3. Exact recursive circuit and its output

For every n in N and every family theta : (b : N) -> B_b -> ExactAngle, rotationTree n theta is a finite circuit on exactly n wires. At n=0 it is []. At n=b+1, first execute the b-wire tree with every old label i replaced by i.castSucc, then execute the uniformly controlled block with controls 0,...,b-1 and target b. The old wire positions do not shift. The new highest wire is a spectator during the lifted earlier tree.

Consequently the logical levels execute in increasing order b=0,...,n-1. The recursive construction is not a reverse-order execution despite its matrix product appearing in reverse chronological order. Only theta at levels b<n can affect rotationTree n theta. Each such level includes all control assignments, including assignments of zero ideal probability. The n=0 case uses no theta entries at all.

The special compiler matrix and the supplied spectator convention determine the following output-vector description. For x in B_n, let prefix_b(x) be its restriction to wires below b, let alpha_b(p) = eval(theta b p), and set

    t_b(p,0) = cos(alpha_b(p)/2),
    t_b(p,1) = sin(alpha_b(p)/2).

Then the all-zero output amplitude is

    psi_theta(x) = product_(0 <= b < n) t_b(prefix_b(x), x(b)).

This formula is a decoding consequence of the given block action, not an additional supplied theorem. At n=0 its empty product is 1. At each block the already prepared prefix is preserved and the new target starts in zero. The output amplitudes are real, regarded as complex amplitudes; arbitrary signs are possible for arbitrary theta. The exact blocks preserve norm, so this is a unit vector in the complete n-wire basis.

There is no additional wire beyond Fin n, no separately initialized ancillary register, no discarded subsystem, and no measurement or postselection in these interfaces. The primitive decomposition may have intermediate states, but its asserted complete matrix is exactly the specified block on these same wires. The statements do not assert a condition only on a selected output subset.

## 4. Interface I: firstColumn_error_sq_le

The complete quantification is: for every n in N, every two families theta and phi of the type above, and every real delta, if

    for every natural b with b<n and every p in B_b,
    |eval(theta b p) - eval(phi b p)| <= delta,

then

    sum_(x in B_n) |psi_theta(x) - psi_phi(x)|^2
        <= (n as a real number) * delta^2 / 4.

The sum is over all output labels, not only labels of nonzero probability. Each absolute value is the complex modulus of one amplitude difference. This is squared Euclidean distance between the two full output vectors for the fixed input |0_n>. It is not an operator norm of the circuit difference, a maximum over inputs, a probability-distribution error, or a quotient by global phase. No minimization over phase, rescaling, relabeling, or permutation occurs. As an immediate restatement in unsquared Euclidean distance, the bound is sqrt(n)*|delta|/2; this does not change its scope to other inputs.

No independent hypothesis delta>=0 appears. If n>0, the near condition itself forces delta>=0, since b=0 is available and B_0 is inhabited. If n=0, near is vacuous for every real delta. Both circuits then evaluate to the 1-by-1 identity, the one summand is zero, and the right side is zero. Negative delta therefore causes no missing n=0 case.

At delta=0 the conclusion is exact equality of the two first columns; this alone is not a conclusion that arbitrary circuits with equal first columns have equal full matrices. The theorem does not state an error guarantee on any other input column.

## 5. Angle table, zero branches, and Interface II

For real a,b let r = sqrt(a^2+b^2). The prescribed split angle is exactly zero as a rational expression when r=0. Otherwise it is a real expression evaluating to

    -2*arccos(a/r), if b<0;
     2*arccos(a/r), if b>=0.

For r>0 the ratio a/r lies in [-1,1]. The sign test is on the second amplitude b, not the first. This chooses the sign of the sine in the zero-input column. If r=0 then a=b=0; the zero angle is an explicit convention for a branch with no mass, not a division by zero. The packet does not identify all angles modulo a period.

For a table f : B_n -> R, define g_n=f, and for k<n define g_k by successive marginals:

    g_k(p) = sqrt(g_(k+1)(snoc(p,0))^2
                  + g_(k+1)(snoc(p,1))^2).

Here snoc attaches a new highest-wire bit. Then, for b<n,

    tableAngles n f b p
        = splitAngle(g_(b+1)(snoc(p,0)),
                     g_(b+1)(snoc(p,1))).

For b>=n, tableAngles n f b p is .rational 0. This includes every b when n=0. The equality-transport h in the supplied definition only reconciles the equal prefix lengths b=n at the selected recursive step; it is not a basis permutation or wire reversal.

For k<n, g_k is nonnegative and equals the square root of the sum of f^2 over all extensions of the prefix p. At k=n, g_n is f itself, not |f|; this distinction matters for signed tables and for the n=0 case. If f is pointwise nonnegative, all values entering every split are nonnegative and the evaluated split angles lie in [0,pi], with zero for a zero pair.

The second interface is quantified over every n in N and every real table f : B_n -> R, with no positivity, normalization, nonnegativity, or nonzero-mass assumption. It asserts literal equality of the primitive circuit lists:

    rotationTree n (tableAngles n f) = prepareCircuit n f.

This is stronger than just equality of evaluated matrices, but is not by itself an assertion that either circuit prepares f or f normalized. It includes arbitrary signed f and f=0, and at n=0 asserts []=[]. The definition of prepareCircuit supplied in the packet agrees with the same level order, marginal recursion, and split-angle convention. No separate preparation-correctness proof is supplied for inspection.

## 6. Interface III: normalized_target_error_sq_le

The complete quantification is: for every n in N and every f : B_n -> R satisfying both

    for every x in B_n, f(x)>=0,
    normSq(f) = sum_(x in B_n) f(x)^2 > 0,

and for every angle family phi and every real delta satisfying

    for every b<n and every p in B_b,
    |eval(tableAngles n f b p) - eval(phi b p)| <= delta,

one has

    sum_(x in B_n)
        |(f(x)/sqrt(normSq(f)) as a complex number) - psi_phi(x)|^2
        <= (n as a real number) * delta^2 / 4.

The target is the unit, pointwise nonnegative, real-amplitude vector f/sqrt(normSq(f)), embedded into C. The output is the full first column of rotationTree n phi, on the same labeled basis and with exactly the phase convention of the matrices. No target-dependent global phase is permitted by the formula. The denominator is a strictly positive real number under the hypotheses. There is no requirement that f was already normalized.

The near condition ranges over all branches, including ideal zero-mass branches. In those branches the prescribed ideal split is zero. The theorem provides no reachability exception that allows an arbitrary phi entry there. Earlier angle perturbations can alter which branches have nonzero approximate amplitude.

For n>0, near again forces delta>=0. For n=0 it is vacuous, while nonnegativity and positive norm force the sole f value to be positive. The normalized target is then the scalar 1, the empty circuit's sole amplitude is 1, and the asserted error and bound are both zero. This covers zero width without inventing a target wire.

Taking phi = tableAngles n f and delta=0 shows that this interface itself asserts exact preparation of the specified nonnegative normalized vector. That observation is a specialization of this interface, not an independent validation of its proof or of a more general signed-target preparation result.

## 7. Zero total mass, signed targets, and phase-sensitive limits

The third interface excludes zero total mass. For real finite tables, normSq(f)=0 means every table entry is zero. In that case every marginal and every prescribed split is zero, so tableAngles is zero at all levels. By the supplied exact block semantics, the resulting ideal circuit evaluates to the identity and outputs |0_n>; its gate list need not be empty for n>0. The second interface still applies. There is no normalized zero target asserted by the third interface, and no extension to that case is specified.

Zero mass in only one subtree is different: the whole target can still have positive norm, and the third interface applies with its stated all-branches near condition. An exactly prepared zero-mass subtree has zero ideal amplitude; this does not remove any branch from the quantified hypotheses.

The third interface cannot simply be read with its nonnegativity assumption omitted. For example, at n=0 with the sole table value f=-1, the empty circuit outputs +1 whereas f/sqrt(normSq(f))=-1. The squared vector distance is 4, while the displayed right side is 0 and near is vacuous. This illustrates both the zero-width restriction and the phase-sensitive metric. It does not settle what separate signed-target results might hold at positive width; none is asserted here.

## 8. What is specified, what is not, and verification limits

The mathematical interfaces specify exact real angle evaluation, exact circuit compilation into existing primitives, literal table-to-preparation circuit equality, and an all-zero-input amplitude error bound under uniform logical-angle error. They require no additional error or probability parameter. The factor n is the number of logical levels in the definition, not a primitive gate-count or circuit-depth theorem.

No resource estimate is stated: no primitive gate count, compiled depth, classical table-construction cost, numerical precision requirement, angle-synthesis cost, bit complexity, connectivity assumption, or asymptotic runtime follows as an interface claim. In particular, the arbitrary-real constructor and noncomputable definitions do not supply an effective implementation of all angle values. The exact compiler equality does not by itself bound resources or hardware error.

The displayed metric does not assert operator-norm accuracy, accuracy for arbitrary input states, an optimized global-phase distance, or a measurement-only error. The interfaces neither add ancillary systems nor authorize silently tracing out or relabeling wires. The normalization hypotheses of the third interface cannot be replaced by those of the unconditional second interface.

The ambient packet fixes the special blocks, row/column convention, chronological order, label-preserving lift, and RY sign/half-angle convention sufficiently to decode these all-zero outputs. It does not supply a tensor-to-integer serialization convention; none is necessary when basis labels remain functions. Nor does it supply all primitive matrices, the full general repeated-control block definition, compiler implementation details, proof terms, dependency versions, or the checked module itself. Those omissions prevent an independent proof/compiler audit or additional general-purpose gate conclusions, but do not require inventing missing conventions for the displayed rotation-tree specialization.

This report makes no claim about any external source, historical theorem, implementation performance, or relationship to material outside the designated packet. Its endpoint is a mathematical reconstruction of the stated interfaces and their exact scope.
