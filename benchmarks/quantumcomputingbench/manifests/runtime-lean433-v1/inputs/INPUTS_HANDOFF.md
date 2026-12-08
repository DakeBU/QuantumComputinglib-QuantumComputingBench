# Pending runtime inputs: exact API handoff

Status: PENDING_INPUTS_NOT_ADMITTED. No existing loader, validator, verifier,
scorer, source question/answer, core, split, CURRENT pointer, site or CI dispatch
was edited. No Lean/model run was performed by this package.

## First concrete API

Import qcb_runtime_inputs from benchmarks/quantumcomputingbench/src:

```python
cases, identity = load_reference_cases("course-v7")
```

Supported case scopes: course-v1 through course-v7 (5,4,5,3,2,2,4 cases),
obligation-pilot and sequential-pilot (2 each), learning-validity (16 polarity
tasks). Every returned case has task, task_pair, references and allowed_proofs;
course cases additionally retain exact controls/negative_controls, and pilot
cases retain their wrong_reference and original authored helper-name rewrite.
These are compatible inputs to existing strict AuthoredReferenceVerifier and
the original authored cohort check functions. No new execution driver exists.

task_pair binds the entire original_task, original_task_hash, runtime_task,
runtime_task_hash, and changed_task_fields:[library_revision]. For sealed course
tasks the original hash is checked against its actual historical plan entry;
pilot constructors are checked against actual sealed historical checkpoint
task hashes. Only the runtime pin changes from f2cba045… to32a5cc29…. Imports,
universes, targets, dependencies, interfaces, mathematical question, assumptions,
conventions, core, family, split and frozen snapshot are identical. The strict
verifier still enforces the actual clean runtime checkout pin and full gate.

```python
batch, identity = load_native_views()
fixed, identity = load_reference_input("fixed-pack")
```

The native batch has the same three formal targets/proofs, current source
bindings and the seven exact relocated literal snippets. The entire blinded
packet equals the actual old packet. Original decoder metadata remains
historical; no new decoder run or automatic current semantic acceptance is
claimed. The fixed input names the exact protected ReferenceChecks.lean pack
and all three authored warmups; the existing fixed-pack runner owns its named
root audit. Neither accessor executes these inputs.

## Historical catalog without a mirrored loader

historical-projection.json derives from the parent's actual unmodified
qcb_curriculum.load_catalog() observation at clean historical b5373332….
The complete catalog is recomputed to its original hash5269b9f2…; all198
whole-item digests and all nine contract fields are checked. The original
5153-node frozen graph is referenced by exact source pointer and digest. The
actual historical receipt and full2610-file raw/LF source inventory are bound.
Nested catalog verdicts describe the historical context, not current admission.

The original raw items export remains PRIVATE and was not copied. Exactly one
nonsemantic field is removed: plan209 /reviews/0/provenance/reviewed_at_private_path.
The other eleven relative reviewed_at_private_path values remain unchanged.
Each row retains original_item_digest separately from projection_digest. The
redacted value is NEVER printed or stored in the public projection. Its exact
canonical review-file path, JSON pointer and source digest permit private
in-memory reconstruction of the original item; load_history verifies its full
original digest without returning the reconstructed private object. Question,
answer, rubric, hypotheses, graph, source and split semantics are untouched.

## Explicit recorded versus live checks

```text
python -m unittest discover -s benchmarks/quantumcomputingbench/tests -p test_runtime_inputs.py -v
python benchmarks/quantumcomputingbench/scripts/runtime_inputs.py validate-recorded
python benchmarks/quantumcomputingbench/scripts/runtime_inputs.py validate
```

Default tests are hermetic Python-only synthetic observations. They require
neither the private historical export nor any compiler gate/provider.

validate-recorded and the read-only accessors verify all207 current raw/LF
source/configuration bindings, actual source proof digest, toolchain and202
source-module names, plus exact recorded gate metadata. They do NOT read .lake
providers or the actual _out gate, and are labelled
RECORDED_INPUT_SOURCE_CHECK_NO_EXECUTION. Missing/changed sources always fail;
there is no fallback to recorded success. A Python open-event audit-hook check
that rejected all .lake/gate reads completed successfully with zero such reads.

prepare and validate additionally invoke the unchanged strict preparation002
validator: all204 local provider bytes and the actual _out/lean433/lean-gate.json
must exist and match. This is a live context/binding observation, not a new
library/reference execution. Provider-free CI must explicitly use the recorded
mode and may not advertise it as a rerun or current formal admission.

All results still say admitted:false/current_benchmark_pass:false. Identity
keeps source_catalog_hash5269… distinct from runtime_association_digest9a8…
and input_bundle_digest497a3542…. Runtime stays32a5cc29…; later authoring commits
are not relabelled as that execution. The source-association001 finding is not
silently forwarded as approval of this new input packet.

## Frozen evidence and next action

verification.json records exact hashes and actual15 unit tests, real live
validation, guarded recorded validation and all45 task-pair checks. Earlier
successful pending packets are retained under attempts, not overwritten.

Obtain a distinct exact-byte code/input review, then separately bind the actual
reference receipts and accepted source/graph/native/warmup associations to this
version. The parent's concurrent reference driver is separate; this package
does not duplicate or claim its runs. Current reader/CI/site dispatch and full
publication admission remain future independently reviewed work.
