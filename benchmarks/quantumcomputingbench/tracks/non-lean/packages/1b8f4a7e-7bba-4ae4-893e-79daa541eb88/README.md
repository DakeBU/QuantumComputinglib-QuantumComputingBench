# Unprepare accuracy and work records in two-sided LCU

The [fourth backlog item](../3703ef46-1a1d-47ab-a991-dc9d94a0f386/BACKLOG.md)
asks what can be certified when the left preparation's exact adjoint
is unavailable or its records occupy different wires. These three
public questions explore that boundary. All are unassigned candidates.
They contribute zero new canonical cores.

## Use the material

Run from the repository root with Python 3.11+, the
[benchmark dependencies](../../../../requirements.txt), full Git history
and a fresh output directory.

~~~sh
P=benchmarks/quantumcomputingbench/tracks/non-lean/packages/1b8f4a7e-7bba-4ae4-893e-79daa541eb88
python -B "$P/check_lcu.py" --export _out/lcu-questions
python -B -m unittest discover -s "$P" -v
~~~

For a question-only session provide just the resulting
`questions.jsonl`. It carries opaque identifiers, assumptions, conventions
and prompts. This repository exposes the solutions, so the session does
not establish that a respondent was previously unexposed.

| Proposal with answer | Task | Target nodes | Supporting nodes | Level |
|---|---|---|---|---|
| [L1](../../proposals/abfc1110-e585-4457-93bf-b2628b1ee618.json) | Obtain sharp clean-row bounds from a return test under two operator classes | 2 | 3 | D3 |
| [L2](../../proposals/995ee77c-1223-431c-8282-1f689fc30236.json) | Compute the physical record overlap and maximize the block error | 2 | 3 | D3 |
| [L3](../../proposals/5f67d6ff-99cd-48fb-b5bc-389a510cb924.json) | Match two sampler tables and implement the optimizing permutation | 2 | 5 | D3 |

Award one point per step, for two points per question. Accept equivalent
arguments satisfying the criteria. Difficulty is provisional. Citation
counts describe source coverage only. In L1 sharpness ranges over the
permitted dimensions. In L2 compare the entire set of allowed unitary
families with a single fixed family. L3 asks for a worst-family
guarantee and a reversible implementation, with no optimality requirement
on elementary gate count.

## Sources, checks and exposure

The [manifest](manifest.json) fixes the reviewed payloads, identities and
neighboring contracts. A separate AI solver received only the questions.
An independent AI reviewer compared both derivations, each criterion,
the cited source statements and nearby public problems. The reviewer
checked a clarified L1 difficulty note and explicit unit phase choices
in the L2 example. No prompts, criteria or reconstructions changed.
The [checker](../../reconciliation/packet_audit.py) validates the entire
proposal inbox, hashes and source spans. Tests also exercise the sharp
row witnesses, nontrivial wire ordering, conjugation and exhaustive
small matching examples.

The graph at `86b9e677566498da04faebcf4e5ed57f177c6bb1` supplies
11 declarations. The same spans occur at the authoring base
`d9b6b8a2779af5be917de76b6a4992c49b8f1639`. The projected-entry proof
is included through line 220 of ComplexLCUProjection.lean. Graph edges
bind declarations to modules. The source construction uses a common
preparation and controlled rotations and permutations. The approximate
block interface has an abstract bound field. Neither gives the new
return inequality, work-overlap optimization or table-matching theorem.

E2 assumes actual unpreparation by the adjoint. BE004/006/112 and
the LCU proof-path exercise cover stage order, conjugation and composite
unitarity. Plan206/207 share the projector and record issues. LA114
shares the extension of an injection. The other nearby public contracts
and proposals are listed in the manifest. Keep L1–L3 together for
exposure review across training, development and public test neighbors.
Maintainer review of semantic overlap and owner-sealed material remains
open. No training authorization, human approval, held-out qualification
or Lean proof is claimed.

The [circuit experiment](../../../../../../experiments/lcu-workspace/README.md)
compares literal samplers, including a misaligned inverse and a sign
fault, on a one-qubit system. The general statements in the exercises
are justified by their mathematical arguments beyond that finite example.
