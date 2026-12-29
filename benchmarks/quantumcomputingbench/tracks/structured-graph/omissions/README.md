# Does a judgment survive removal of another option?

In the [public graph pilot](../PILOT.md), each ordinary set question has
two correct options out of four. A respondent who always selects two
can exploit that regularity. This offline control retains each question
and also omits each option in turn. In every reduced question at least
one option is valid and at least one is invalid. Across the reductions
the correct set has size one and two equally often.

The study reuses seven public prompts, their source slices and their
proposed splits. It changes no question in the pilot and adds no
canonical cores. Branch1 and lift1 require complete orders. Envelope1
asks for a minimal sufficient set. Their alternatives have different
semantics, so this diagnostic excludes all three. The seven retained
questions are still related through their original five pairs.

## Use the offline harness

Use Python 3.11+ with the benchmark dependencies. From the repository
root, prepare a six-field [study configuration](../paired-review/README.md#freeze-the-run)
and choose fresh directories outside respondent access.

~~~sh
D=benchmarks/quantumcomputingbench/tracks/structured-graph/omissions
S="$D/omissions.py"
P=_out/omission-study
R=_out/omission-review
python -B "$S" prepare "$P" --config _out/config.json
python -B "$S" report "$P" "$P/journal.jsonl"
# After authorized collection and before independent review
python -B "$S" review-pack "$P" "$P/journal.jsonl" "$R"
# Omit unfinished reviews from the supplied JSONL file
python -B "$S" report "$P" "$P/journal.jsonl" --reviews "$R/reviews.jsonl"
python -B -m unittest discover -s "$D" -v
~~~

The first report should show 105 unlogged assignments. It provides no
accuracy measurement. The commands never dispatch calls. The plan binds the parent
configuration and script digests, this program, the reviewed evidence,
order, label maps and exact prompts. Changes to the generated plan,
requests or operator file fail replay. Record the commit and plan digest
before collecting anything. Local digests cannot authenticate who froze
a plan. Identical configurations reproduce IDs, so isolate separate runs.

Use the [journal and manual review formats](../paired-review/README.md#record-each-assignment-once).
Send only the compact JSON `prompt` in file order, one fresh session per
assignment. Keep the output directories, this guide, the answer pattern,
the source letters, the reference solutions and all other sessions out
of respondent access. Keep the model, decoding and budgets fixed and
log failures without retries. Preserve the exact parsed response, usage
and elapsed time. An omitted row stays unlogged. Reviewers see the question,
a common citation key, the submitted answer, the source label map and
the review reference. Give them only their review directory. The number
of visible options reveals whether a view is reduced, and respondents
can disclose which material was shown.

## Read the results

Each condition (question, flat cards, structured cards) has 35 requests.
The full prompt equals its original pilot prompt. A reduction keeps the
relative order of the surviving options and numbers them consecutively
from one. Nothing else in the student prompt changes. For example,
if an option moves from label 3 to label 2, compare the judgments on
its source letter before deciding whether a response changed.

- `choice.by_form` separates seven full views, 14 reduced views with one
  correct answer, and 14 with two. Guessing uniformly among all size-two
  sets has full-view accuracy $1/6$ in expectation. On the reduced views
  this rule has expectation zero for one-answer views and $1/3$ for the
  others, also averaging to $1/6$. Pooled accuracy can conceal the shortcut.
- `all_five` requires a correct full answer and all four reduced answers
  for one question. Always choosing two cannot pass even one complete
  panel. `paired_stems` compares that joint outcome for each question
  in successive conditions. A win means it passed only on the right,
  for instance flat in `flat_vs_question`. One missing mark makes that
  comparison incomplete. The all-five result also stays missing when
  one mark is missing, even if another mark is a failure. Do not treat
  the five forms as independent.
- `retained` compares the three surviving statements with the corresponding
  decisions in the full answer. Each changed judgment repairs an error
  or introduces one. The omitted option never counts. An unchanged answer
  can be wrong. Missing either response leaves that comparison incomplete.
  Full answers enter four comparisons and their retained decisions repeat.
  `records` carries the exact source letters that changed, the per-view
  correctness, review flags and response bindings.
- `both_rubric_criteria` and `paired_stems_manual` require independent
  review of the arguments. An unreviewed explanation stays ungraded.
  Automatic choice checks cannot substitute for this assessment.

Removing an option also changes the available clues, context length,
label positions and sometimes the requested justification. This is a
sensitivity check. It cannot isolate the causal effect of answer length
or establish reasoning skill on unseen questions.

## Review basis

An independent AI solver reconstructed the seven full keys and identified
which requests remain mandatory after each omission. A second AI reviewer
compared the arguments with the actual keys, assumptions and frozen source
slices. [review.json](review.json) preserves the first reconstruction,
the common choice criterion and the reviewed per-question obligations.
The parent pilot binds the underlying sources. In each of these ordinary
set questions no choice supplies a premise needed to judge another.
Therefore the new valid set is exactly the old valid set intersected with
the displayed options. Full reasoning is available for context. Grade the
claims actually shown and the explicit question demands. For example the
merge1 reindexing proof is always required, but the request for a linearity
counterexample becomes vacuous if the proposed linearity claim disappears.

Five original negative controls become correct if a particular distractor
is omitted. For each view the operator instead toggles one visible source
letter in the correct set. Tests enumerate every subset and check that
the replacement is wrong. These checks use synthetic responses. No human
approval, model result, held-out comparison or Lean qualification follows.
