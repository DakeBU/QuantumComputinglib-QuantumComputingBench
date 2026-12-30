# Check the provenance of local review packets

[review_sources.py](review_sources.py) checks one or more whole groups. Run
it from a trusted checkout with the dependencies and local Git objects needed
by [review_units.py](review_units.py), including the reserved history, and
Node.js. No fetch is needed. Pass packet files directly as positional arguments.
Symbolic links are rejected. Keep separate review material outside the checkout and out of
shared logs. File arguments can be visible to other processes.

~~~sh
D=benchmarks/quantumcomputingbench/tracks/non-lean/reconciliation
python -B -m unittest discover -s "$D" -p test_review_sources.py
node "$D/test_review_coverage.cjs"
python -B "$D/review_sources.py" "$@"
~~~

The checker regenerates the full verified report in a local pipe and runs
[the structural checks](REVIEW_COVERAGE.md) on the same parsed packets.
It accepts the exact v1 packet and comparison fields used by the tracked
review. Duplicate JSON keys fail. Both commit fields must be full local Git
commit IDs. The recorded `main` must be an ancestor of `source_commit`, which
must be an ancestor of `HEAD`. This checks ancestry without authenticating
which branch pointed to either revision. The graph and historical projection
must match the source revision byte for byte.

Every endpoint must bind its split and contract. Proposal paths are derived
from the verified track and proposal ID. Both `proposal` and `proposal_blob`
must match. Workbook records also require `reference` and `reference_blob`
for the exact payload. The checker requires Git mode `100644` for evidence
files, compares each blob to the checkout bytes and checks the relevant content digests. A core uses
`core_id` and optionally `item_digest`. Its original digest and projected
content are checked against the authenticated historical catalog.

Fragment references belong to the **target** of each directed comparison,
including when the source material is a prompt.

| Target | Accepted fragment |
| --- | --- |
| Workbook or catalog core | Exact unique rubric ID |
| Inline proposal | `reference.steps[i]` |
| Graph diagnostic | `reference.rubric[i]` |

Indices are zero-based decimal integers without leading zeroes. A missing
or unsupported anchor fails the check. Success prints aggregate coverage
and an endpoint count summed over packets. Failure gives a generic error
and a nonzero status. Matching a reference establishes where it points.
Reviewers still have to assess its relevance and the mathematics. This
check grants no admission, allocation, pooling or scoring authority.
