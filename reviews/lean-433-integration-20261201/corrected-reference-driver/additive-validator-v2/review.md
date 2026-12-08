# Additive validator-v2 independent review

Verdict: **ACCEPT for the explicitly bounded recorded-metadata/source consistency claim**. Reviewer: `agent-task:corrected-reference-driver-review`. Date:2026-12-01. This is additive: the old REJECT-001 remains unchanged. No proof repair, actual-execution authentication, natural-language equivalence, current QA, benchmark or main admission is approved.

I read both complete frozen v2 modules and coordinated file ownership with the fresh worker. Only my separate review artifacts were written. The actual v2 CLI was invoked with `--no-write` against the clean pinned runtime and completed v1/v2 records. Neither the old/new validators, original runs, old integrity receipts nor the fresh worker's tests were edited. No new `integrity-v2.json` was emitted by this review.

## What changed and was independently checked

`session_integrity_v2.py` derives the exact DAG/control action inventory and summary slots. It checks raw replay/reply field sets and multiplicity, action-derived node/final flags, exact class/isolation booleans, runtime/proof/compiler/verifier-source bindings, nonzero typed hashes/nonces, status/axioms/exit/timing, all raw/reply/summary correlations, reconstructed generated source, saved attempts, final observations and accounting. The CLI separately reconstructs canonical cases from original fixtures/plans and the fixed11-proof successor packet, compares actual case contents, and reuses the unchanged course receipt validator. These are concrete consistency checks, not authentication of self-supplied execution claims.

The actual completed baselines passed: v1 reported37 native executions; v2 reported39. Seven independent full-CLI negative controls all returned exit2 and `integrity_checks_passed:false`:

- Old wrong replay node, wrong verifier pipeline hash, nonboolean final flag, wrong execution class, and `isolated:true` all reject with their specific binding error.
- The old matching zero64 raw/reply request-hash mutation rejects the nonzero hash check.
- A matching **nonzero** raw/reply request-hash mutation, with the independently saved summary unchanged, rejects the raw/reply/summary relation. This establishes more than a special-case zero filter.

These probes change only in-memory read observations; actual builder/checker/digest/source-generation functions remain intact. Every CLI invocation used the real source and `--no-write`.

## Explicit retained temporal limitation

I additionally changed every saved copy of one request hash—raw replay, full reply, attempts and manifest summary—to the same nonzero value. The course validator accepted this fully correlated synthetic view. This is the documented boundary, not a new claim of temporal recovery: the original course verifier did not export request ID/timeout/monotonic deadline metadata, so the complete original request digest cannot be reconstructed retrospectively. V2 explicitly records `course_temporal_request_hashes_reconstructed:false`, explains the missing metadata and limits itself to correlation plus source/sequence consistency.

Therefore an externally sealed original manifest/raw provenance remains a separate admission input. The checker cannot distinguish all consistently replaced opaque hash copies by metadata alone, and its result must never be described as execution authentication or a cryptographic certificate. This review accepts that narrower declared claim; it does not erase missing data or approve an authenticated/full-QA evidence class. Learning's retained temporal metadata permits a different reconstruction boundary, but I did not execute v4/learning validation in this review or forward another worker's observations as mine.

## Read-only and provenance evidence

All25 observed source/completed-input files had identical raw/LF hashes before/after, including both new validators, old helpers, both completed run trees, the strict source/session/receipt helpers, fixed repair packet and gate. The reviewer guard recorded0 write attempts,0 forbidden subprocesses,0 provider opens,20 narrowly permitted read-only Git pin/status calls and12 gate opens including hash snapshots. No compiler was launched. V2 does read the actual gate for metadata comparison; this must not be called a provider/gate-free replay or a new gate execution. Git lazy fetch and optional locks were disabled.

The first reviewer guard rejected Windows' string-form subprocess audit arguments; only the owned guard was adjusted to match the same two exact read-only Git commands. The completed tests above then passed with no production or worker edit.

Exact source bindings, raw SHA256 = LF SHA256:

| Portable helper | SHA256 | Computed LF Git blob |
|---|---|---|
| `session_integrity_v2.py` | `cabf194698a992302787cd02c29c5f378566430f6f621a9970789367a4eccecc` | `2ebb0e71207f316fabcc9bf9e1b04fc91e275fae` |
| `validate_full_corrected_v2.py` | `309b843b627bf3ba82b5e287cadde24e0d15baf9a617f75386ba4980c7f60546` | `a007a0563a2d83ad6107e057352da5f657b4f5ea` |

The exact completed artifact hashes and every rejection/pass are in `observations.json`, SHA256 `2b30060bed9a6b7ab27be4dbcb3bb3e5da99df0dd7ca4e3ef256120ddaf0204d`. Executed portable `review_checks.py` SHA256: `88a69250f768e5a04f640ac439b66349a85b30548d68dbf3b6107d1b5026a898`. Neither artifact contains private raw diagnostic text or fixed local paths. Source/runtime/work/run locations are explicit arguments or portable identity labels, not embedded local-user paths.

Reproduce with the portable helper and explicit existing directories; it never writes run evidence:

```text
python -B review_checks.py --root <clean-runtime> --work <helper-directory>
```

The new receipt binds this distinct review. Old checker rejection, original failures and original successful records remain preserved. Any later new integrity-v2 files must remain additive and bound to these exact bytes; separate actual-reference, proof, external-provenance, review and admission gates remain required.
