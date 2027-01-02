"""Measure the size cue in public planning controls and remove it at fixed card count."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "planning-controls"))
import controls as old

# Ordered slot digest for the seed-zero public course, checked before dispatch or scoring.
SCHEDULE = "3c26af35e0956e0fb9e9d8ee7e4a0820b64a53a0c9541b50eb537855d70a8ec0"


def _size(n):
    if type(n) is not int or not 1 <= n <= 99:
        raise ValueError("expected 1 to 99 fixed-width card labels")


def _max_edges(n, h):
    return h * n - h * (h - 1) // 2


def feasible(cards):
    """All (nonempty prerequisite sets, dependencies) on cards plus one root."""
    _size(cards)
    return {(h, d) for h in range(1, cards + 1)
            for d in range(cards, _max_edges(cards, h) + 1)}


def _increment(h, d):
    # Compact JSON. One head is 'target', every other label is three ASCII bytes.
    return 13 + 28 * h + 6 * d


def infer(cards, increment):
    """Infer counts from the old neutral arm and its unpadded flat size alone."""
    _size(cards)
    if type(increment) is not int:
        raise ValueError("expected a byte count")
    pairs = set()
    for h in range(1, cards + 1):
        d, remainder = divmod(increment - _increment(h, 0), 6)
        if not remainder and cards <= d <= _max_edges(cards, h):
            pairs.add((h, d))
    if not pairs:
        raise ValueError("no rooted graph matches this byte count")
    return pairs


def _bytes(prompt):
    return len(prompt.encode("utf-8"))


def _repad(payload):
    """Use only the visible flat content and card count to set the common budget."""
    cards = len(payload["cards"])
    _size(cards)
    maximum = _increment(cards, _max_edges(cards, cards))
    flat = {k: v for k, v in payload.items() if k != "edges"}
    increment = _bytes(old.encode(payload)) - _bytes(old.encode(flat))
    if increment > maximum:
        raise ValueError("graph exceeds the complete DAG budget")
    return old.encode(dict(payload, padding="." * (maximum - increment)))


def _schedule(original, seal):
    revised, reverse_map = {}, {}
    for prior, slot in original.items():
        arm, prompt = slot["arm"], slot["prompt"]
        if arm.startswith(("neutral", "structured")):
            payload = json.loads(prompt)
            if arm.startswith("neutral"):
                del payload["padding"]
            prompt = _repad(payload)
        key = old.digest(["planning-length-v1", prior, prompt])
        revised[key] = dict(slot, prompt=prompt)
        reverse_map[key] = prior
    if set(revised).intersection(original) or len(revised) != len(original):
        raise ValueError("ambiguous schedule ids")
    if seal == old.PROJECTION and old.digest(list(revised)) != SCHEDULE:
        raise ValueError("revised schedule differs from the recorded assignment")
    return revised, reverse_map


def assign(packet, *, expected_digest):
    original = old.assign(packet, expected_digest=expected_digest)
    return _schedule(original, expected_digest)[0]


def tally(packet, rows, *, expected_digest):
    """Validate the new namespace, then reuse the original paired counting rules."""
    original = old.assign(packet, expected_digest=expected_digest)
    _, prior = _schedule(original, expected_digest)
    translated = []
    for row in rows:
        if (not isinstance(row, dict) or not isinstance(row.get("id"), str)
                or row["id"] not in prior):
            raise ValueError("verdict does not belong to this schedule")
        translated.append(dict(row, id=prior[row["id"]]))
    return old.tally(packet, translated, expected_digest=expected_digest)


def _check(arms, revised, suffix):
    flat, neutral, structured = (arms[a + suffix] for a in ("flat", "neutral", "structured"))
    cards = len(json.loads(flat)["cards"])
    candidates = infer(cards, _bytes(neutral) - _bytes(flat))
    # Only after inference, compare against the evaluator's actual graph.
    edges = json.loads(structured)["edges"]
    truth = (len(edges), sum(len(e["requires"]) for e in edges))
    if truth not in candidates or _bytes(neutral) != _bytes(structured):
        raise ValueError("old length cue disagrees with the projected graph")
    updated = revised["neutral" + suffix]
    if (updated != _repad(json.loads(flat))
            or _bytes(updated) != _bytes(revised["structured" + suffix])):
        raise ValueError("new control does not match the flat-only budget")
    return len(candidates), len(feasible(cards)), _bytes(updated) - _bytes(neutral)


def audit():
    packet = old.project_course(seed=0)
    original = old.assign(packet, expected_digest=old.PROJECTION)
    revised, mapping = _schedule(original, old.PROJECTION)
    by_core = defaultdict(dict)
    new = defaultdict(dict)
    for key, slot in revised.items():
        row = slot["split"], slot["core_id"]
        by_core[row][slot["arm"]] = original[mapping[key]]["prompt"]
        new[row][slot["arm"]] = slot["prompt"]
    splits = defaultdict(Counter)
    costs = []
    for row, arms in by_core.items():
        split, _ = row
        count, possible, overhead = _check(arms, new[row], "")
        costs.append(overhead)
        stats = splits[split]
        stats["matched"] += 1
        stats["unique"] += int(count == 1)
        stats["ambiguous"] += int(count > 1)
        stats["unique_from_card_count"] += int(possible == 1)
        stats["unique_only_with_length"] += int(count == 1 < possible)
        stats["fewer_candidates_with_length"] += int(count < possible)
        if "neutral_reverse" in arms:
            if (count, possible, overhead) != _check(arms, new[row], "_reverse"):
                raise ValueError("reversal changed the counts or overhead")
            costs.append(overhead)
    return dict(projection_digest=old.PROJECTION, original_schedule=old.SCHEDULE,
                revised_schedule=old.digest(list(revised)), presentations=len(original),
                matched_cores=len(by_core), excluded_cores=len(packet["rows"]) - len(by_core),
                pairs=len(costs), by_split=splits,
                extra_bytes_per_arm=dict(minimum=min(costs), maximum=max(costs), total=sum(costs)),
                provider_tokens_measured=False, model_performance_measured=False)


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
