"""Report exposure and repair boundaries for the three sealed workbook intakes."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[2]
ROOT = BENCH.parents[1]
sys.path.insert(0, str(BENCH / "src"))
from qcb_core import digest, read_json
from qcb_curriculum import core_contract, validate_proposals
from qcb_runtime_inputs import load_history
from qcb_runtime_association import B, OLD_COMMIT

PROPOSALS = B + "tracks/non-lean/proposals/"
PENDING = "unassigned_pending_reconciliation"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def frozen(history, name):
    """Read only named, inventoried benchmark files. Payload hashes also bind raw bytes."""
    expected = history["source_inventory"][name]
    data = (ROOT / name).read_bytes()
    require(hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest() == expected["sha256_lf"],
            "historical source changed: " + name)
    return json.loads(data)


def verify_packet(row, packet, snapshot, nodes):
    keys = ("slot", "core_id", "family", "split", "snapshot_id")
    require(all(row[k] == packet[k] for k in keys)
            and row["snapshot_id"] == snapshot == packet["graph_version"]
            and digest(packet) == row["item_digest"]
            and digest(core_contract(packet)) == row["contract_hash"],
            "packet identity or contract changed: " + row["slot"])
    require(set(row["source_nodes"]) == set(packet["target_nodes"] + packet["supporting_nodes"])
            and set(row["source_nodes"]) <= nodes, "unknown or inconsistent graph anchors")
    if packet["contribution_type"] == "new_candidate":
        require(row["split"] == PENDING and row["admission"] == "candidate_not_counted"
                and row["core_id"] == "candidate:" + row["proposal_id"]
                and row["proposal_id"] == packet["proposal_id"]
                and row["proposed_contract"] == core_contract(packet), "candidate was promoted or reassigned")
    else:
        require(packet["contribution_type"] == "existing_core_view"
                and row["admission"] == "existing_core_view_proposed_not_installed",
                "unexpected view status")


def workbook(history):
    catalog = history["catalog"]
    graph = frozen(history, history["graph_reference"]["source"])
    nodes = {n["id"] for n in graph["nodes"]}
    require(graph["snapshot_id"] == catalog["snapshot_id"], "graph snapshot mismatch")
    files = sorted(p for p in history["source_inventory"] if p.startswith(PROPOSALS) and p.endswith(".json"))
    rows = {}
    for name in files:
        row = frozen(history, name)
        require(name == PROPOSALS + row["proposal_id"] + ".json" and row["slot"] not in rows,
                "duplicate slot or mismatched proposal filename")
        packet = frozen(history, row["payload_path"])
        require(hashlib.sha256((ROOT / row["payload_path"]).read_bytes()).hexdigest() == row["payload_sha256"],
                "workbook payload bytes changed")
        verify_packet(row, packet, catalog["snapshot_id"], nodes)
        rows[row["slot"]] = row
    validate_proposals(catalog, list(rows.values()))
    extra = sorted(p.name for p in (ROOT / PROPOSALS).glob("*.json") if PROPOSALS + p.name not in files)
    return rows, extra


def exposure(rows, decisions, catalog, legacy):
    views = decisions["views"]
    candidates = decisions["candidates"]
    require(set(rows) == set(views) | set(candidates) and not set(views) & set(candidates),
            "audit must cover every slot exactly once")
    groups = decisions["review_together"]
    require(all(groups) and Counter(s for group in groups for s in group) == Counter(candidates.keys()),
            "review groups must partition the candidates")
    family_groups = {}
    for i, group in enumerate(groups):
        for s in group:
            family = rows[s]["family"]
            require(family_groups.setdefault(family, i) == i, "proposed family split between review groups")

    active = {r["core_id"]: r for r in catalog["cores"]}
    held = {r["core_id"]: r for r in catalog["withheld_cores"]}
    result = {}
    for slot, row in sorted(rows.items()):
        item = {k: row[k] for k in ("core_id", "contract_hash", "item_digest", "family", "split", "payload_path")}
        if slot in views:
            require(item["core_id"] == "qcb-core-" + views[slot] and item["core_id"] in active,
                    "view must inherit an active core")
            result[slot] = dict(item, disposition="same_core_exposition")
            continue
        note = candidates[slot]
        require(item["split"] == PENDING and set(note) - {"legacy"} == {"compare", "related", "boundary"}
                and note["boundary"].strip() and note["compare"]
                and set(note["related"]) <= rows.keys() - {slot}, "invalid candidate boundary: " + slot)
        neighbors = {}
        for short in note["compare"]:
            key = "qcb-core-" + short
            require(key in active or key in held, "unknown comparison: " + key)
            core = active.get(key) or held[key]
            neighbors[key] = {"split": core["split"], "withheld": key in held, "contract_hash": core["contract_hash"]}
        legacy_splits = {key: legacy[key] for key in note.get("legacy", [])}
        result[slot] = dict(item, disposition="public_study_only", boundary=note["boundary"],
                            related_slots=note["related"], comparisons=neighbors, legacy_splits=legacy_splits,
                            active_split_contacts=sorted({n["split"] for n in neighbors.values() if not n["withheld"]}))
    return result


def withdrawals(history, actions):
    held = {r["core_id"]: r for r in history["catalog"]["withheld_cores"]}
    policy = frozen(history, B + "shared/current-policy.json")["withdrawals"]
    require({r["core_id"] for r in policy} == set(held) == {"qcb-core-" + key for key in actions}
            and len(policy) == len(held), "withdrawal coverage changed")
    original = {r["core_id"]: r for r in frozen(history, B + "data/public/nl-v12/release.json")}
    records = {}
    for row in policy:
        key = row["core_id"]
        core = held[key]
        old = original[key]
        review = frozen(history, B + row["review"])
        findings = [f for f in review["items"] if f["core_id"] == key]
        require(len(findings) == 1 and digest(review) == row["review_digest"]
                and digest(findings[0]) == row["finding_digest"]
                and findings[0]["item_digest"] == digest(old) == row["predecessor_item_digest"] == core["item_digest"]
                and digest(core_contract(old)) == core["contract_hash"]
                and old["split"] == core["split"] == "test_public"
                and old["family"] == core["family"] and core["proposal_only"] is True
                and core["status"] == "withheld_not_current_gold", "withdrawal binding mismatch: " + key)
        note = actions[key.removeprefix("qcb-core-")]
        require(set(note) == {"action", "test"} and all(s.strip() for s in note.values()),
                "missing repair boundary: " + key)
        records[key] = {**note, "finding_digest": row["finding_digest"], "review": row["review"],
                        "verdict": findings[0]["verdict"], "disposition": core["status"],
                        **{k: core[k] for k in ("contract_hash", "item_digest", "family", "split")}}
    return records


def audit(export=None):
    history = load_history()
    catalog = history["catalog"]
    require(export is None or export == catalog, "supplied registry differs from sealed historical catalog")
    rows, outside = workbook(history)
    decisions = read_json(HERE / "decisions.json")
    legacy = {r["key"]: r["split"] for r in frozen(history, B + "data/public/release-v3/release.json")}
    items = exposure(rows, decisions, catalog, legacy)
    held = withdrawals(history, read_json(HERE / "withheld.json"))
    anchors = {n for r in rows.values() for n in r["source_nodes"] if n.startswith("declaration:")}
    inventory = read_json(ROOT / "web/library/declarations.json")
    live = {"declaration:" + d["fullName"] for d in inventory["declarations"]}
    missing = sorted(anchors - live)
    candidates = [r for r in items.values() if r["disposition"] == "public_study_only"]
    summary = {
        "same_core_views": len(items) - len(candidates), "unassigned_candidates": len(candidates),
        "candidate_families": len({r["family"] for r in candidates}),
        "multiple_active_split_contacts": sum(len(r["active_split_contacts"]) > 1 for r in candidates),
        "withheld_public_test": len(held), "original_verdicts": dict(Counter(r["verdict"] for r in held.values())),
        "frozen_workbook_declaration_ids": len(anchors), "missing_live_ids": missing,
        "out_of_scope_proposal_files": outside, "new_admissions": 0, "pooling_authorized": False,
    }
    return {"schema_version": "qcb.workbook_reconciliation.v1", "summary": summary,
            "catalog_hash": catalog["catalog_hash"], "catalog_commit": OLD_COMMIT,
            "snapshot_id": catalog["snapshot_id"], "graph_digest": history["graph_reference"]["digest"],
            "live_inventory_digest": digest(inventory), "review_together": decisions["review_together"],
            "workbook": items, "withheld": held}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, help="compare with a separately exported catalog")
    parser.add_argument("--json", action="store_true", help="emit the full operator audit")
    args = parser.parse_args()
    report = audit(read_json(args.catalog) if args.catalog else None)
    print(json.dumps(report if args.json else report["summary"], indent=2, sort_keys=True, ensure_ascii=False))
