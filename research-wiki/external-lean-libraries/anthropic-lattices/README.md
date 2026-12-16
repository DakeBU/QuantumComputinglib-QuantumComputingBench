# Anthropic lattice algorithms and shared quantum mechanisms

Pinned source: [anthropics/formal-math, lattices](https://github.com/anthropics/formal-math/tree/487d55985d80f85f6b749248c513ec43eae38336/lattices),
commit `487d55985d80f85f6b749248c513ec43eae38336`.
The source is Apache-2.0, Copyright 2026 Anthropic, PBC. Its exact
[LICENSE](LICENSE) and [NOTICE](NOTICE) are retained here. The repository's
own default remains MIT; adapted upstream proof material retains Apache-2.0.
The four PDFs and the full upstream proof tree are not copied into this repository.

## What is being reused

The useful first bridge is a refinement of the existing real-amplitude
preparation tree, not a second state/circuit API. Upstream
`QL.sum_amps_sub_sq_le` bounds the sum of squared amplitude errors by
tree depth times the squared conditional-angle error. Our existing circuit
already has low-bit-first preparation, exact uniformly controlled RY blocks
and an all-zero first-column contract. Standard RY uses half the supplied
angle, so the candidate local bound is `n * delta^2 / 4`, not `n * delta^2`.
This controls the **logical conditional angles before** exact multiplexor
decomposition. Independent rounding of the resulting physical gates still
uses the existing aligned-circuit perturbation theorem.

The next source route is conditional-mass or CDF-based preparation. A small
description of a density is not sufficient: one must compute the conditional
masses or cumulative weights on every required prefix with controlled bit
length and reversible workspace. Upstream's enumerated-weight route explicitly
requires polynomial access to the support size `2^g`; its CDF route makes a
different, stronger structural promise.

Lattice-Gaussian preparation, fixed-point amplification, finite-angle
computation and reversible compilers are separately scoped follow-ups. They
do not make arbitrary amplitude tables efficient. An upstream Gaussian
statement with `for every input, there exists a unit phase` is not yet a
phase-clean coherent family supplier for PREPARE–SELECT.

In particular, A.11 fixes the target phase with an extra smoothing error;
Lemma 34.2 removes that term but allows a different phase on each input.
The [source-first comparison](../../../reviews/external-intake/anthropic-lattices/deferred-routes-01.md)
links the two definitions and their named proofs, and distinguishes them
from fixed-point amplification, the word RAM and the paper endpoints.

## Evidence and toolchain boundaries

The [source manifest](source-manifest.json) is generated from exact Git blobs.
It records file hashes, roles and lexical imports/trust markers, **not**
elaborated theorem dependencies or successful kernel replay. `Challenge/`
contains comparison statements with placeholders; `Solution/` imports proof
roots. Neither is admitted as a local certificate merely by being indexed.

Upstream pins Lean 4.34.1. The original intake used a 4.29.1 baseline.
The [project migration](https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench/commit/c9f132c40f6f534b77ff1488980bff3269d89d46)
put Lean and Mathlib 4.33.0 on `main`. Local adapter receipts still have to
identify the dependency revision they actually checked. No
upstream package, native tactic, compiler executable or large build is run
by the inventory tool. Upstream's [departures](https://github.com/anthropics/formal-math/blob/487d55985d80f85f6b749248c513ec43eae38336/lattices/docs/departures.md)
separate machine-step bounds, printed algorithms, cited subroutines and
paper-specific weakening.

The [intake record](../../anthropic-lattices-2026-intake.json) gives the
cluster scope; canonical human/agent status stays in the existing source,
mechanism and Wiki records. The [rotation-tree candidate](../../../QuantumBlockEncoding/LatticeRotationTree.lean)
must pass its own compilation, statement, axiom, independent review and
integration gates before a solid local Lean Graph edge is warranted.

**Where to resume the CDF route.** The [CDF lesson](../../../docs/lessons/lattice-cdf.md)
and its [Lean module](../../../QuantumBlockEncoding/LatticeCDF.lean) use the
existing wire-renaming semantics to put contiguous dyadic prefixes on the
correct physical wires. For monotone rational cumulative weights of positive
total increment it prepares the nonnegative square roots of the normalized
increments, including zero-mass windows. Its [gate-count audit](../../../experiments/anthropic-lattices/cdf-ideal/counts-contract.md)
also shows why this is a reference construction, not an efficient supplier:
the list contains exactly `2^g - 1` RY gates and `2(2^g - 1 - g)` CNOTs
on `g` wires. A short, clean, finite-precision circuit is still missing.
The [original experiment](../../../experiments/anthropic-lattices/cdf-ideal/README.md)
is preserved for replay; its files are not a second library. The local
ideal-column and list-count theorems are not a new protected QA item or an
efficient-supplier certificate. The upstream word-RAM model does not fill the gap.

## Reproduce the source inventory

From this repository, with an unmodified clone of the pinned upstream:

```sh
python experiments/anthropic-lattices/intake.py --upstream UPSTREAM_CHECKOUT --output _out/lattices/source-manifest.json
python -m unittest discover -s experiments/anthropic-lattices -p test_intake.py
```

`UPSTREAM_CHECKOUT` is supplied at execution time and is never written into
the generated public inventory. The tool rejects a different revision,
dirty scoped inputs, missing licenses/configuration and malformed paths.
It performs no network fetch and does not execute the indexed Lean code.
