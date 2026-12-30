# Do equal limits allow both strategies to finish?

A four-node example can complete every DAG submission and still miss the
final replay. The provider loop checks the serialized size of the **next**
request before sending it. That request includes the full previous turns,
the current frontier and the same context rendered again inside the user
message. Checking extra obligations can therefore exhaust a byte limit even
when all the [action and verifier counts](../completion-budget/README.md) fit.

## Reproduce the comparison

From the QuantumComputingBench directory, run

~~~sh
PYTHONPATH=src python3 -B -m unittest discover -s tracks/lean/paired-limits -v
~~~

The tests run the [provider loop](../../../src/qcb_model_loop.py) on a fictional
graph with a shared prerequisite. An in-memory recorder measures requests at
the scripted provider boundary. The tests also read back the saved episodes
and compare the offline byte measurements with the recorder. Temporary
directories are removed after each run. No Lean process, model, credentials
or network connection are needed.

The cutoff test first measures both schedules with the default fixture
limits. Whole-root mode uses five provider calls. DAG mode uses eight.
Both include an explanation, a search, a deliberately unsuccessful submission,
the required successes and a replay. The test sets the same new byte ceiling
for both modes, midway between the largest preceding request across the two
schedules and the final DAG request. The margin allows check timings to vary
in the rendered history.

| Result with the smaller limit | Whole root | Supplied DAG |
| --- | ---: | ---: |
| Requests sent | 5 | 7 |
| Accepted fixture obligations | 1 | 4 |
| Final replay sent | Yes | No |

This synthetic counterexample uses a temporary ceiling. No stored configuration
changes. Another test rejects oversized submissions before verification.
Four requests are sent and no verification is charged in either mode.

## Check the v7 course shapes

From the same directory, run the optional integration check.

~~~sh
python3 -B tracks/lean/paired-limits/compare_shapes.py
~~~

The check retains only node order, root choice and prerequisite edges.
Each run uses the same fictional context, fresh temporary storage and
anonymous nodes with trivial targets. The course reader supplies no
provider instructions, proofs or model inputs. After each pair the
recorder's byte counts must match the episode logs. Completion must
match the [offline schedule](../completion-budget/README.md) for that
shape and the totals must agree with the validated course.

The script runs 116 pairs with the default fixture byte ceiling. The
scripted strategy always explains and makes one failed submission.
The approved interface also adds one search. An eight-call ceiling
matches the numeric call limit in the blank operator template. The
second ceiling covers all three extra turns on the largest graph.

| Calls allowed | Search available | Whole-root completions | DAG completions |
| ---: | --- | ---: | ---: |
| 8 | Yes | 29 | 16 |
| 8 | No | 29 | 21 |
| 13 | Yes | 29 | 29 |
| 13 | No | 29 | 29 |

The rows measure scheduling on 29 graph shapes. Actual task text,
proof sizes and feedback would change the serialized requests. The
measured bytes belong only to the fictional runs.

## Use the offline checks

With `src` and `tracks/lean/paired-limits` on the Python path, supply the
two complete runtime configurations in the order shown. For the second
call, supply one trusted evaluator view and the two private fixture episodes
as decoded objects.

~~~python
from paired_limits import matched_profiles, fixture_pair

plan = matched_profiles(root_config, dag_config)
observed = fixture_pair(view, root_config, dag_config, root_episode, dag_episode)
~~~

* `matched_profiles` accepts validated formal run configurations for planning.
  Only `condition.mode` may differ. Model, adapter, sampling including seed,
  exposure, session limits and provider limits must agree exactly. JSON
  numeric types are significant. This uses the driver's runtime validator.
  A plan grants no permission and makes no call.
* `fixture_pair` accepts only synthetic formal episodes with the current
  fixture model and adapter identity. The expected evaluator view must carry
  the execution registry's allowed conditions. Both episodes must match
  that view, the corresponding configuration, reference lineage and current
  harness sources. Run identifiers must be distinct. Supply original task
  inputs and independent expected profiles, not profiles inferred from the
  reports.
* The comparison checks request and response bindings, exact retained history
  in both representations, observations, synthetic usage and event counts.
  Accepted nodes, recorded attempts and the final replay must agree with
  the session totals. A provider request can reach the tool without reaching
  the verifier. `final_replay_sent` counts a replay sent to the fixture verifier.
  The same system instruction must appear in every recorded request. Supported
  outcomes are fixture protocol completion and budget exhaustion. Unsupported
  records, including unreconciled usage and replies truncated by the outer
  tool envelope, raise a generic error without partial counts.

## Interpretation

`total_request_bytes` and `peak_request_bytes` cover only requests actually
sent. The peak is null when none were sent. Each size is the length of
`json.dumps(request, ensure_ascii=False, allow_nan=False).encode("utf-8")`,
with the driver's spaces and escaping. On-disk indentation, compact digests,
HTTP traffic and tokenizer counts measure different things.

`request_byte_stop_reported` identifies the driver's explicit byte-limit
reason. A rejected request never enters the call log. When a prior request
exists, the check reconstructs an upper bound from the next history,
frontier and preceding instruction to reject impossible reports. It cannot
measure the rejected request or check that bound before the first call.

Keep inputs private. The result contains counts, a ceiling and flags only.
The checks assume trusted, already decoded JSON. They cannot authenticate
logs, verify the provider implementation, reconstruct exact wall-clock
deadlines or certify proofs. Matching declared ceilings does not establish
equal realized compute. Fixture outcomes provide no evidence of model
performance, independent proof discovery or a causal effect of feedback.
