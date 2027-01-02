# How much of the planning comparison survives a direct interface check?

The [interface audit](../interface-exposure/README.md) found four matched
cores whose targets Lean could prove directly from a listed declaration.
One would escape a text comparison. Removing the four changes the mix
of tasks, in particular the number with only one card.

| Population | Train | Dev | Public test | Cores | Reversible | Presentations per schedule |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched | 17 | 5 | 6 | 28 | 25 | 187 |
| Exclude direct hits | 15 | 4 | 5 | 24 | 22 | 162 |
| Also exclude empty interface lists | 12 | 3 | 5 | 20 | 18 | 134 |

The last population has a listed candidate and no success with either
tested spelling. These are nested descriptions of the same experiment.
A miss leaves open other proofs, and availability in Lean says nothing
about a learner finding the declaration. The one root-only task stays
out of all three groups. There are no measured responses here.

## Check the denominators

Use a trusted LF checkout, the pinned toolchain and the
[Bench dependencies](../../../requirements.txt). From the repository root run

~~~sh
D=benchmarks/quantumcomputingbench/tracks/lean/planning-sensitivity
python3 -B -m unittest discover -s "$D" -v
lake build && lake build Tests
lake env python3 -B "$D/sensitivity.py"
~~~

The [audit](sensitivity.py) accepts no inputs. It reloads the qualified
course, checks every projected task in order, and replays the original
Lean probes and axiom checks. It verifies the production source digest
before and after probing and compares the ordered evidence digest with
the [recorded one](../interface-exposure/README.md). This requires trusted
compiled imports. Its output contains only aggregate opportunities and
bindings. The [tests](test_sensitivity.py) use synthetic judgments.

## Compare reviewed plans

Keep this analysis with the operator. Use one unchanged complete
[original](../planning-controls/README.md) or [revised](../planning-length/README.md)
schedule at seed zero, following its dispatch rules and rubric. Decide
the populations and failure policy before collecting responses. For each
schedule keep a separate ledger. From this directory under the same Lake
environment, pass the reviewed rows to the Python API.

~~~python
import sensitivity

report = sensitivity.analyze(rows, schedule="revised")  # or "original"
~~~

The entry point repeats the Lean checks. It validates every ID and all
three Boolean judgments against the full schedule before excluding any
core. The internal subset tally preserves the exact original prompts and
matches by core and arm. Never send those internal subset IDs to reviewers
or use the subset order for dispatch.

* `populations` gives the parent tally by split for `matched`, `no_direct`
  and `listed_miss`. Inspect families, missing reviews, unavailable
  contrasts, and structured vs neutral wins and losses in each population.
* `paired` limits the order comparison to reversible cores with all four
  structured and neutral judgments. Both orders therefore use the same
  cores even when different reviews are missing. `joint` records eligible,
  complete and missing counts. A win means only structured passed all
  criteria. A tie includes both passing and both failing.

For example, a core reviewed in the forward pair alone still contributes
to the ordinary forward comparison. It cannot contribute to either side
of the paired order comparison. Complete cases can themselves be selective.
Keep the denominators visible and avoid pooling populations or interpreting
exclusions as causal effects.
