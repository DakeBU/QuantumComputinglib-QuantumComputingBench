# Count local review coverage without printing review material

[review_coverage.cjs](review_coverage.cjs) checks the structure of
separately held review packets against a fresh full report from
[review_units.py](review_units.py). The optional counter needs Node.js
and uses only built-in modules. It leaves the Python review workflow,
the repository and all input files unchanged.

Run from the repository root with the same dependencies and full Git
history as the upstream review. Keep packets in a private directory
outside the checkout. Supply only packet JSON files as arguments.
The upstream JSON contains solution information. Pipe it directly,
with shell tracing disabled and without saving it to a shared log.

~~~sh
D=benchmarks/quantumcomputingbench/tracks/non-lean/reconciliation
node "$D/test_review_coverage.cjs"
python -B "$D/review_units.py" --verify-reserved --json |
    node "$D/review_coverage.cjs"
~~~

With no arguments the counter reports all groups as remaining. For a
partial or complete review, put the desired private packet paths in the
shell's positional arguments and run the same pipeline with those paths.

~~~sh
python -B "$D/review_units.py" --verify-reserved --json |
    node "$D/review_coverage.cjs" "$@"
~~~

The counter accepts a subset of whole groups. Each packet must be a
`qcb.public_residual_review.v1` object. It checks the parent digest,
snapshot, catalog, scope, group membership, flags, complete ownership
of directed comparisons and endpoint contract bindings. It requires
nonempty analysis fields and distinct fragment references within each
comparison. The current intake has 11 groups, 32 questions, 77 total
directions and 50 review directions. These totals guard against passing
a focused report. Revisit the guard and tests if the intake changes.

Success prints a single JSON object of counts. A missing group adds to
the remaining counts. A partial group, duplicate direction, changed
binding or malformed input gives a nonzero exit and a generic diagnostic
from the counter. The upstream Python process has its own diagnostics.
Run locally in a trusted environment. File arguments may be visible to
other processes on a shared host.

Regenerate the report locally for each check. A copied digest field
cannot authenticate a supplied report. Run the [source check](REVIEW_SOURCES.md)
to resolve Git blobs and fragment IDs. Reviewers still need to assess
the mathematical reasoning and relevance of those references. Zero
remaining counts indicate structural coverage only. They confer no
authority to assign, admit, pool, publish or score any item.
