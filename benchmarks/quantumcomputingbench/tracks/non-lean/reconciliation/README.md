# Workbook exposure and withdrawal audit

This is the first reconciliation step in [Goal A](../../../CONTRIBUTOR_GOALS.md).
It covers the November 4, 9 and 14 public intakes. It changes no question,
answer, split, reader policy, release or admission. The full JSON is for
maintainers and contains repair hints. Keep it out of respondent inputs.

## Run from the repository root

Use Python 3.11 and the [benchmark requirements](../../../requirements.txt).

```sh
A=benchmarks/quantumcomputingbench/tracks/non-lean/reconciliation
python "$A/reconcile.py"
python "$A/reconcile.py" --json
python -m unittest discover -s "$A" -v
```

The audited checkout was `287dfb7ad50da38142e210d125cadb88cbd2f65f`. The
checker uses the repository's [validated historical projection](../../../src/qcb_runtime_inputs.py)
of the unchanged catalog at `b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5`.
For an independent comparison, run `scripts/curriculum.py export --output PATH`
from the benchmark directory in a separate full checkout of that historical
commit, then pass `--catalog PATH` here. Catalog equality is required.
The old exporter rejects changed Lean inputs on the newer checkout. This
audit preserves that guard and confers no current runtime qualification.

The report binds the source catalog, frozen graph, item and contract hashes,
and the checked-out declaration inventory. All 89 distinct workbook
declaration IDs were still present at the audited checkout. Exact name
agreement says nothing about type equality or fresh compilation. Future
proposals outside the three intakes are listed separately for follow-up.

## How to use the result

[decisions.json](decisions.json) records four same-core expositions and
20 public study candidates in 16 proposed families. A1, A4 and B1 keep
their public-test splits. C1 keeps dev. All candidates stay unassigned.
The seven review groups keep repeated families and selected high-exposure
producer/consumer pairs together. They are recommendations for review only.
Cross-group links remain relevant, including B3's reuse of A4 and E1's
use of rotation error.

Thirteen candidates have selected neighbors across multiple active splits.
For example E2 touches train selector weights, dev completion arguments
and a public-test phase witness. Review the incremental two-sided error
argument separately before considering any split. Contacts flag shared
mechanisms. They do not establish full aliases or data leakage. Legacy
keys and withheld neighbors are reported separately from this count.
The selected comparisons are bounded by the public packets and intake
reviews, with no clearance to pool cohorts or infer independence.

[withheld.json](withheld.json) pairs each reserved public-test contract
with a proposed repair and a discriminating check. The script verifies
all 15 historical items and their cited review and finding digests.
Eight findings reject the old item and seven record uncertainty. Preserve
both categories until a maintainer reviews an explicit successor under
the [shared contract](../../../shared/CONTRACT.md), including the exact
assumptions, proof, rubric and scope. The proposals here are an AI-assisted
audit of public evidence, with no new expert approval or Lean execution.
