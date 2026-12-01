# Corrected reference integrity review001

Verdict: **REJECT the frozen course integrity checker as a complete replay-binding attestation**. Reviewer: `agent-task:corrected-reference-driver-review`. Date:2026-12-01. Failure class: `IMPLEMENTATION_FAILED` in integrity validation, not mathematical/source falsehood. No actual proof result is refuted or changed, and no QA/main/scientific admission is made.

Scope: actual frozen orchestration source, validator, session-integrity helper and imports; a read-only structural baseline and adversarial probes against completed `full-corrected-v1-run-001`. No validator was run on live v2/v4/learning records. No helper or run record was edited. No Lean, child compiler, Git or `.lake`/`_out` operation was performed by the probes.

## Verified blocking findings

The course branch of `validate_full_corrected.py` delegates raw replay checks to `session_integrity.audit_sessions`, then separately validates manifest summaries through unchanged `qcb_reference_receipt.validate_course_receipt`.

`session_integrity.py:50` reconstructs only source-generator inputs: target, proof and dependency target/proof strings. Lines66-72 compare source/proof hashes and an echoed subset of reply fields. They do not bind replay `node_id`, typed `final_replay`, `pipeline_sha256`, `execution_class` or `isolated` to the actual event/expected pipeline. The later manifest-summary validator does not inspect these raw replay fields and is not a substitute for those missing comparisons.

Independent in-memory mutations of one replay each were accepted by BOTH `audit_sessions` and the REAL complete `validate_full_corrected.py` CLI:

- `node_id = "independent_wrong_node"`;
- `pipeline_sha256 = zero64`;
- `final_replay = "not_a_boolean"`;
- `execution_class = "synthetic_fixture"`;
- `isolated = true`.

Each full CLI run still printed `integrity_checks_passed:true`,37 executions, and exactly the original integrity hash `5436cc61cac724b18acf01eebbde897eec15ee82267159b72213741992a98742`. These are contradictory provenance/binding fields, not a demand that an offline checker authenticate arbitrary external execution. They should fail even a consistency-only checker.

A second related gap is temporal request binding. Course replay records contain no `request_metadata`. The helper compares replay `request_hash` with its event reply's echoed hash, but never reconstructs the full `qcb.obligation_check.v1` request. Replacing BOTH of those fields by zero64 passed the same complete CLI with identical output. The unchanged manifest summary remained independently valid because no raw-to-summary request binding was checked. The real `ProofSession` request includes serial ID, dependencies' receipt/proof hashes, timeout and monotonic deadline; source reconstruction alone cannot recover that digest. Learning's unchanged validator does retain and reconstruct temporal metadata, but that does not establish the course branch's missing relation.

The full probe did not replace the driver, digest, source generator, `audit_sessions`, old receipt validator or CLI assertions. It replaced only the completed raw-session JSON read in memory. The current files on disk remained authentic and unchanged. A process audit hook prohibited all writes, subprocesses/Git/compilers and runtime-artifact reads; all three attempted-operation counters were zero. Existing immutable output comparisons ran normally and still accepted these inconsistent views.

## Baseline, positive findings and retained boundary

The genuine completed v1 baseline passed its existing validator and all five registered summary-tamper regressions. The records report37 compiler executions:27 positive kernel replays and10 expected rejected controls, with37 generated source hashes reconstructed and zero failed positives/controls. These positive source/proof/diagnostic checks are salvageable; they do not make the omitted metadata checks true.

I read the full guarded orchestration and compared its course action topology with `lean_course.check_references` and learning topology with `qcb_learning_reference.replay_references`. It preserves supplied-DAG submissions, negative controls before the root, distinct fresh final root check, and fresh root-only standalone controls. Standalone controls are not relabelled completed two-check sessions. Original v1/v2/v4 and learning PROFILE ceilings are reused. The new orchestration is explicitly new, not falsely described as the unchanged high-level driver; it calls the unchanged strict verifier/session APIs without monkeypatching them.

