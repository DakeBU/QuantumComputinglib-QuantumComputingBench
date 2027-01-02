"""Prepare and summarize the offline proof-finding study for readers."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import secrets
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "src"))
import qcb_proof_paths as paths

# Frozen source identities only. These public exercises are calibration material.
ROUTES_SHA256 = "2e406c70bbb884e7beb1f3db190daea5c0fa8cfc83e357e25e274135bcb3bd02"
PARENTS = {
    "sp-005": ("test_public", "marginal-norm-pythagorean",
               "0821f527326022b9972f0d4083b8a2a99c179263e36e5d27112f6cb5c1c98865"),
    "sp-007": ("test_public", "sequential-transfer-composition",
               "22dfe5a670aeba9bec8bea6209789cb26784265fb68d49a47177c3a3c741f7f4"),
    "be-112": ("dev", "be-lcu-composite-unitary",
               "f0d61f87e50ec90e5811ab7333684aaae090d01347814e037b5ed6c241ae9e61"),
}
GROUPS = ("novice", "experienced")
ARMS = {"G": "guide", "F": "flat"}
# In permutation order, assign complementary sequences by parity. Alternate
# when the switch occurs to balance previous arms within periods over two blocks.
SEQUENCES = (("GGF", "FFG"), ("GFF", "FGG"))
PARITY = (0, 1, 1, 0, 0, 1)
SEARCH = ("completed", "timeout", "stopped")
STATUSES = (*SEARCH, "uncued_only", "missed", "unlogged")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def digest(value):
    return sha256(encode(value)).hexdigest()


def parse(text):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "duplicate JSON field")
        return obj

    def reject(_):
        raise ValueError("expected integer measurements")

    obj = json.loads(text, object_pairs_hook=unique, parse_float=reject, parse_constant=reject)
    encode(obj)  # Reject escaped lone surrogates.
    return obj


def fields(obj, keys):
    require(isinstance(obj, dict) and set(obj) == set(keys), "expected fields " + ", ".join(keys))


def materials(nonce, config):
    """Return only the two prompt phases and operator source locators."""
    require(sha256(Path(paths.__file__).read_bytes()).hexdigest() == ROUTES_SHA256,
            "recheck public route source")
    require(tuple(r.core for r in paths.ROUTES) == tuple(PARENTS), "unexpected public goals")
    files, sources = {}, {}
    for route in paths.ROUTES:
        core = route.core
        split, family, contract = PARENTS[core]
        anchors = {}
        for name in [route.theorem, *(card.name for card in route.cards)]:
            full, path, start, end, text = paths.declaration(route, name)
            anchors[name] = dict(id=full, path=path, start=start, end=end,
                                 sha256=sha256(text.encode()).hexdigest())
        sources[core] = dict(core_id="qcb-core-" + core, split=split, family=family,
                             contract_hash=contract, declarations=anchors)
        claims = [text for _, text in route.probes]
        cards = [dict(id=anchors[c.name]["id"], fact=c.fact) for c in route.cards]
        edges = [dict(relation="joint_inputs" if len(join) > 2 else "use_in_sequence",
                      members=[anchors[name]["id"] for name in join]) for join in route.joins]
        require(len(set(claims)) == 2 and len(cards) == len(anchors) - 1 == 3
                and {k for edge in edges for k in edge["members"]} == {c["id"] for c in cards},
                "unexpected claims, cards or relations")

        # Sort by content independently of the verdicts. Reuse this order across arms.
        claims.sort(key=lambda text: digest([nonce, core, text]))
        cards.sort(key=lambda card: digest([nonce, core, card["id"]]))
        question = dict(time_ms=config["uncued_ms"], assumptions=route.setup, claims=claims,
                        instruction="Work from these assumptions alone. For each claim, give a proof "
                                    "or a counterexample and state which assumptions matter.")
        aid = dict(time_ms=config["search_ms"], cards=cards,
                   instruction="Revisit both claims using only these materials. Identify a useful "
                               "declaration, justify its assumptions, explain how the steps fit "
                               "and give a counterexample to any false claim.")
        files[core + "-question.json"] = encode(question)
        files[core + "-flat.json"] = encode(aid)
        files[core + "-guide.json"] = encode(dict(aid, relations=edges))
    return files, sources


def schedule(config, nonce):
    for group in GROUPS:
        for block in range(1, config["blocks_per_group"] + 1):
            key = [nonce, group, block]
            goals = sorted(PARENTS, key=lambda goal: digest(key + [goal]))
            orders = zip(permutations(goals), PARITY, strict=True)
            for order, parity in sorted(orders, key=lambda pair: digest(key + [pair])):
                sequence = SEQUENCES[(block - 1) % 2][parity]
                seat = digest(["seat", *key, order])
                for period, (goal, arm) in enumerate(zip(order, sequence, strict=True), 1):
                    yield dict(group=group, block=block, seat=seat, period=period,
                               goal=goal, arm=ARMS[arm])


def design(config, nonce):
    fields(config, ("blocks_per_group", "uncued_ms", "search_ms"))
    require(all(type(v) is int and v > 0 for v in config.values()), "expected positive integers")
    require(config["blocks_per_group"] <= 100 and
            max(config["uncued_ms"], config["search_ms"]) <= 86_400_000, "pilot size or cap exceeded")
    require(isinstance(nonce, str) and len(nonce) == 32 and
            all(c in "0123456789abcdef" for c in nonce), "invalid study identity")
    files, sources = materials(nonce, config)
    order = list(schedule(config, nonce))
    plan = dict(schema="qcb.reader_study.v1", nonce=nonce, config=config,
                exposure="public_calibration_only", source_access="supplied_materials_only",
                snapshot_id="qcb-snapshot-ffa644f0da3031a1ce754b9a",
                catalog_hash="5269b9f2521e3bf14db293fea34895f6e44a387c2479c164407b4d16dd9a2247",
                sources=sources, routes_sha256=ROUTES_SHA256,
                script_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                materials={name: sha256(data).hexdigest() for name, data in files.items()},
                schedule_sha256=digest(order))
    pin = digest(plan)
    slots = {digest([pin, row]): row for row in order}
    require(len(slots) == len(order), "duplicate assignment")
    files["plan.json"] = encode(plan)
    files["schedule.jsonl"] = b"".join(encode(dict(row, id=k)) for k, row in slots.items())
    return pin, slots, files


def prepare(directory, config):
    pin, slots, files = design(config, secrets.token_hex(16))
    directory.mkdir(parents=True, exist_ok=False, mode=0o700)
    files["journal.jsonl"] = b""
    for name, data in files.items():
        with (directory / name).open("xb") as target:
            target.write(data)
    return dict(plan_sha256=pin, assigned=len(slots), seats=len(slots) // 3)


def observation(row, slots, seen, cap):
    fields(row, ("id", "status", "uncued_success", "elapsed_ms", "events"))
    key, status, success = row["id"], row["status"], row["uncued_success"]
    require(isinstance(key, str) and key in slots and key not in seen,
            "unknown or repeated assignment")
    require(status in STATUSES and (success is None or type(success) is bool), "invalid status or mark")
    elapsed, events = row["elapsed_ms"], row["events"]
    if status not in SEARCH:
        require(elapsed is None and events == [] and (status == "uncued_only" or success is None),
                "unexpected data for an unobserved phase")
    else:
        require(type(elapsed) is int and 0 <= elapsed <= cap, "invalid search duration")
        require(status != "timeout" or elapsed == cap, "timeout before cap")
        require(status != "stopped" or elapsed < cap, "use timeout at cap")
        require(isinstance(events, list), "expected search events")
    prior, useful, turns = 0, None, 0
    for event in events:
        fields(event, ("kind", "ms"))
        at = event["ms"]
        require(type(at) is int and prior <= at <= elapsed, "invalid event time or order")
        prior = at
        if event["kind"] == "first_useful":
            require(useful is None, "first useful declaration recorded twice")
            useful = at
        else:
            require(event["kind"] == "wrong_turn", "unknown search event")
            turns += 1
    return key, dict(status=status, success=success, elapsed=elapsed, useful=useful, turns=turns)


def summarize(records):
    status = Counter(r["status"] for r in records)
    searches = [r for r in records if r["status"] in SEARCH]
    marks = [r["success"] for r in records if r.get("success") is not None]
    useful = [r["useful"] for r in searches if r["useful"] is not None]
    completed = [r["elapsed"] for r in searches if r["status"] == "completed"]
    return dict(assigned=len(records), status={s: status[s] for s in STATUSES},
                uncued=dict(marked=len(marks), passed=sum(marks), unknown=len(records) - len(marks)),
                searches=len(searches), wrong_turns=sum(r["turns"] for r in searches) if searches else None,
                first_useful_ms=dict(observed=len(useful), none_observed=len(searches) - len(useful),
                                     median=median(useful) if useful else None),
                completion_ms=dict(observed=len(completed), median=median(completed) if completed else None))


def report(directory, pin):
    raw = (directory / "plan.json").read_bytes()
    require(sha256(raw).hexdigest() == pin, "plan digest mismatch")
    plan = parse(raw.decode("utf-8"))
    require(isinstance(plan, dict) and "config" in plan and "nonce" in plan, "invalid plan")
    actual, slots, files = design(plan["config"], plan["nonce"])
    require(actual == pin, "study software, sources or settings changed")
    for name, data in files.items():
        require((directory / name).read_bytes() == data, "changed study file " + name)
    records = {}
    with (directory / "journal.jsonl").open(encoding="utf-8") as journal:
        for line_no, line in enumerate(journal, 1):
            try:
                key, result = observation(parse(line), slots, records, plan["config"]["search_ms"])
            except ValueError as exc:
                raise ValueError(f"journal line {line_no} rejected ({exc})") from exc
            records[key] = result
    groups = {}
    for group in GROUPS:
        groups[group] = {}
        for arm in ARMS.values():
            cell = [(slot, records.get(k, {"status": "unlogged"})) for k, slot in slots.items()
                    if slot["group"] == group and slot["arm"] == arm]
            result = summarize([r for _, r in cell])
            result["first_period"] = summarize([r for slot, r in cell if slot["period"] == 1])
            groups[group][arm] = result
    return dict(plan_sha256=pin, scope=plan["exposure"], assigned=len(slots),
                seats_per_group=6 * plan["config"]["blocks_per_group"], by_group=groups)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("prepare", "report"):
        sub = commands.add_parser(name)
        sub.add_argument("directory", type=Path)
        if name == "prepare":
            sub.add_argument("--config", type=Path, required=True)
        else:
            sub.add_argument("--plan", required=True)
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            result = prepare(args.directory, parse(args.config.read_text(encoding="utf-8")))
        else:
            result = report(args.directory, args.plan)
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
