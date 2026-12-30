# Can the session afford a final replay?

An accepted root still needs a separate `finish` action. For example, four
successful submissions can use all four provider calls before replay starts.
This offline check counts the turns needed to finish a fresh formal session.

## Run the tests

From the QuantumComputingBench directory, run

```sh
PYTHONPATH=src python3 -B -m unittest discover -s tracks/lean/completion-budget -v
```

The tests use fictional graphs and simulated verifier replies. The scripted
provider writes fixture episodes in a temporary directory that is removed
after the test. No model, network connection or Lean process is needed.

## Compare the two submission modes

Recompute the course topology and compare the numeric limits from the
blank operator template. This example changes only the in-memory mode.

```sh
PYTHONPATH=src:tracks/lean/completion-budget python3 -B - <<'PY'
from completion_budget import validated_budget
from qcb_current_admission import load_current_admission
from qcb_core import read_json

provider = load_current_admission("qcb-current-lean433-v1")
profile = read_json("configs/agentic-operator.template.json")
for mode in ("proof_dag", "root_only"):
    profile["condition"]["mode"] = mode
    summary = validated_budget(provider, profile)
    print(mode, summary["entries"], summary["scenarios"], summary["peak_required"])
PY
```

The v7 reader provides a course for planning. It does not supply the
execution registry's mode and exposure permissions. `validated_budget`
checks any such restrictions present in the plan or on the views. A true
`topology_rechecked` means the course validator has reconciled the
graphs and their task bindings. It grants no execution permission.

With this 29-entry course and the template's approved interface, the
per-session ceilings are 8 provider calls, 32 actions, 12 verifier calls
and 8 searches. Only provider calls bind in these scenarios. Peak calls
are the largest requirement for any **one** entry, not a course total.

| Extra steps | DAG entries within limits | Peak DAG calls | Peak root-only calls |
| --- | ---: | ---: | ---: |
| None | 27 of 29 | 10 | 2 |
| One search, explanation or failed check | 26 of 29 | 11 | 3 |
| One explanation and one failed check | 21 of 29 | 12 | 4 |
| All three | 16 of 29 | 13 | 5 |

All 29 entries fit the root-only count ceilings in every row. This mode
checks a different submission contract. The last DAG row needs at most
11 verifier calls because the search and explanation skip verification.
These counts are planning bounds. No budget is changed.

`course_budget` expects a trusted, previously validated plan. It checks
unique core and view keys and the recorded obligation counts. It does
not reload tasks or establish that the recorded counts remain current.
Each entry starts with the same ceilings. Each scenario counts a short
entry once, even when several ceilings bind. The separate `exceeds`
counts can overlap. Keep small cohort results local.

For one trusted evaluator task, call `completion_budget(task, profile)`
in memory. It uses `qcb_proof_session.validate_task`, which checks every
node is reachable from the root through an acyclic set of prerequisites.
Use the original evaluator task, before projection into student input.
The result gives required counts and exceeded ceilings without task text
or identifiers.

## Count rules

`qcb_model_loop.run_episode` dispatches one action per provider turn.
In `proof_dag`, `ProofSession` requires every predecessor before a
submission can pass. A topological order visits each distinct node once,
including shared prerequisites. In `root_only`, only the root is submitted.
Both modes show the supplied graph.

| Step | Provider calls | Actions | Verifier calls | Searches |
| --- | ---: | ---: | ---: | ---: |
| Each successful submission | 1 | 1 | 1 | 0 |
| Final replay via `finish` | 1 | 1 | 1 | 0 |
| One permitted search, even with no results | 1 | 1 | 0 | 1 |
| One recorded explanation | 1 | 1 | 0 | 0 |
| One extra failed submission that reached the verifier | 1 | 1 | 1 | 0 |

`minimum` assumes every required check succeeds on the first attempt.
The other scenarios add the indicated steps before completion.
`all_three` adds one search, one explanation and one failed check.
The retry succeeds as part of the original submission count.
Search scenarios return null under `closed_book`. A blocked search
cannot satisfy a requirement to perform a permitted search.

`fits_counts` concerns only these four ceilings. The helper ignores profile
identities and does not validate an executable profile. It cannot predict
proof validity, elapsed time, bytes, tokens, spend or model performance.
Real candidate execution still requires an accepted isolated verifier.
