# Three finite-gate synthesis questions

These public proposals address the third entry in the
[phase supplier backlog](../3703ef46-1a1d-47ab-a991-dc9d94a0f386/BACKLOG.md).
Together they explain the preparation stage of the
[phase-gradient experiment](../../../../../../experiments/phase-gradient/README.md).
F2 constructs a normalized target, F1 reduces its denominator and F3
implements the selective pair gate assumed in F1. Treat their shared
intermediate results as one family during reconciliation.

## Run the checks and export questions

From the repository root use Python 3.11+ with the
[benchmark dependencies](../../../../requirements.txt), full source history
and a new destination directory.

~~~sh
P=benchmarks/quantumcomputingbench/tracks/non-lean/packages/9e7be1b2-42d3-44f4-92fc-e6575d471e90
python -B "$P/check_gradient.py" --export _out/gradient-questions
python -B -m unittest discover -s "$P" -v
~~~

Give respondents only the exported `questions.jsonl`. It includes opaque
identifiers, assumptions, conventions and questions. The public repository
contains solutions, so withholding the keys from one session alone cannot
establish novelty to a respondent.

| Proposal with solutions | Mathematical task | Provisional difficulty |
|---|---|---|
| [F1](../../proposals/e345d5f6-905b-4d5f-bdf8-7174acc41a68.json) | Reduce a Gaussian denominator and refute the bare-H variant | D3 |
| [F2](../../proposals/50191c77-addf-4d3b-923e-90c8f3b2bb41.json) | Enclose a Fourier factor and minimize the number of restricted padding labels | D3 |
| [F3](../../proposals/e3eb6d44-5ea5-4fb9-8162-3c06c919be48.json) | Implement an ordered pair with spectator phases and count line operations | D3 |

Each problem has two target declarations and two scored steps. F1, F2 and
F3 use three, one and nine additional supporting declarations respectively.
Those counts measure cited material. They do not determine reasoning depth.
Award one point per criterion, accepting equivalent demonstrations.
In F1 the preparation must reverse the reduction with adjoints. Pairing
some even-norm entries can also work. For example, two entries both
equal to 1+i give new numerators 1−i and 0. F2 minimizes occupancy
conditional on the chosen rounded entries and permitted padding alphabet.
It makes no claim about arbitrary normalized completions.

## Evidence and remaining decisions

The [manifest](manifest.json) binds the prompts, keys, independent
question-first AI solutions and a separate AI comparison. The reviewer
identified the valid extra pair above. The author revised the F1 and F2
criteria to allow valid alternative arguments and the reviewer checked
those revisions. Neither the questions nor the solver responses changed.

The [shared checker](../../reconciliation/packet_audit.py) compares 11
declaration spans at graph source `86b9e677566498da04faebcf4e5ed57f177c6bb1`
with authoring base `e56b9b9c1cacb3c7c8012be81a45ac341f5e08e7`. The graph
edges verify module ownership. Gate semantics and a literal CCX sequence
come from those sources. The general synthesis, padding and routing
arguments are new derivations here, without Lean replay.

P1 already covers the carry ladder and stability under exact reuse.
B2, B3, P2 and G2s share phase, precision, error or two-level arguments.
The manifest also records 16 canonical neighbors across training and
public test splits. Retain those shared steps in the overlap review.
All three UUIDs stay unassigned and uncounted pending maintainer
comparison with other proposals and sealed material. No human approval,
training clearance, held-out status or release admission is asserted.
