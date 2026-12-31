# Repeated runs of the paired graph pilot

This offline extension of the [paired study](../paired-review/README.md)
keeps its two exercises per family and its three conditions. It implements
the [repeated comparison protocol](../../../docs/graph-composition-study.md)
for the [public pilot](../PILOT.md). Each repeat adds 30 assignments and
zero new families. The tool makes no model calls. It does not alter the
existing pilot or qualify new tasks.

## Freeze the series

Use Python 3.11 or newer and the [benchmark dependencies](../../../requirements.txt).
Choose a new private directory outside the respondent workspace. Keep the
operator files, all journals and all review material private. Substitute
the model snapshot and decoding settings before collection. Use no secrets
in the configuration.

~~~json
{
  "model": "EXACT_MODEL",
  "decoding": "FULL_DECODING_SETTINGS",
  "max_output_tokens": 4096,
  "timeout_seconds": 120,
  "attempts": 1,
  "seeds": [73, 73, 73]
}
~~~

The seed list sets the order and number of repeats. Use at least two
entries, either all equal to preserve identical serialized prompts and
order, or all distinct to vary the presentation seed. A seed controls the
pilot presentation, including label and card order. Changing it can mix
presentation effects with response variation. It does not set a model RNG.

From the repository root, place the configuration in `_out/config.json`.

~~~sh
umask 077
G=benchmarks/quantumcomputingbench/tracks/structured-graph
S="$G/repeated-pairs/series.py"
D=_out/paired-series
python -B "$S" prepare "$D" --config _out/config.json
~~~

Record the printed `plan_sha256`, checkout and series directory before
collection. Use that saved value for `PIN` below. Preparation creates a
fresh series identity. The digest binds the ordered parent plans, their
request bytes and the analysis code. Each assignment also binds its repeat
number. A second preparation with identical settings gets different IDs.
This catches accidental replay across runs. An operator still has to
enforce the collection protocol and document who froze the plan and when.

Follow the [journal format](../paired-review/README.md#record-each-assignment-once)
in every numbered run directory, starting at `run-001`. Present only each
`prompt` in `requests.ndjson`, in order, using fresh independent sessions
without tools or history. Retain IDs outside the sessions. Update each
`journal.ndjson` with at most one attempt per ID. Include failures and
unknown measurements. Keep an empty or unlogged journal for a missed run.
Missing lines become unlogged. A missing run directory or journal fails
validation. Record the end-to-end duration separately since request times
may overlap.

## Score and review

~~~sh
PIN=REPLACE_WITH_SAVED_DIGEST
python -B "$S" report "$D" --plan "$PIN"
R=_out/paired-review
python -B "$S" review-pack "$D" "$R" --plan "$PIN"
# After the independent reviewer returns the completed forms
python -B "$S" report "$D" --plan "$PIN" --reviews "$R"
~~~

Each command after preparation checks the expected digest and regenerates
the assignment files for comparison. Use a fresh review directory after
journal changes. Give the reviewer only the review directory. Follow the
[review instructions](../paired-review/README.md#review-the-arguments) in
each corresponding run directory. Return the forms in place and omit
unfinished rows. Preserve an empty form file for an unreviewed run.
Review marks bind the actual answer to its assignment. Validation cannot
establish reviewer independence or mathematical accuracy.

## Interpret the contrasts

A condition passes a family in a repeat when both exercises pass.
Compute this separately for structural choice, each reviewed criterion and
their conjunction. Correct choices supply no automatic mathematical marks.
The report gives aggregate counts for each condition and compares flat
against question, then structured against flat. The two contrasts share
the flat arm. Neither controls for the extra context length.

* Each contrast counts wins, losses, ties and incomplete comparisons among
  five families times the planned repeats. A win is a change from failure
  to success in the later condition. A comparison needs all four marks.
  The reversal count tracks families with both an observed win and a loss.
* `net_bounds` gives the minimum and maximum net wins in counts, allowing
  every completion of missing binary marks. A known failure prevents a
  family pass even if its other mark is absent. For example, an observed
  failure in both arms forces a zero difference even with missing marks.
  That comparison remains incomplete. `without_shared` repeats the bounds
  with both overlapping postselection families removed.
* A complete contrast reports net wins divided by assigned family repeats.
  Its leave-one-family-out range deletes one family with all its repeats.
  With one consistent gain and four ties, the mean is 0.2 and that range
  is 0 to 0.25, however often the same pattern repeats.
* For the family bootstrap, enumerate all 3,125 ordered samples of five
  families with replacement. Each selected family carries both arms and
  all repeats. A second calculation groups the two postselection families
  together and enumerates all 256 ordered samples of four clusters. Every
  draw divides by its actual number of sampled family repeats, counting
  multiplicities. Each interval uses the empirical inverse CDF at 2.5%
  and 97.5%. The enumeration uses exact fractions before displaying decimals.
* Any incomplete comparison leaves the mean and resampling summaries null
  for that metric and contrast. Telemetry includes known costs of failures
  and reports unknown counts separately. Empty journals measure nothing.

These small, overlapping public families support descriptive sensitivity
checks only. The percentile ranges do not establish population coverage,
unseen-family transfer or a causal graph effect.

Run the controls without credentials or an endpoint.

~~~sh
python -B -m unittest discover -s "$G/repeated-pairs" -v
~~~
