# Search cost and complete-route coverage

This standalone Python diagnostic compares what a proof session retrieved
before its first submission with what it retrieved by the end. Two sessions
can finish with the same coverage even if one found a complete route only
after submitting.

Run the synthetic tests from the repository root with the standard library.

```sh
D=benchmarks/quantumcomputingbench/tracks/lean/retrieval-budget
python3 -B -m unittest discover -s "$D" -v
```

With that directory on the Python import path, an evaluator can call

```python
from retrieval_budget import retrieval_budget

summary = retrieval_budget(session.report(), task["interfaces"], rubric["routes"])
```

The caller supplies a trusted, already matched session, interface corpus and
reviewed whole-root alternatives. Keep the inputs and summary evaluator-side.
The function checks the fields it uses, including search limits, the recorded
retrieval count and exact returned entries. It does not authenticate a report,
check rubric provenance, reconstruct searches or run a model or compiler.

* `coverage_by_call[k]` measures the first *k* successful searches, starting
  at zero. Empty and repeated returns cost one call each. Blocked and rejected
  searches have separate counts. Only observed prefixes appear. Call counts
  alone cannot measure compute time.
* An unrecognized action has no effect on coverage. Its recorded rejection
  or block must match the session state, with no returned entries. A timeout
  can leave a logged event outside the charged action count.
* Target coverage counts distinct returned targets over the union of all
  required names. A route completes when every required name of any one
  whole-root alternative has appeared. The function rejects routes carrying
  local obligation fields. The caller must still verify the scope of each route.
  `first_complete_route_call` is null if no route completes.
* `before_first_submit` freezes the prefix immediately before the first
  recorded submission, even a blocked or rejected one. It stays null if
  there was no submission. In `proof_dag` mode the first submission may target
  a helper. `final` covers the entire recorded session.
* Closed-book sessions have unavailable coverage and null snapshots. The
  submission flag and search counts remain observable. This exposure disables
  scoped search while keeping imported declarations accessible.

The result contains aggregate observations only. Retrieval alone establishes
neither premise use nor proof correctness. Existing scores are unchanged.

## Session compatibility

The [integration test](test_session_prefixes.py) generates 2,048 toy
sessions across both exposure modes and both proof modes. It compares
the final metrics and available pre-submission snapshots with the
[existing scorer](../../../src/qcb_capabilities.py) on the same recorded
events. This exercises the [session API](../../../src/qcb_proof_session.py)
including invalid submissions and exhausted search budgets. No model,
real task catalog or proof verifier is invoked.
