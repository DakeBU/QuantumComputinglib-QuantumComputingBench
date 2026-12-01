# Runtime inputs 001: independent bounded REJECT

Reviewer: `agent-task:runtime-inputs-review`  
Evidence class: exact-byte Python/input integrity review; not reference execution, mathematical review, current QA, or main admission.  
Observed authoring HEAD before/after: `890aa4c256dad2f605970db9814801758ad942b9`. Runtime remains `32a5cc29db08839cd2429e0d60ad3a386c4223d7`; neither commit is relabelled as the other.

## Blocking finding: recorded accessors do not freeze the learning constructor

The actual module `benchmarks/quantumcomputingbench/src/qcb_runtime_inputs.py` has two missing checks in combination:

- `_preparation(live=False)`, lines224-233, validates the207 Lean/configuration source bindings but does not revalidate the preparation's protected historical Python artifacts. The three-file input pipeline does not include the imported historical learning constructor.
- `_learning_cases`, lines388-406, imports `qcb_learning_validity.challenge_task` and trusts its resulting original task. It never compares that task's digest with the actual sealed `reports/learning-validity-v1/reference-checks.json` task-hash rows. `pair_task` checks only that the runtime task differs from this newly reconstructed original in `library_revision`.

`load_reference_input`, lines477-490, accepts a self-consistent re-sealed candidate when it equals `build_inputs(root)`. This is real recomputation, but it cannot establish the omitted historical constructor/task relation. The accessor's claim at lines496-497 that originals are checked against historical checkpoints is therefore not enforced for this branch.

### Independent adversarial reproduction

The owned `review_checks.py` read the actual historical helper source, compiled an in-memory copy with exactly its target-assignment line changed to `target = "True"`, and exposed those changed bytes through the existing read abstraction. No repository file was changed. Its changed helper SHA256 was `72db9255aa8901c974b65415dfd7f74a26b20690fa705688ea39d314a124275a` (actual original `657a4c021fde46d1d2a1d0d0b1806475bc78d1c919eafdfd261b15343c11da65`).

The real source builder generated a candidate under that changed constructor. Only the fixed candidate-file JSON read was then replaced in memory by that re-sealed candidate; no input builder, digest function, task validator, source checker, learning case builder, or public accessor was replaced.

Observed controls and result:

1. Changed candidate JSON alone: rejected by exact recomputation.
2. Changed helper alone with the actual frozen candidate: rejected by exact recomputation.
3. Changed helper plus its re-sealed candidate: real `load_reference_cases("learning-validity")` returned all16 cases, every target `True`, with all16 original-task hashes differing from the actual historical reference rows.
4. The three-file pipeline, historical catalog, preparation, projection, runtime and proof pins were unchanged. The input digest honestly changed to `0c028b5d8710d6323e1a3ce19e61cf0f852ea715b8a75383be1edc2664aa9beb`; the defect is the unverified historical identity, not a hash collision or reuse of the old input digest.
5. Recorded construction made zero reads of the changed helper through the source-binding abstraction.
6. Calling the existing source-only `association.protected_artifacts(root)` rejected the same changed helper. Live input validation also rejected it before provider reads. Thus this is a bounded recorded/API integrity gap, not a bypass of live validation or the strict reference verifier.

The first changed original-task hash was `d928a414bf37515c23f2551cb6a4a513c2527ae155e461e74092af638bf5d37b`; its actual sealed historical hash remained `7461f5fb58cbbf23649374c90e03d20f0797d20f2cf6e964ac53d73de275aa0d`.

This is not an assertion that arbitrary hostile Python execution can be contained by these checks. It is a concrete missing frozen-input relation under ordinary constructor/source drift. A self-consistent new pending packet must not silently redefine which historical task was preserved.

## Positive checks and limits

The actual frozen packet is not shown to contain changed targets. Independently comparing every learning original hash against the actual sealed reference rows found16/16 equal. All45 actual task pairs validated, with exactly `library_revision` changed;29 are course/pilot and16 are learning. Actual recorded and live CLI validation both returned `PENDING_INPUTS_NOT_ADMITTED`, `admitted:false`, `current_benchmark_pass:false`, and no replay claim.