The RAM guard observes free physical memory before each verifier initialization and submit/final/control call. Below8GiB appends `ENV_BLOCKED` and stops before that call; it does not kill an active proof. This is an observed pre-call guard, not a reserved-memory or per-process cap. Timeouts/resource failures must remain environment/budget failures, not mathematical counterexamples. The unchanged verifier/session error classes and pending/unadmitted manifest flags are retained. Post-run context/helper flags still require separate checking; a diagnostic status string is not qualification.

Actual sidecar checks independently matched all11 original/candidate proof hashes and runtime task bindings. All45 candidate task objects and task pairs equal accepted input002; completed v1 task/proof/control/negative/allowlist content matches the exact sidecar. The original learning packet equals the frozen repository cohort. Repairs raw SHA256 is `de9fd27e9eaa17d6a98f40b389677893a81ea4999ad55a4e4debb4670e690763`; candidate-inputs raw SHA256 is `4019c2616ba98b4f4de443070e0a37c21b654b5c9a561ed422d81b3896489de0`. This is integration identity checking, not another mathematical verdict on the11 proof repairs or an acceptance of their ongoing execution.

Public output uses explicit scrubbed copies, while private diagnostics/source strings are preserved. The current complete validator's privacy scan passed on the existing v1 public JSON. This is no claim of a general-purpose path/secret sanitizer. Public/private artifact hashes and source provenance must remain distinct; new reviews must not copy private diagnostic paths into public reports.

## Required bounded repair

Preserve these exact failed checker bytes and completed/live run artifacts. Issue a separately frozen additive checker. Require typed replay node/final/class/isolation fields, actual strict-verifier pipeline hash, nonce/field equality with the correct event, and raw-to-manifest summary binding; add the accepted-inconsistent-view probes above as rejection controls. Bind the final attestation to the exact raw/session/case/manifest/source inputs it examined.

Retained records already contain enough data to strengthen node/final/pipeline/class and source/proof checks without automatically rerunning Lean. However, missing course temporal request metadata must be explicitly reported as unavailable; it cannot honestly be claimed reconstructed retrospectively. A future observational recorder may retain exact requests/metadata while delegating unchanged verifier behavior, without editing or weakening the old verifier/session/scoring/targets. Whether further execution is needed for a stronger evidence class is a separate parent decision, not an instruction to rerun heavy work here.

This rejection does not require stopping or editing the ongoing actual proof runs, does not erase their results, and does not refresh any existing source/proof approval. It blocks only promotion of the present checker output as the requested complete replay-integrity binding.

## Exact evidence

Helper raw SHA256 before/after:

- `full_corrected_references.py`: `6e70f00d2333a6dfb2bb3a8bb452e17fe028903bc8c6addac8def6d21e5911e2`;
- `validate_full_corrected.py`: `87e238561b5fb29cf9cb0672b6bd815b386ff74778ea7299406328912ac4d5a5`;
- `session_integrity.py`: `34854890c98a2ed1f4a655cf8ad331117f7dbac6ff29c1806097b19c08e42cd7`;
- `course_diagnostic.py`: `2f593feaad2beb0c7c8786b8d47848364cff16cedd617b4384335d8ed5f88dfb`.

Completed v1 raw-sessions SHA256: `4550b7e5b05cc368aa30cdd9bc51bf9f7103af304b5e453ade606e34bff0f292`; manifest: `03779f617d26ae402677d9b385cbb04c5efadddf64df51224e2e0b89ce2b9c06`; full-course-cases: `8385388332dd23c2f9f21d9d3e07b248f56fae2d70f6720c1049aa9d9bf61c40`. All nine helper/run files recorded by the probe had identical before/after hashes.

Owned `probe_checks.py` SHA256: `99db29283839a157cc2d6a07bbe2a48bc33bd31f119416b9496d250d70900b73`. Owned `observations-001.json`: `84dd97d3e6292ad560336cf2d263b8a739aaf2d34aa7064fce36f06df001ee1e`. The helper takes explicit root/work/completed-run arguments, writes nothing, refuses subprocess/Git/compiler/runtime-artifact access, and publishes no private raw source/diagnostic strings. Receipt and observations bind every exact input/output. No accepted public report was written for this rejected checker.
