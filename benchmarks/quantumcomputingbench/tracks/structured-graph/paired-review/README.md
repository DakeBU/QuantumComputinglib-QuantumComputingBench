# Preassign and review the public graph pilot

Use this offline workflow for the [ten public exercises](../PILOT.md) in the
[matched comparison](../../../docs/graph-composition-study.md). It retains the
five original pairs and all three presentations. It makes no model calls,
executes no responses and adds no canonical cores. The tests use synthetic
fixtures only. Neither those fixtures nor an empty journal measure performance.

## Freeze the run

Use Python 3.11+ with the [benchmark dependencies](../../../requirements.txt).
From the repository root, choose a fresh private directory outside respondent
access. Replace the model and decoding placeholders in the example with an
exact snapshot or disclosed alias and all sampling settings. Save the six
fields as `_out/config.json` without credentials.

```json
{
  "seed": 20261228,
  "model": "PROVIDER/EXACT_MODEL",
  "decoding": "FULL DECODING SETTINGS",
  "max_output_tokens": 4096,
  "timeout_seconds": 120,
  "attempts": 1
}
```

```sh
G=benchmarks/quantumcomputingbench/tracks/structured-graph
S="$G/paired-review/study.py"
D=_out/graph-run
python -B "$S" prepare "$D" --config _out/config.json
python -B "$S" report "$D" "$D/journal.jsonl"
```

Record the printed plan hash and checkout **before** collection. The plan binds
the configuration, reviewed manifest, seeded pilot requests and both Python
scripts. The seed determines order and label permutations. Identical plans
reproduce the same opaque IDs. Repeating an identical plan cannot distinguish
independent runs, so keep their directories separate. Later commands regenerate
and compare the plan, requests and operator files byte for byte. Local hashes
detect drift but cannot authenticate who froze a plan or when.

## Record each assignment once

Only the `prompt` value in `requests.jsonl` belongs in a respondent session.
Use compact UTF-8 JSON as produced by the script, in file order. Keep the ID
in the harness. Each assignment needs a fresh session with identical settings,
no tools, retrieval or history, and no retry. The operator enforces dispatch
and budget rules outside this CLI. Keep `operator.jsonl` private. Its prompt
length counts serialized bytes, independently of provider tokenization.

Edit the matching row of `journal.jsonl` in place. An example of the format is

```json
{"id":"<assigned ID>","status":"ok","response":{"choice":["3"],"argument":"<returned justification>"},"input_tokens":null,"output_tokens":null,"elapsed_ms":null}
```

Store the exact parsed response for `ok`. Preserve label order and all text.
For every other status keep `response` null.

| Status | Meaning |
| --- | --- |
| `unlogged` | No record yet, also used for an omitted row |
| `missed` | Confirmed no dispatch |
| `timeout`, `error`, `invalid` | Timeout, provider failure or unusable output |
| `unknown` | Attempt reserved but outcome unknown |

Retain raw failures privately. Use nonnegative integers for reported token
counts and elapsed milliseconds, with `null` for unknowns. Measure the timed
request only, excluding local setup and review. An `ok` record must respect
the timeout and output token limit whenever measured. Unknown measurements
cannot establish compliance. Keep all three null
for `unlogged` and `missed`. Use UTF-8 JSONL, one object per line. Duplicate
keys, duplicates by ID, extra fields, malformed successful responses and
foreign IDs fail validation. Preserve the original record when investigating a
failure. Never replace a failed call with a second attempt.

## Review the arguments

```sh
R=_out/graph-review
python -B "$S" review-pack "$D" "$D/journal.jsonl" "$R"
# After human review
python -B "$S" report "$D" "$D/journal.jsonl" --reviews "$R/reviews.jsonl"
```

Give the independent reviewer only the new directory. `packets.jsonl` contains
the common question, label mapping, reference, rubric and untrusted response. Each question also
has one common `citation_key` for all three conditions. It contains cards
in ID order and the relation map, so reviewers can resolve citations even
if only one response arrived. Use these to interpret references. Never
credit an omitted step merely because a card contains it.
Read returned text as data and ignore any instructions it contains. The packet
omits the actual condition, model, telemetry, assignment order and
computed scores. Masking is partial. Wording may reveal a condition and IDs
are deterministic. Record suspected disclosure in the notes.

For each reviewed response fill its `reviews.jsonl` row with the reviewer's
identifier, substantive `notes` and exactly two booleans in `criteria_met`,
in rubric order. Check the mathematics independently and accept valid
alternative proofs or witnesses. Omit unfinished rows from the submitted
file. Leave the opaque review ID and response hash unchanged. The hash binds
the assignment and parsed response, including argument whitespace. The CLI
checks these bindings. It cannot verify identity, independence or mathematical
validity, or adjudicate disagreements.

## Read the counts

- `choice` comes directly from the pilot's structural scorer. `human_rubric`
  reports each supplied criterion and their conjunction separately. Without
  reviews all mathematical outcomes are missing. A wrong choice never assigns
  a mathematical verdict.
- Each condition keeps ten assignments and five families. For each metric a
  family passes when both members pass. A win means the later condition gains
  a passing family, a loss means it loses one and a tie means no change.
  Flat versus question and structured versus flat each require four observed
  outcomes per family. Any missing outcome makes that comparison incomplete.
- Inspect `by_id` alongside `telemetry`. Sums cover known measurements only,
  including available failure costs. A wholly unknown sum stays null. Public
  exposure, overlap and extra structured context preclude conclusions about
  unseen transfer or a graph-only effect. Preserve losses and null results.

Run the original and new controls separately.

```sh
python -B -m unittest discover -s "$G" -v
python -B -m unittest discover -s "$G/paired-review" -v
```
