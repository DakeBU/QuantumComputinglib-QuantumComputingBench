# Can a listed interface solve the entire task?

The [planning comparison](../planning-visibility/README.md) flags literal
matches between an interface type and a task root. This check asks a
different question. With just the declared imports and universes, can Lean
close the unchanged target by naming one listed declaration?

## Reproduce the check

Use a trusted LF checkout of this branch, Python 3.11 or later and the
[benchmark dependencies](../../../requirements.txt). From the repository
root, build the imports locally with the pinned Lean 4.33.0 toolchain.
Use a clean environment without extra library search paths.

~~~sh
D=benchmarks/quantumcomputingbench/tracks/lean/interface-exposure
lake build && lake build Tests
python3 -B -m unittest discover -s "$D" -v
lake env python3 -B "$D/exposure.py"
~~~

The [audit](exposure.py) takes no arguments. It binds the admitted public
v7 course, validates every task and groups tasks by their exact import
lists. It checks each root as a proposition and resolves every listed
declaration. A fresh Lean process tests each group. For a qualified name
`n` it tries both `by exact n` and `by exact @n` with 400,000 heartbeats
per command. The second spelling makes implicit arguments explicit. It
is a diagnostic outside the [restricted proof grammar](../../../src/qcb_lean.py).

Only a type mismatch or stuck instance inference on the proof line counts
as a miss. A broken import, unexpected diagnostic, timeout or ambiguous
result aborts the run. Every hit must succeed again in a clean process
without the failed attempts. The replay checks the transitive axiom
report for that exact theorem against the course allowlist. The command
prints aggregates and an evidence digest. Keep this information outside
planner prompts.

## Observed exposure

| Population | Tasks | No listed interface | Task–interface pairs | Literal match | Direct hit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Matched train | 17 | 3 | 50 | 2 | 2 |
| Matched dev | 5 | 1 | 17 | 1 | 1 |
| Matched public test | 6 | 0 | 39 | 0 | 1 |
| All matched | 28 | 4 | 106 | 3 | 4 |
| Full course | 29 | 4 | 107 | 4 | 5 |

The last two columns count tasks once. Both spellings succeeded on the
same five pairs across 214 attempts in 16 import contexts. Four of these
five tasks enter the comparison. The other has a single root and no
intermediate cards. One public-test task would be missed by literal text
comparison. Check sensitivity to these directly solvable tasks when
interpreting the effect of providing intermediate statements.

A miss leaves open proofs using arguments, rewriting, alternative
declarations or a different elaboration strategy. Four tasks supplied
no candidates. The planning prompts withhold the interface list.
Availability in Lean does not establish that a learner saw a declaration
or could retrieve it within budget. The audit has no learner responses,
model scores, new cores or changes to course admission.

## Reproduction boundary

The public tasks come from `qcb-current-lean433-v1`, runtime revision
`32a5cc29db08839cd2429e0d60ad3a386c4223d7`. This run used the local build
at `9ec8707e74fb12e9622a314c7fb95a9f30480670`. The aggregate proof inputs
differ because of two additional lattice modules, their tests and the
umbrella imports. None of the 16 import lists requests those additions.
The source checks cannot authenticate prebuilt object files.

| Binding | SHA-256 |
| --- | --- |
| Runtime proof inputs | `88a2b07ab6ca13e7c19c4e84ef80660f724d20d438ca7b27770298c5c5cf305e` |
| Local proof inputs | `992681930b83fb8720373887b0a24f520b3c1ce73d192bd6a03a8cd1dbd89b89` |
| Ordered successful attempts and axiom lists | `c9496d9de9c36ceea30030c10f70d7bf6f6f06f5c6844c420e4442984bae7959` |

The digest binds indexed successes to this course order. Recheck the
source and course identities together before comparing another release.
