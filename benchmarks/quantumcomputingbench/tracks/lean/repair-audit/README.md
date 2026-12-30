# Offline audit of proof revisions

The session's `repair_attempts` counter counts repeat attempts on an obligation.
A compiler error, a timeout and a verifier budget block can all appear in that
history. A rejected action with no check does not enter it. This audit separates them
without changing the evaluator or its scores.

## Run the synthetic tests

From the QuantumComputingBench directory, run

```sh
PYTHONPATH=src python3 -B -m unittest discover -s tracks/lean/repair-audit -v
```

The tests construct fictional tasks and scripted responses in memory. They need no benchmark
records, reference answers, Lean installation, model, network access or output directory.

## Audit one in-memory report

Put `src` and `tracks/lean/repair-audit` on the Python import path. Supply an independently
validated evaluator task and the expected session settings from the operator. Use a single
decoded `qcb.proof_session_report.v1` object. Keep raw inputs and exceptions with local
variables private. The caller handles decoding and any duplicate-key checks.

```python
from repair_audit import audit_repair

counts = await audit_repair(
    task, report,
    mode=expected_mode,
    exposure=expected_exposure,
    execution_class=expected_execution_class,
    limits=expected_session_limits,
)
```

Use the original `SessionLimits` object or an equivalent instance. Deriving the expected
settings from an untrusted report would defeat the comparison. Only the aggregate counts,
execution class and fixed interpretation flags leave this function. Invalid or unsupported
inputs raise a generic `ValueError` with no partial counts.

## Read the counts

Each obligation with a reported submission `compile_error` contributes once to
`nodes_with_compile_error`. Its last outcome belongs to one of three groups.

| Count | Meaning for the same obligation |
| --- | --- |
| `revised_text_verified` | A later submission was reported verified with text that never produced a compiler error on this node. |
| `previously_failed_text_verified` | The verified text previously produced a compiler error, including a return to an older version. |
| `unresolved_after_compile_error` | No later submission was reported verified. |

`revised_with_diagnostic_text` counts a subset of revisions. The most recent compiler
error on that node included nonblank diagnostics in the immediate evidence returned to
the caller, possibly truncated. Intervening checks on other nodes do not affect the count.
Text identity uses the exact UTF-8 proof digest, so even whitespace changes count as edits.
These observations cannot establish whether feedback caused a revision or helped solve a task.

`first_check_verified` and `verified_after_api_or_environment_only` cover the other verified
submissions. `submit_checks` and `replay_checks` count calls by status separately. An API
rejection without a check goes into `action_api_blocks`. Exhausted limits go into
`budget_blocks` even when a blocked attempt appears in the session history. A failed
final replay leaves the earlier submission counts intact. All counts are limited to
recorded events. Requests blocked after the action log fills leave no additional event,
so the audit cannot count those blocks.

## What the audit checks

The audit reuses the evaluator's action rules with the verifier replaced by a reader of
recorded receipts. It checks task and policy bindings, state transitions, dependencies,
budgets, proof hashes, unique request and execution identities, approved axioms for reported
successes, truncated responses, counters and the final replay against the accepted root.
It compares the reconstructed report with the supplied report using canonical JSON digests.
The audit depends on the current session implementation, including its internal check method.

The input guard accepts plain JSON values with at most 32 levels, a 10 MiB traversal budget
including eight bytes per visited value or key plus UTF-8 text bytes, finite numbers and
integer magnitudes up to 63 bits. Diagnostics longer than 4,000 characters are
unsupported, including long API exceptions. The audit expects a positive kernel flag
only for a verified trusted local reference and rejects other flag combinations,
including fixture successes that claim a kernel check. The audit rejects incomplete evidence, including a
truncated earlier replay when only the last replay has a full receipt. It checks reported
timings for consistency but cannot reconstruct exact deadlines. Request hashes include
unrecorded runtime data, so only their format and uniqueness can be checked.

A consistent record can still be fabricated. The audit cannot authenticate execution,
establish isolation, certify a proof, infer a mathematical counterexample or score a
model. Fixture outcomes describe a simulation. No action earns a progress label.
