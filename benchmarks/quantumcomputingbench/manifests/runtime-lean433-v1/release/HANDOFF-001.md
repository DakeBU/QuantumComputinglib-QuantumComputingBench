# Current release preparation 001: frozen for independent review

Identity: agent-task:lean433-current-qa-map.
Status: PENDING_RELEASE_NOT_ADMITTED. No admitting implementation, current
selection, website/CI integration, Lean execution or current benchmark pass.

## Delivered

Only NEW files: `src/qcb_current_release.py`, `scripts/current_release.py`,
`tests/test_current_release.py` and this `release/` packet. Exact raw code/packet
hashes and test observations are in `verification-001.json`.

Requirements digest:
`aa67239bd652cbd64121308927bcdc23c0fc2b6b20053ec415bacd447a2e3ef8`.
Candidate digest:
`b4511319e1afcd9cff43ea3e7e84c7654515e5c0c320c3e1611b6c377bd57a8f`.

Strict input002 digest dfb72782... and public projection4914dbb1... are reused
without edits. Every public source-checked API invokes their exact207 raw/LF
source/config and1267 protected-corpus relation; no .lake/_out fallback or read.
Source catalog5269..., runtime32, requirements digest and future qualification
digest are separate. Future qualification digest remains null.

`audit_release(exact_version)` recomputes source requirements and compares both
frozen records. It returns PENDING only. `load_current_release(exact_version)`
ALWAYS refuses this stage, even if callers re-seal a fake admitted candidate.
32 mandatory unintegrated components are recorded:12 reference scopes,7 review
bindings,11 historical supplements and2 release/publication-stage obligations.
Some reviews/results may exist elsewhere; nothing is silently imported as green.

## Reusable APIs (all non-admitting)

* `prepare_course(1..7)`: actual sealed cumulative plan with sole task_hash entry
  substitution; all original task/plan hashes retained. Reuses unchanged
  qcb_lean_course.validate_course/coverage and fixed original graph. Counts are
  9,13,18,21,23,25,29. Four original pilots remain in EVERY plan;25 is only the
  total of new cohort tasks, not the cumulative course size. All identities,
  split/family/contracts, prerequisite ordering and AND obligations are checked.
* `export_prepared_course(course, split/mode/exposure)`: strict source check,
  exact projection equality, unchanged export_course/ProofSession algorithm.
  No reference answers or implicit approved qualification is added.
* `prepare_reader_inputs(version)`: safe historical item wrappers retain distinct
  original_item_digest/projection_digest; cumulative29 course,16 diagnostics,
  three native views/seven exacttext snippets and three warmups. No historical
  private assessment epoch is relabelled current. stable remains false.
* `prepare_proof_variant(case, replacements)`: exact original role/hash mapping,
  explicit selected proof strings and exact derived allowlist. Task/negative
  controls cannot change. ALWAYS UNAPPROVED; no reviewed/accepted version can be
  manufactured by this function. Failed predecessors and independent review plus
  actual full replay are required before any later approved proof selection.
* `validate_replay_binding` / `validate_fresh_root_pair`: pure artifact consistency
  helpers for retained raw requests/replays/bound replies, runtime/pipeline/source
  hashes, nonces, final flags, targets, dependencies, axiom/type rejection and
  submission/fresh-final proof equality. Return authenticated_execution:false,
  admitted:false. NOT a full protocol qualifier, proof approval, compiler replay,
  provider validation or authentication of claimed execution. They may NOT be
  used alone as release admission; all registered sessions and exact actual
  receipt adapters/reviews remain an explicit later objective.

CLI commands require `--version qcb-current-lean433-v1`: `prepare` writes once,
`audit` is read-only, `inspect-course --course-version N` shows pending pairs,
`load` fails. Prepare refuses any existing packet; no attempt is overwritten.

## Verification and retained failure

21 new tests pass; all56 new preparation/input/release tests pass11.810s.
Guarded21 tests plus REAL prepare/audit/load and reader/source APIs attempted
zero .lake/_out accesses. prepare/audit exit0 but remain PENDING; load exits1.
No gate/reference success is inferred from unit success. Synthetic replay-shaped
fixtures are explicitly disclosed in tests and never written as actual receipts.

The first implementation draft incorrectly treated25 new cohort cases as the
entire cumulative plan. The unchanged exact-membership gate rejected it (first
18-test run:2 errors). Private failed code/note retained; no candidate or original
artifact was overwritten. Parent supplied the sealed-plan correction and a new
regression checks all four pilot hashes/IDs in every cumulative plan. The old
dispatch design's29-count was correct and was not changed.

## Next boundary / required independent review

Review these NEW bytes and the pending/source/task boundaries first. No frozen
preparation002, input002, historical question/answer/task/core/split/score,
verifier, website, workflow or CURRENT selector was edited. No Git writes or
heavy builds were performed; no subagents.

Then separately freeze actual proof successor packets and all12 receipt adapters
(including native/fixed), complete session/control/final/nonce/provider accounting
and distinct scope/release reviews. Export historical supplements using the
unchanged pinned historical loaders with public privacy projection, keeping old
assessment/profile scientific epochs. Add a separately reviewed ADMISSION stage
instead of editing this candidate into success. Only after that may explicit
website/CI dispatch and all mandatory publication gates be integrated.

Failure class for activation: API_BLOCKED pending required actual evidence and
admitting integration. No mathematical/source failure is inferred. Stage one is
dependency-ready preparation, not completed Lean4.33 QA admission.
