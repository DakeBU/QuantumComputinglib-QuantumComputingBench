# Can a reader find a useful declaration?

This offline pilot implements the [reader study](../../../docs/graph-composition-study.md#test-whether-a-person-can-find-a-proof).
It reuses the public SP005, SP007 and BE112 [proof routes](../../../src/qcb_proof_paths.py).
Each goal includes both practice claims in a single session. A reader sees
each goal once. The pilot adds no benchmark cores, makes no external requests
and computes no mathematical grades.

## Prepare a local session

Use Python 3.11 or later in a checkout with the source modules present.
From the repository root, choose a new directory outside reader access.

~~~sh
umask 077
D=benchmarks/quantumcomputingbench/tracks/structured-graph/reader-study
python3 -B -m unittest discover -s "$D" -v
T=$(mktemp -d)
printf '%s\n' '{"blocks_per_group":1,"uncued_ms":60000,"search_ms":180000}' > "$T/config.json"
python3 -B "$D/readers.py" prepare "$T/run" --config "$T/config.json"
~~~

Save the printed `plan_sha256` with the checkout before collection. Use it
as `PIN` for the empty check and later reports.

~~~sh
PIN=REPLACE_WITH_SAVED_DIGEST
python3 -B "$D/readers.py" report "$T/run" --plan "$PIN"
~~~

The example assigns 12 seats and 36 sessions. The empty journal leaves
every session unlogged. Configuration takes exactly three positive integers.
For a bounded local pilot the planner accepts up to 100 six-seat blocks per
experience group and up to one day in milliseconds per phase.

A fresh random study ID fixes the order and anonymous assignment keys.
The plan binds the schedule, prompts, source locations, public parent
identities, script and time caps. Each report checks the saved digest and
reconstructs the files byte for byte. Keep the entire run local. A digest
cannot authenticate an operator, a clock or the observations themselves.

## Assign the sessions

Use separate novice and experienced groups with criteria decided in advance.
Allocate seats in file order within each group. Give each person just one
seat. Keep its three rows in period order. Each block uses all six orders of
the three goals. For example, call the shuffled goals A, B and C and use G
for guide and F for flat.

| Goal order | Odd blocks | Even blocks |
| --- | --- | --- |
| ABC, BCA, CAB | GGF | GFF |
| ACB, BAC, CBA | FFG | FGG |

Each goal appears under both conditions in each period. In periods two
and three combined, every goal follows each of GG, GF, FG and FF once,
where the first letter gives the previous condition. Two consecutive
blocks also balance those transitions within each period. Missing sessions
can disturb these balances.

Use `goal` and `arm` from `schedule.jsonl` to select the files. Show only
the indicated contents, one phase at a time. Withhold the schedule, other
sessions, full website guides, source files and outside tools.

1. Show `<goal>-question.json` alone for the fixed uncued period. Record
   the attempt before revealing any cards. Count uncued success only if
   both claims receive correct reasoning under the stated assumptions.
   Accept valid alternatives. Leave the mark unknown until checked.
2. Keep that question visible. Show `<goal>-<arm>.json` and start the
   search clock at zero. Both arms use the same claims, card text, identifiers
   and order. Only the guide adds relations. These suggest a sequence or
   joint inputs and still require mathematical justification.
3. Record the first declaration the reader connects correctly to a step
   and each incorrect turn, such as invoking a declaration without a needed
   hypothesis. Check cited declarations against the source locators in
   `plan.json`. Accept other valid derivations. End at submission, early
   withdrawal or the search cap. The operator enforces timing and access.

## Record observations

Append one JSON object per assignment to `journal.jsonl` using the exact
opaque `id` in the schedule. A synthetic example follows.

~~~json
{"id":"REPLACE_WITH_ASSIGNMENT_ID","status":"completed","uncued_success":false,"elapsed_ms":32000,"events":[{"kind":"wrong_turn","ms":3000},{"kind":"first_useful","ms":8400}]}
~~~

Use a boolean or null for the uncued mark. Times are integer milliseconds
from card reveal. List search events in time order within the recorded
duration. Use at most one `first_useful` and one `wrong_turn` per incorrect
turn. No names, answers, reviewer details or free text belong in the file.

| Status | Meaning |
| --- | --- |
| `completed` | Submitted by the search cap, regardless of correctness |
| `timeout` | Reached the cap without submitting |
| `stopped` | Search ended before the cap without submitting |
| `uncued_only` | Only the initial phase was observed |
| `missed` | Confirmed absence |
| `unlogged` | No record, also used for an omitted row |

The last three statuses require null elapsed time and an empty event list.
Missed and unlogged sessions require a null mark. Include only observed
searches with a complete event log in the first three statuses. A partial
log with unknown events should stay unlogged.

## Interpret the report

Each group and arm retains all assigned sessions. Inspect the nested
`first_period` subset for readers with no previous study session. This
subset is already included in the overall counts. Uncued passes use the
marked denominator. The wrong-turn total covers recorded searches, including
timeouts. The first-useful median covers only searches with the event.
Searches with no such observation remain in `none_observed`. Completion
time covers only submissions. Empty timing samples give null medians.

Compare timing alongside missingness and timeout counts. The same people
contribute repeated observations. Prior knowledge, learning across sessions
and the extra guide text can affect outcomes. Three exposed examples and
synthetic software tests establish no general effect on readers or models.
