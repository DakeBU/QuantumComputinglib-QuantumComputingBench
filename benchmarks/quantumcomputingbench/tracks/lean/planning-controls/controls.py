"""Byte-length and display-order controls for public v7 proof planning."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "planning-visibility"))
from visibility import digest, project_course
from plans import CRITERIA, assign as check_slots

PROJECTION = "7d0c7b8c03d2326fa5fd6cd1b47afd6ae4b8eb5858bb7750d04a0e1efdce8def"
SCHEDULE = "a1f0d53915496e89a073f4e644c54ec748faa6407972bc185a5ef8e37999b256"
BASE = ("question", "flat", "neutral", "structured")
ARMS = BASE + tuple(a + "_reverse" for a in BASE[1:])
CONTRASTS = (
    ("flat", "question"), ("neutral", "flat"), ("structured", "flat"),
    ("structured", "neutral"), ("neutral_reverse", "flat_reverse"),
    ("structured_reverse", "flat_reverse"), ("structured_reverse", "neutral_reverse"),
    *((a + "_reverse", a) for a in BASE[1:]),
)
QUESTION = {"question", "assumptions", "conventions", "imports", "instruction",
            "universe_parameters", "target"}


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def _cards(row):
    prompts = row["prompts"]
    q, flat, graph = (prompts[k] for k in ("question", "flat", "structured"))
    cards, edges = flat.get("cards"), graph.get("edges")
    if (set(q) != QUESTION or flat != dict(q, cards=cards)
            or graph != dict(flat, edges=edges)
            or not isinstance(cards, list) or not cards or not isinstance(edges, list)):
        raise ValueError("expected matched question, statements and graph")
    labels = [f"C{i:02}" for i in range(1, len(cards) + 1)]
    if (set(row["operator"]["aliases"]) != {"target", *labels}
            or any(set(c) != {"id", "statement"} or c["id"] != label
                   or not isinstance(c["statement"], str) or not c["statement"]
                   for c, label in zip(cards, labels))):
        raise ValueError("invalid labelled cards")
    tails = {}
    for edge in edges:
        if set(edge) != {"head", "requires"}:
            raise ValueError("unexpected edge metadata")
        head, tail = edge["head"], edge["requires"]
        if (head in tails or head not in {"target", *labels}
                or not tail or tail != sorted(set(tail)) or not set(tail) <= set(labels)):
            raise ValueError("invalid prerequisite set")
        tails[head] = tail
    # Every non-root must be reachable backwards. Remove sources to reject cycles.
    if {x for tail in tails.values() for x in tail} != set(labels) or "target" not in tails:
        raise ValueError("missing cards or target edge")
    pending = {"target", *labels}
    while pending:
        ready = {h for h in pending if pending.isdisjoint(tails.get(h, ()))}
        if not ready:
            raise ValueError("cyclic dependencies")
        pending -= ready
    # Fix key order independently of the order in a deserialized packet.
    return ({k: q[k] for k in sorted(q)},
            [dict(id=c["id"], statement=c["statement"]) for c in cards],
            [dict(head=h, requires=t) for h, t in tails.items()])


def _variants(row):
    q, cards, edges = _cards(row)
    variants = {"question": encode(q)}
    for suffix, display in [("", cards), ("_reverse", cards[::-1])]:
        if suffix and len(cards) == 1:
            break
        flat = dict(q, cards=display)
        structured = encode(dict(flat, edges=edges))
        length = len(structured.encode()) - len(encode(dict(flat, padding="")).encode())
        if length < 0:
            raise ValueError("no room for the padding field")
        variants["flat" + suffix] = encode(flat)
        variants["neutral" + suffix] = encode(dict(flat, padding="." * length))
        variants["structured" + suffix] = structured
    return variants


def assign(packet, *, expected_digest):
    """Require a separately recorded projection digest before deriving slots."""
    if digest(packet) != expected_digest:
        raise ValueError("projection differs from the precommitted schedule input")
    seed = packet["seed"]
    if (type(seed) is not int or not 0 <= seed < 2**32 or
            any(type(r["operator"]["seed"]) is not int for r in packet["rows"])):
        raise ValueError("expected unsigned 32-bit integer seeds")
    check_slots(packet)
    strata = defaultdict(list)
    for row in packet["rows"]:
        op = row["operator"]
        if op["skip"] is None:
            choices = _variants(row)
            strata[op["split"], len(choices)].append((op, choices))
    slots = {}
    for (split, size), group in sorted(strata.items()):
        # Rotate conditions over a deterministic permutation of cores within each stratum.
        group.sort(key=lambda pair: digest([expected_digest, pair[0]["core_id"]]))
        for i, (op, choices) in enumerate(group):
            offset = i % size
            arms = list(choices)
            for arm in arms[offset:] + arms[:offset]:
                core = op["core_id"]
                prompt = choices[arm]
                key = digest(["planning-controls-v1", expected_digest, core, arm, prompt])
                slots[key] = dict(core_id=core, split=split, family=op["family"],
                                  arm=arm, prompt=prompt)
    if expected_digest == PROJECTION and digest(list(slots)) != SCHEDULE:
        raise ValueError("the ordered schedule differs from the recorded v7 controls")
    return slots

def tally(packet, rows, *, expected_digest):
    """Keep unobserved verdicts distinct from unavailable order contrasts."""
    slots = assign(packet, expected_digest=expected_digest)
    groups = defaultdict(lambda: defaultdict(dict))
    for slot in slots.values():
        groups[slot["split"]][slot["family"], slot["core_id"]][slot["arm"]] = None
    for r in rows:
        if (not isinstance(r, dict) or set(r) != {"id", *CRITERIA}
                or not isinstance(r["id"], str) or r["id"] not in slots
                or any(type(r[k]) is not bool for k in CRITERIA)):
            raise ValueError("expected a scheduled id and three Boolean judgments")
        slot = slots[r["id"]]
        record = groups[slot["split"]][slot["family"], slot["core_id"]]
        arm = slot["arm"]
        if record[arm] is not None:
            raise ValueError("duplicate verdict")
        record[arm] = tuple(r[k] for k in CRITERIA)

    report = {}
    for split, cores in groups.items():
        by_arm, pairs, coverage = {}, {}, {}
        for arm in ARMS:
            eligible = [v[arm] for v in cores.values() if arm in v]
            seen = [v for v in eligible if v is not None]
            by_arm[arm] = dict(assigned=len(eligible), reviewed=len(seen),
                               passed=sum(all(v) for v in seen), missing=len(eligible) - len(seen),
                               **{k: sum(v[i] for v in seen) for i, k in enumerate(CRITERIA)})

        def compare(after, before, *, multicard=False):
            key = after + "_vs_" + before + ("_multicard" if multicard else "")
            counts = dict(win=0, loss=0, tie=0, incomplete=0)
            for record in cores.values():
                if (after not in record or before not in record
                        or (multicard and 'flat_reverse' not in record)):
                    continue
                a, b = record[after], record[before]
                if a is None or b is None:
                    counts["incomplete"] += 1
                elif all(a) == all(b):
                    counts["tie"] += 1
                else:
                    counts["win" if all(a) else "loss"] += 1
            pairs[key] = counts
            n = sum(counts.values())
            coverage[key] = dict(eligible=n, unavailable=len(cores) - n)

        for after, before in CONTRASTS:
            compare(after, before)
        compare("structured", "neutral", multicard=True)
        compare("structured", "flat", multicard=True)
        compare("neutral", "flat", multicard=True)
        report[split] = dict(cores=len(cores), families=len({f for f, _ in cores}),
                             by_arm=by_arm, comparisons=pairs, coverage=coverage)
    return report


def audit():
    packet = project_course(seed=0)
    slots = assign(packet, expected_digest=PROJECTION)
    sizes = Counter()
    groups = defaultdict(dict)
    for slot in slots.values():
        arm = slot["arm"]
        sizes[arm] += len(slot["prompt"].encode())
        groups[slot["core_id"]][arm] = slot["prompt"]
    paired = 0
    for prompts in groups.values():
        for suffix in ("", "_reverse"):
            if "neutral" + suffix in prompts:
                lengths = {len(prompts[a + suffix].encode()) for a in ("neutral", "structured")}
                if len(lengths) != 1:
                    raise ValueError("unequal prompt length")
                paired += 1
    return dict(projection_digest=PROJECTION, schedule_digest=digest(list(slots)),
                course_digest=packet["course_digest"], seed=packet["seed"],
                cores=len(packet["rows"]), matched=len(groups), presentations=len(slots),
                by_split=Counter(slot["split"] for slot in slots.values()),
                by_arm=Counter(slot["arm"] for slot in slots.values()),
                byte_matched_pairs=paired, total_utf8_bytes=sizes,
                model_performance_measured=False, provider_tokens_measured=False)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