All15 default unit tests passed under an audit hook rejecting every file open with a `.lake` or `_out` path component. The actual recorded CLI, actual accessor, and adversarial recorded probes also completed under that guard:6296 guarded opens, zero forbidden-open attempts. Unit tests are synthetic Python-only checks, not source proof or historical execution. The test named `test_source_item_and_original_sealed_task_are_not_caller_relabelled` only changes a pair's claimed hash and does not exercise the missing sealed learning-row comparison.

Historical `load_history` reconstructed and checked all198 original whole-item digests and all nine contract fields against the known catalog. The2610-row source inventory retained its fixed digest. Exactly one inherited metadata field was redacted; exactly one original/projection digest differs; all11 other metadata values remain relative. The public projection retained no reconstructed private value. This review did not rerun import from the private original export directory; import-time receipt/file-hash and exact-redaction logic was inspected, and the actual projected artifact was revalidated. The helper is a fixed-snapshot projection, not a general cross-platform privacy sanitizer.

The actual complete builder/packet equality checked the seven native literal snippets across three views, and three warmups. These counts are input-integrity observations, not renewed decoder/source association, proof execution, or reference acceptance.

The original1267 protected tracked QCB artifact map was independently recomputed before/after and unchanged, with canonical digest `484bcc02fbc6967b12407478769fd9f15e1616d4f926c7127bff3d90e7b8bca9`. The16 explicitly recorded input/control files also had identical raw/LF/blob hashes before/after. All Git reads disabled lazy retrieval. No author files, old loader/checker/verifier/scorer, targets, splits, CI, CURRENT, Git objects/index or Lean outputs were written by this review. No Lean/build/reference/model run was launched.

## Required bounded repair and disposition

Do not accept these exact source bytes as the completed input-integrity package. Preserve this candidate and issue a separately frozen successor. In recorded mode, validate the complete relevant historical helper/source corpus against the pinned protected-artifact policy without opening providers/gate (the existing source-only comparator demonstrates feasibility). Bind each learning original-task hash to the actual protected historical reference row, as course/pilot already bind theirs. Add adversarial regression controls for helper drift, self-consistent re-sealed JSON, and changed sealed learning-row relations while retaining the no-`.lake`/`_out` guard.

This REJECT applies only to input001 integrity. Preparation002 acceptance is unchanged; the strict live boundary worked in the probe. No current reference failure is repaired, relabelled, hidden or accepted. No current benchmark/QA/main/source/scientific status is promoted.

## Exact evidence

Actual input bundle digest: `497a3542d32b81b262381b4d80e01a69cdc6da378d32371b036c29ca06255a80`. All three new source files have raw bytes equal to their LF-normalized bytes:

| Repository-relative input | Raw/LF SHA256 | LF Git-blob SHA1 (computed, not an object-write claim) |
|---|---|---|
| `benchmarks/quantumcomputingbench/src/qcb_runtime_inputs.py` | `5e22c8dfbe8c9bbf4804fb9ccb034e8e810d94c760b3d39adccf5592b373256b` | `7fe6cf808f21e01b8f47196aab6180173f0c0600` |
| `benchmarks/quantumcomputingbench/scripts/runtime_inputs.py` | `74c3fecd64b2378aa9a358c967f3a3e7ba8774ebb3fac091b9643e6df1d12958` | `134975e5b9aa0f074b957979c959a39736b66e40` |
| `benchmarks/quantumcomputingbench/tests/test_runtime_inputs.py` | `e4162f193c0498e7ad378967657c9cf6c0c5f356f601596a1e4f4af33a31e659` | `75921ccf2df25a03a0ea2e678baaeaa83743e7e5` |

`reference-inputs.json` raw/LF SHA256: `284a37a6b0cddc17e84913a1f3c441718e47a4bed6b1cfd83c171cf2375a59b3`. `historical-projection.json`: `c6b97ff4b5b7173469e9c83eadb9e8d7715a5671003a9cd4baa15d403815e73c`. Historical learning `reference-checks.json`: `43dc86a23ca208517be891f6e12838facd4c85fb4d4db96725f7ff32ea740e01`.

Owned `observations-001.json` SHA256: `62081b9f63863e548859c12228866e0495ddb30d39af9e6610f6f5f1a9e349a5`. Owned `review_checks.py` SHA256: `9e63c78bc089b4a19713de832616b1c395ac5fac4c59285d28abfb9b3f190f2d`. Observations record all control hashes, all16 actual sealed-learning comparisons, exact CLI/API results, and the successful and rejecting adversarial controls. Paths in this report and receipt are portable; private source values are not reproduced.
