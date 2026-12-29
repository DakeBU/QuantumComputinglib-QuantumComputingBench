# Public cross-batch comparison

This is the public part of [priority 5](../packages/3703ef46-1a1d-47ab-a991-dc9d94a0f386/BACKLOG.md).
The report is for maintainers. It identifies which step in a target could
be learned from a different prompt or worked solution. Keep the report,
comparisons and reviews out of respondent inputs and training exports.
It changes no split, admission, score, runtime or release.

## Review these four targets first

Seven comparisons join different assigned splits. All four destinations
are public-test proposals. Treat them as exposed to the indicated material
until the maintainer assesses the remaining reasoning. Preserve frozen
assignments and withhold overlapping proposals from pooled results.

| Target | Source and split | What to compare before using the target |
| --- | --- | --- |
| `164462f7/R2` | `bec907c3/W1`, `W2`, `W3` in train | The sign obstruction, mean matrix and polar fit reveal a route to the circular minimax problem. Check the operator objective and antipodal ties separately. |
| `bec907c3/M1` | `be-012` in train | Clean injection is shared. Check whether labeled completion counts and the involution obstruction justify separate credit. |
| `bec907c3/M2` | `be-010` and `graph/product2` in train | Both give the return path. Require the rank classification and sufficiency construction before treating the square as a separate assessment. The graph item remains a calibration. |
| `bec907c3/C3` | `sp-111` in dev | Even the prompt supplies a power-sum identity. Inspect the integer cost, prefix limit and empty child separately from the algebraic substitution. |

For unassigned items start with `99e830bd/C3`. Its prompt gives the
mixed tensor contraction needed in `d60af08d/T3`, with a separate sharp
perturbation argument still required. This C3 is unrelated to the cubic
slot above. Also check the retained-label sign witness in `99e830bd/B2`
against W1 before assigning B2. The direct comparisons do not infer a
transitive transfer through B2.

## Reproduce from the repository root

Use Python 3.11 and the [benchmark requirements](../../../requirements.txt).

```sh
A=benchmarks/quantumcomputingbench/tracks/non-lean/reconciliation
python -B "$A/cross_batch.py" --require-complete
python -B "$A/cross_batch.py" --focus 164462f7/R2
python -B "$A/cross_batch.py" --focus 5191d35a-e2f4-4610-9f65-35f2bf2028ea
python -B "$A/cross_batch.py" --json
python -B -m unittest discover -s "$A" -v
```

Use the eight-character package prefix and slot together, a full proposal
UUID, a graph handle such as `graph/product2`, a Lean handle such as
`lean/be-112` or a public core such as `sp-111`. The full report provides
the UUID and contract identities behind each handle. `--focus` returns
same-family items, earlier workbook groups and direct incoming and outgoing
comparisons. Use `related_handles` to resolve the short labels in each
original workbook record. The earlier [workbook audit](README.md) retains its original
scope, legacy split caveats and withdrawal findings.

The [intake](intake.json) binds public files at
`6381d39b250bf05cf07c5b28b096d69beb1b92b6` against the historical catalog
and graph. Its `graph_digest` covers the historical node mapping. The full
report labels it `graph_node_digest` and reports the entire frozen snapshot
under `graph_snapshot_digest` along with its source commit.
The tool checks every pinned row, inline payload and package
binding, reuses the workbook and graph validators and checks views against
their exact parents. Additional proposal filenames are reported separately.
Use `--require-complete` when the intake must cover every present file in
the three proposal directories. Extend review explicitly for a new intake.

| Inventory | Count | Treatment |
| --- | ---: | --- |
| Public cores | 198 | Current parent records in the historical projection |
| Non-Lean candidates | 48 | 25 proposed families, with 26 unassigned items, 3 train, 3 dev and 16 public test |
| Non-Lean expositions | 4 | Same contract as the parent, separate packet digest |
| Lean view proposals | 15 | Same item and contract as the parent, no new formal admission |
| Paired graph diagnostics | 10 | Five calibration pairs checked outside the two shared inboxes |
| Withheld contracts | 15 | Ten proposed local successors and five reserved for PR 114 |

The [61 directed comparisons](transfers.json) cover each candidate and
each diagnostic at least once. Nine concern source prompts and 52 concern
solutions. A source can supply a result or witness directly (`supplies`),
provide a calculation with an explicit reduction or adaptation
(`specializes`), or share only background (`context`). Each record also
states what remains to be proved. The tool flags 7 cross-split comparisons,
35 requiring review before assignment, 15 within a split and 4 context
comparisons. These are counts of directed comparisons. A shared technique
alone cannot establish an alias, and absence from this selected list does
not rule out other overlap.

[Independent AI reviews](reviews.json) bind each group and the intake by
canonical JSON digest. Reviewers received public prompts and answers.
Revisions included the small-error qualification for the population bound
and the two different zero-error conditions for repeated controls. The
digest checks detect drift. They confer no human approval, full-catalog
deduplication, proof replay or model evaluation.

## Successor ownership and release gate

The local draft and review must agree with each withdrawal's predecessor
hashes. For Plan 117–120 and 208 the report uses the recorded
[PR 114 evidence](../packages/3703ef46-1a1d-47ab-a991-dc9d94a0f386/evidence/pr114-comparison.json).
With commit `ff361a6ee91352f9692b3716c03b677ead9918be` already in local
Git, run `python -B "$A/cross_batch.py" --verify-reserved` to check all
five blob IDs and predecessor bindings. This optional check reads that
commit without fetching it or modifying the collaborator's branch. Check
the live PR again before integrating. All 15 contracts stay withheld.

Maintainers still need to compare owner-sealed material, adjudicate the
remaining obligations against rubrics, resolve family and split conflicts,
and review successors under the [shared contract](../../../shared/CONTRACT.md).
No owner-only data are consumed here.
