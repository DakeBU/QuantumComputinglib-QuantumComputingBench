"""Count adjudicated prose plans for one trusted visibility.project_course packet."""
from collections import defaultdict

from visibility import ARMS, digest

CRITERIA = ("target", "derivation", "closure")
COMPARISONS = (("flat", "question"), ("structured", "flat"))


def assign(packet):
    """Bind each review slot to the entire in-memory projection, including its seed."""
    seal = digest(packet)
    slots = {}
    cores = set()
    for row in packet["rows"]:
        op = row["operator"]
        core = op["core_id"]
        if core in cores or op["seed"] != packet["seed"]:
            raise ValueError("expected one row per core under the designated seed")
        cores.add(core)
        if op["skip"] == "no_contrast" and not row["prompts"]:
            continue
        if op["skip"] is not None or set(row["prompts"]) != set(ARMS):
            raise ValueError("expected all three arms or a singleton without prompts")
        for arm in ARMS:
            key = digest(["planning-visibility-v1", seal, core, arm])
            slots[key] = op["split"], op["family"], core, arm
    return slots


def _summary(groups):
    by_arm = {}
    for arm in ARMS:
        observed = [g[arm] for g in groups.values() if g[arm] is not None]
        by_arm[arm] = {
            "assigned": len(groups), "reviewed": len(observed),
            "passed": sum(all(r) for r in observed), "missing": len(groups) - len(observed),
            **{name: sum(r[i] for r in observed) for i, name in enumerate(CRITERIA)},
        }
    comparisons = {}
    for after, before in COMPARISONS:
        counts = dict(win=0, loss=0, tie=0, incomplete=0)
        for record in groups.values():
            x, y = record[after], record[before]
            if x is None or y is None:
                counts["incomplete"] += 1
            elif all(x) == all(y):
                counts["tie"] += 1
            else:
                counts["win" if all(x) else "loss"] += 1
        comparisons[after + "_vs_" + before] = counts
    return {"by_arm": by_arm, "comparisons": comparisons,
            "families": len({family for family, _ in groups})}


def tally(packet, rows):
    """Summarize one final human verdict per reviewed slot. Never infer a missing verdict."""
    assigned = assign(packet)
    by_split = defaultdict(lambda: defaultdict(dict))
    for split, family, core, arm in assigned.values():
        by_split[split][family, core][arm] = None
    for row in rows:
        if (not isinstance(row, dict) or set(row) != {"id", *CRITERIA}
                or not isinstance(row["id"], str) or row["id"] not in assigned
                or any(type(row[k]) is not bool for k in CRITERIA)):
            raise ValueError("expected an assigned id and three boolean judgments")
        split, family, core, arm = assigned[row["id"]]
        record = by_split[split][family, core]
        if record[arm] is not None:
            raise ValueError("duplicate verdict")
        record[arm] = tuple(row[k] for k in CRITERIA)
    return {split: _summary(groups) for split, groups in by_split.items()}
