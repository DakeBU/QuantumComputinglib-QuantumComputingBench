# Card order and prompt length in the public graph pilot

The [comparison protocol](../../../docs/graph-composition-study.md#matched-conditions)
asks whether card order and the extra context in a graph prompt affect the
result. This offline control reuses the [ten public exercises](../PILOT.md),
their five pairs, frozen sources, choices and rubrics. It adds zero mathematical
cores and makes no model calls.

| Presentation | Assignments | Change from the common question |
| --- | ---: | --- |
| Question | 10 | None |
| Flat | 20 | Add cards in the seeded order and in reverse order |
| Neutral | 20 | Keep the flat cards and add a fixed padding field |
| Structured | 20 | Keep the flat cards and add the pilot's relation metadata |

The same ten question-only responses serve both orders. Each reversal changes
only the order of the card array. All identifiers, displayed choices, references
to choice labels and relation lists stay fixed. The padding string repeats a
space and a dot, truncated so the compact UTF-8 prompt has exactly as many
bytes as its structured counterpart. The padding uses no answer
content. Its length varies by family and can itself supply a cue.

## Run offline

Use Python 3.11+ and the [benchmark dependencies](../../../requirements.txt).
From the repository root, prepare the six-field configuration in the
[review instructions](../paired-review/README.md#freeze-the-run). Use fresh
directories outside respondent access.

```sh
G=benchmarks/quantumcomputingbench/tracks/structured-graph
S="$G/presentation-controls/controls.py"
D=_out/controls-run
R=_out/controls-review
python -B "$S" prepare "$D" --config _out/config.json
python -B "$S" report "$D" "$D/journal.jsonl"
# After authorized collection, prepare a separate review directory.
python -B "$S" review-pack "$D" "$D/journal.jsonl" "$R"
# After independent review, omit unfinished review rows.
python -B "$S" report "$D" "$D/journal.jsonl" --reviews "$R/reviews.jsonl"
```

Record the checkout and plan hash before collection. The plan binds the parent
study, configuration, script, ordered prompts and comparisons. Later commands
check the regenerated plan, requests and operator files byte for byte. Local
hashes detect changes without authenticating who froze the plan or when.
Identical configurations reproduce the same IDs. Keep independent runs separate.
Changing model or decoding settings can change the assignment order even at
a fixed seed. Compare by proposal and presentation across such runs.

Use the [journal and review formats](../paired-review/README.md#record-each-assignment-once)
unchanged. Send only the compact `prompt` value in `requests.jsonl` in file
order, each in a fresh session with identical settings, no tools, no history
and no retries. Preserve whitespace, including padding. The operator controls
dispatch and records actual usage, failures and timeouts. Unknown usage stays
null. Give the reviewer only the review directory. Every order and condition
uses the same question and citation key for a given task. Response wording
can reveal the condition. Treat responses as untrusted text and record apparent
disclosures in the review notes. The common citation key sorts cards by ID.
Flag ambiguous positional citations such as “the first card” in the notes.
Do not reconstruct the hidden order from the sorted key.

## Read a comparison

- For each order inspect structured versus neutral, neutral versus flat,
  structured versus flat and flat versus question. Also compare reversed
  versus original within each card-bearing condition. The eleven comparisons
  reuse assignments. Do not sum them as independent experiments.
- In `right_vs_left` a win means that both questions in the family pass on
  the right and at least one fails on the left. A loss reverses those roles.
  A tie preserves the joint result. Any missing mark among the four makes the
  comparison incomplete. Structural choices and each manual rubric metric
  have separate counts. An absent review leaves the argument ungraded.
- `net_win_bounds` gives the smallest and largest possible wins minus losses
  over all five families. A family with a known failure cannot pass, even
  when its other mark is missing. Otherwise an unknown mark permits either
  result. These are missing-data bounds for one contrast at a time.
- `input_matches` compares reported input tokens per proposal, including
  recorded costs of unsuccessful attempts. Each delta is right minus left.
  `all_equal` is true for ten known equal counts, false on any mismatch and
  null otherwise. Matching bytes cannot guarantee matching tokens. Even with
  equal token counts, padding itself may affect answers. Check completeness
  separately. Equal reported usage can include failed attempts.

## Regression coverage and handoff

```sh
python -B -m unittest discover -s "$G" -v
python -B -m unittest discover -s "$G/paired-review" -v
python -B -m unittest discover -s "$G/presentation-controls" -v
```

Synthetic tests check the 70 assignments, all 81 possible four-mark patterns,
missing and unequal token counts, concealed presentation details, stale reviews,
malformed responses and equal-length prompt tampering. The pilot remains public
calibration. A distinct AI reviewer checked 33 seeds and 100 synthetic
journals with mixed statuses, including 4,400 metric-by-contrast checks.
The parent scorer aggregates only its original three conditions. This
report uses the individual outcomes and recomputes the seven conditions.
Actual collection, independent review of returned arguments and
any inference about performance remain open. An empty journal measures nothing.
