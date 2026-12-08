# Fresh-context fixed-reference diagnostic

This is **diagnostic execution evidence, not current QA admission**. The
runtime checkout is pinned to `32a5cc29db08839cd2429e0d60ad3a386c4223d7`,
Lean 4.33.0, proof-input SHA256
`88a2b07ab6ca13e7c19c4e84ef80660f724d20d438ca7b27770298c5c5cf305e`.
The original benchmark artifacts, scoring, source checks and reviews were
not modified. No model performance, new core, physical/resource closure or
PURIFIED status is established.

`run-004/receipt.json` records 16 existing named reference roots, six existing
applications and twelve actual wrong-type/unfinished-proof negative controls.
The positive checks passed and all negative controls were rejected. The five
direct providers were freshly compiled in run-003 and explicitly reused by
hash in run-004; 137 other project providers were inherited, not rebuilt by
this helper. Dependency output and full types/axiom closures were inspected.
The actual integrity check is `run-004/integrity-check.json`.

Failed attempts remain visible: run-001 had an incomplete import overlay;
run-002 had an incorrect provider dependency order; run-003's provider and
16-root checks passed but an auxiliary audit used an unsupported printer
option. These are environment/helper failures, not mathematical refutations.
The exact earlier helpers and diagnostic records have not been rewritten.

## Reproduction and artifact scope

Only the 105 original text artifacts are archived here. Binary compiler
outputs are deliberately omitted. The integrity validator passed against
the complete private run; it cannot validate omitted binaries from this text
archive alone. To reproduce, copy the two top-level helpers to a private
scratch directory, prepare a clean checkout of the exact runtime commit,
install the pinned dependencies, run its full Lean gate, and place the actual
gate at `_out/lean433/lean-gate.json`. On Windows with at least 8 GiB free
physical memory, run:

```text
python fresh_reference_probe.py --root <clean-runtime-checkout> --lean-bin <lean-4.33-bin-directory> --output-name run-001
python validate_observation.py --root <clean-runtime-checkout> --run <scratch-directory>/run-001
```

Use a new scratch directory/run number rather than writing into this archive.
Omit `--reuse-provider-run` for a new independent provider build. The helper
uses bounded serial compiler invocations; the validator requires the complete
generated run, including providers. The command uses the same source code as
run-004 but does not promise identical nondeterministic timings or nonces.

The receipt binds the helper and all source/gate inputs. Its success flag is
not imported by the production QA loader. Source-association review and the
remaining pilot/course/learning replays are separate release obligations.
