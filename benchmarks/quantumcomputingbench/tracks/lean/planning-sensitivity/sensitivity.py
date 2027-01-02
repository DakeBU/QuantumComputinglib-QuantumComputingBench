"""Paired planning comparisons stratified by compiled direct interface exposure."""
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import sys

TRACK = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(TRACK / d) for d in ("interface-exposure", "planning-length")]
import exposure
import lengths
import controls

EVIDENCE = "c9496d9de9c36ceea30030c10f70d7bf6f6f06f5c6844c420e4442984bae7959"
LABELS = {"direct", "unlisted", "listed_miss"}
POPULATIONS = {"matched": LABELS, "no_direct": LABELS - {"direct"},
               "listed_miss": {"listed_miss"}}


def _measure(packet):
    """Recheck the source, course ordering and both spellings in the original audit."""
    if (controls.digest(packet) != controls.PROJECTION or
            exposure.proof_input_digest(exposure.ROOT) != exposure.SOURCE):
        raise ValueError("recheck the projection and Lean sources")
    version = subprocess.check_output(["lean", "--version"], text=True, encoding="utf-8")
    if not version.startswith("Lean (version 4.33.0,"):
        raise ValueError("use the pinned toolchain")
    tasks = exposure._course()
    groups = defaultdict(list)
    for i, (task, row) in enumerate(zip(tasks, packet["rows"], strict=True)):
        op = row["operator"]
        if op["task_hash"] != controls.digest(task) or op["core_id"] != task["core_id"]:
            raise ValueError("course order or task binding changed")
        groups[tuple(task["imports"])].append((i, task))
    hits = {}
    for group in groups.values():
        hits.update(exposure._probe(group))
    if (controls.digest([[*k, hits[k]] for k in sorted(hits)]) != EVIDENCE or
            exposure.proof_input_digest(exposure.ROOT) != exposure.SOURCE):
        raise ValueError("recheck direct exposure and production sources")
    direct = {i for i, _, _ in hits}
    return {t["core_id"]: ("direct" if i in direct else
                           "listed_miss" if t["interfaces"] else "unlisted")
            for i, t in enumerate(tasks)}


def _paired(slots, rows):
    """Compare display orders only on the intersection of reviewed pairs."""
    verdict = {row["id"]: all(row[k] for k in controls.CRITERIA) for row in rows}
    split_cores = defaultdict(lambda: defaultdict(dict))
    for key, s in slots.items():
        split_cores[s["split"]][s["core_id"]][s["arm"]] = verdict.get(key)
    result = {}
    for split, cores in split_cores.items():
        block = {k: dict(win=0, loss=0, tie=0) for k in ("forward", "reverse")}
        eligible = complete = 0
        for arms in cores.values():
            if "neutral_reverse" not in arms:
                continue
            eligible += 1
            values = [arms[a + suffix] for suffix in ("", "_reverse")
                      for a in ("structured", "neutral")]
            if None in values:
                continue
            complete += 1
            for order, a, b in (("forward", *values[:2]), ("reverse", *values[2:])):
                block[order]["tie" if a == b else "win" if a else "loss"] += 1
        block["joint"] = dict(eligible=eligible, complete=complete, missing=eligible - complete)
        result[split] = block
    return result


def _analyze(packet, labels, rows, *, schedule):
    """Pure counting on a checked packet or synthetic fixture. Never reassign a response."""
    if schedule not in ("original", "revised"):
        raise ValueError("unknown schedule")
    ops = [r["operator"] for r in packet["rows"]]
    if (not isinstance(labels, dict) or set(labels) != {op["core_id"] for op in ops} or
            any(not isinstance(v, str) or v not in LABELS for v in labels.values())):
        raise ValueError("expected one recognized label per core")
    api = controls if schedule == "original" else lengths
    seal = controls.digest(packet)
    rows = list(rows)
    # Reject invalid or duplicate judgments before any exclusions.
    full = api.tally(packet, rows, expected_digest=seal)
    slots = api.assign(packet, expected_digest=seal)
    reports, paired = {}, {}
    for population, allowed in POPULATIONS.items():
        keep = {core for core, label in labels.items() if label in allowed}
        if population == "matched":
            reports[population] = full
            paired[population] = _paired(slots, rows)
            continue
        # Reuse the original denominator rules. The subset ids are internal
        # only and must match the original slot payload exactly.
        subset = dict(packet, rows=[r for r in packet["rows"] if r["operator"]["core_id"] in keep])
        sub_seal = controls.digest(subset)
        sub_slots = api.assign(subset, expected_digest=sub_seal)
        keys = {(v["core_id"], v["arm"]): k for k, v in sub_slots.items()}
        mapping = {}
        for k, v in slots.items():
            if v["core_id"] in keep:
                key = keys[v["core_id"], v["arm"]]
                if sub_slots[key] != v:
                    raise ValueError("a subset changed the assigned input")
                mapping[k] = key
        if len(mapping) != len(sub_slots) or set(mapping.values()) != set(sub_slots):
            raise ValueError("invalid subset correspondence")
        selected = [dict(r, id=mapping[r["id"]]) for r in rows if r["id"] in mapping]
        reports[population] = api.tally(subset, selected, expected_digest=sub_seal)
        paired[population] = _paired(sub_slots, selected)
    return dict(schedule=schedule, assignment_digest=controls.digest(list(slots)),
                populations=reports, paired=paired)


def analyze(rows, *, schedule):
    """Score one operator ledger on the public seed-zero schedule after fresh Lean checks."""
    packet = controls.project_course(seed=0)
    labels = _measure(packet)
    return dict(_analyze(packet, labels, rows, schedule=schedule),
                evidence_digest=EVIDENCE, projection_digest=controls.PROJECTION)


def audit():
    """No learner observations. Only count pre-existing opportunities for each contrast."""
    packet = controls.project_course(seed=0)
    labels = _measure(packet)
    old, new = (_analyze(packet, labels, [], schedule=name) for name in ("original", "revised"))
    if old["populations"] != new["populations"] or old["paired"] != new["paired"]:
        raise ValueError("inconsistent eligibility across schedules")
    counts = {}
    for name, splits in new["populations"].items():
        counts[name] = {
            split: dict(cores=r["cores"], families=r["families"],
                        reversible=new["paired"][name][split]["joint"]["eligible"],
                        assignments=sum(a["assigned"] for a in r["by_arm"].values()))
            for split, r in splits.items()
        }
    return dict(populations=counts, evidence_digest=EVIDENCE,
                projection_digest=controls.PROJECTION, lean_sources=exposure.SOURCE,
                schedules={s["schedule"]: s["assignment_digest"] for s in (old, new)},
                model_performance_measured=False)


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("The audit takes no inputs.")
    print(json.dumps(audit(), indent=2, sort_keys=True))
