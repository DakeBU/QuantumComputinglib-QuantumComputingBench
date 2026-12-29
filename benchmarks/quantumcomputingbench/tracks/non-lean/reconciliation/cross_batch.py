"""Read-only public transfer audit. Output contains solution hints for maintainers."""
import argparse
from collections import Counter, defaultdict
import json
import os
import subprocess
import sys

import reconcile as workbook
from reconcile import BENCH, HERE, PENDING, ROOT, digest, read_json, require

sys.path.insert(0, str(BENCH / "tracks/structured-graph"))
import pilot

REVIEW = "74d35b2dfc7a273736fe69c9cf57778fe2883774ca55ae4ef3544da5541c3d79"
RESERVATION = HERE.parent / "packages/3703ef46-1a1d-47ab-a991-dc9d94a0f386/evidence/pr114-comparison.json"
FIELDS = ("core_id", "family", "split", "contract_hash", "item_digest")


def check_reviews(intake, links, review):
    require(digest(review) == REVIEW and review["human_approval"] is False
            and digest(intake) == review["intake_digest"], "review or intake changed")
    require(review["groups"].keys() == links.keys(), "incomplete comparison groups")
    for key, group in links.items():
        check = review["groups"][key]
        require(check["verdict"] == "accept" and check["author"] != check["reviewer"]
                and check["checked"] == len(group) and not check["findings"]
                and check["transfer_digest"] == digest(group), "unreviewed comparisons in " + key)


def outside_scope(inboxes, discovered, strict):
    extras = []
    for track, expected in inboxes.items():
        missing = expected.keys() - discovered[track]
        require(not missing, f"missing reviewed {track} proposals: {sorted(missing)}")
        extras.extend(f"{track}/{uid}" for uid in sorted(discovered[track] - expected.keys()))
    require(not strict or not extras, "outside reviewed intake: " + ", ".join(extras))
    return extras


def verify_inline(row, nodes, snapshot):
    contract = row["proposed_contract"]
    payload = {k: row[k] for k in ("proposed_contract", "reference", "step_nodes")}
    require(digest(payload) == row["item_digest"] and digest(contract) == row["contract_hash"]
            and row["core_id"] == "candidate:" + row["proposal_id"]
            and row["snapshot_id"] == contract["graph_version"] == snapshot
            and all(contract[k] == row[k] for k in ("family", "split"))
            and set(contract["target_nodes"] + contract["supporting_nodes"]) == set(row["source_nodes"])
            and set(row["source_nodes"]) <= nodes, "inconsistent inline packet: " + row["slot"])
    manifest = read_json(HERE.parent / "packages" / row["package_id"] / "manifest.json")
    require(manifest["packets"][row["slot"]] == {"id": row["proposal_id"], "digest": digest(row)},
            "wrong inline manifest binding")


def inventory(history, intake, strict):
    catalog = history["catalog"]
    require(all(intake[k] == catalog[k] for k in ("snapshot_id", "catalog_hash"))
            and intake["graph_digest"] == history["graph_reference"]["digest"]
            and intake["workbook_decisions"] == digest(read_json(HERE / "decisions.json"))
            and intake["withheld"] == digest(read_json(HERE / "withheld.json")), "historical input changed")
    graph = workbook.frozen(history, history["graph_reference"]["source"])
    nodes = {n["id"] for n in graph["nodes"]}
    inboxes = intake["inboxes"]
    dirs = {t: BENCH / "tracks" / t / "proposals" for t in inboxes}
    discovered = {t: {p.stem for p in d.glob("*.json")} for t, d in dirs.items()}
    extras = outside_scope(inboxes, discovered, strict)
    original, _ = workbook.workbook(history)
    active = {c["core_id"]: c for c in catalog["cores"]}
    index = {key.removeprefix("qcb-core-"): dict(role="core", **{k: r[k] for k in FIELDS})
             for key, r in active.items()}
    rows = []
    for track in ("lean", "non-lean"):
        for uid, expected in inboxes[track].items():
            row = read_json(dirs[track] / (uid + ".json"))
            require(digest(row) == expected and row["proposal_id"] == uid and row["track"] == track
                    and set(row["source_nodes"]) <= nodes, "reviewed proposal changed: " + uid)
            rows.append(row)
            if track == "lean":
                name = "lean/" + row["core_id"].removeprefix("qcb-core-")
                require(row["canonical_formal_admission"] is False and row["new_mathematical_cores"] == 0
                        and row["admission"] == "candidate_not_counted", "Lean status changed")
            else:
                name = row["package_id"][:8] + "/" + row["slot"]
                if "payload_path" in row:
                    require(original[row["slot"]] == row, "wrong workbook binding")
                else:
                    verify_inline(row, nodes, catalog["snapshot_id"])
            require(name not in index, "ambiguous handle: " + name)
            entry = {k: row[k] for k in FIELDS}
            if row["core_id"] in active:
                parent = active[row["core_id"]]
                require((parent["item_digest"] == row["item_digest"]) == (track == "lean"),
                        "view content role changed")
                entry.update(role=track + "_view", parent_item_digest=parent["item_digest"])
            else:
                require(track == "non-lean" and row["core_id"] == "candidate:" + uid, "invalid candidate")
                entry.update(role="candidate")
            index[name] = dict(entry, proposal_id=uid)
    workbook.validate_proposals(catalog, rows)

    # These public calibrations have their own reviewed schema and do not enter the inbox.
    groups, diagnostics = pilot.load()
    require({u: digest(r) for u, r in diagnostics.items()} == inboxes["structured-graph"]
            and not set(diagnostics).intersection(r["proposal_id"] for r in rows), "graph inventory mismatch")
    for uid, row in diagnostics.items():
        name = "graph/" + row["slot"]
        require(name not in index, "duplicate graph slot")
        index[name] = dict(role="diagnostic", proposal_id=uid, related_core=groups[row["pair"]]["related_core"],
                           **{k: row[k] for k in FIELDS if k != "item_digest"})
    return index, extras, digest(graph)


def check_predecessor(record, old):
    require(record["supersedes_item_digest"] == old["item_digest"]
            and record.get("supersedes_contract_hash", old["contract_hash"]) == old["contract_hash"],
            "wrong predecessor: " + record["core_id"])


def repair_routes(held, intake, verify_reserved):
    routes = {}
    for package, expected in intake["repairs"].items():
        manifest = read_json(HERE.parent / "packages" / package / "manifest.json")
        require(digest(manifest) == expected, "repair manifest changed")
        for case in manifest["cases"].values():
            key = case["core_id"]
            old = held[key]
            draft = read_json(BENCH / case["repair"])
            review = read_json(BENCH / case["review"])
            check_predecessor(draft, old)
            require(key not in routes and draft["core_id"] == review["core_id"] == key
                    and case["predecessor_item_digest"] == review["original_item_digest"] == old["item_digest"]
                    and case["prior_withdrawal"]["finding_digest"] == old["finding_digest"]
                    and draft["supersedes_contract_hash"] == review["original_contract_hash"] == old["contract_hash"]
                    and digest(draft) == case["proposal_digest"] == review["repair_record_digest"]
                    and digest(review) == case["review_digest"] and review["human_approval"] is False,
                    "invalid repair or review: " + key)
            routes[key] = dict(route="local_proposal", repair=case["repair"], review_record=case["review"],
                               successor_contract_hash=review["successor_contract_hash"])
    reservation = read_json(RESERVATION)
    require(digest(reservation) == intake["reserved"] and reservation["pr"] == 114, "PR evidence changed")
    for change in reservation["changed_files"]:
        path = change["path"]
        if not path.startswith(workbook.B + "shared/repairs/"):
            continue
        filename = path.rsplit("/", 1)[-1]
        key = "qcb-core-" + "-".join(filename.split("-")[:2])
        require(key in held and key not in routes, "duplicate or unknown reservation: " + key)
        head = reservation["head"]
        if verify_reserved:
            spec = head + ":" + path
            env = {**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": ""}
            blob = subprocess.check_output(["git", "rev-parse", spec], cwd=ROOT, env=env, text=True).strip()
            record = json.loads(subprocess.check_output(["git", "show", spec], cwd=ROOT, env=env))
            require(blob == change["sha"] and record["core_id"] == key, "wrong reserved repair")
            check_predecessor(record, held[key])
        routes[key] = dict(route="reserved_pr114", head=head, blob=change["sha"], repair=path,
                           verified_from_git=verify_reserved)
    require(routes.keys() == held.keys(), "missing withdrawal route")
    return {key: {**held[key], **route} for key, route in sorted(routes.items())}


def group_candidates(index):
    families = defaultdict(list)
    for name, row in sorted(index.items()):
        if row["role"] == "candidate":
            families[row["family"]].append(name)
    for family, members in families.items():
        require(len({index[m]["split"] for m in members}) == 1, "mixed family splits: " + family)
    return dict(families)


def compare(index, groups):
    seen = set()
    touched = set()
    contacts = []
    for group, links in sorted(groups.items()):
        for link in links:
            left, right = link["source"], link["target"]
            require(left != right and left in index and right in index and (left, right) not in seen,
                    "unknown, self or duplicate comparison")
            seen.add((left, right))
            touched.update((left, right))
            require(link["kind"] in {"supplies", "specializes", "context"}
                    and link["material"] in {"prompt", "solution"}
                    and link["transfer"].strip() and link["residual"].strip(), "bad transfer")
            a, b = index[left]["split"], index[right]["split"]
            if link["kind"] == "context":
                action = "context_only"
            elif PENDING in (a, b):
                action = "review_before_assignment"
            elif a != b:
                action = "cross_split_review"
            else:
                action = "within_split_review"
            contacts.append(dict(link, source_split=a, target_split=b, action=action, group=group))
    required = {n for n, r in index.items() if r["role"] in {"candidate", "diagnostic"}}
    require(required <= touched, "unexamined items: " + str(sorted(required - touched)))
    return contacts


def run(strict=False, verify_reserved=False):
    intake = read_json(HERE / "intake.json")
    links = read_json(HERE / "transfers.json")
    review = read_json(HERE / "reviews.json")
    check_reviews(intake, links, review)
    history = workbook.load_history()
    index, extras, snapshot_digest = inventory(history, intake, strict)
    original = workbook.audit(history["catalog"])
    routes = repair_routes(original["withheld"], intake, verify_reserved)
    slots = {}
    for slot, record in original["workbook"].items():
        package = record["payload_path"].split("/packages/")[1].split("/")[0]
        name = slots[slot] = package[:8] + "/" + slot
        require(index[name]["item_digest"] == record["item_digest"], "wrong workbook slot")
        index[name]["workbook_review"] = record
    for name in slots.values():
        related = index[name]["workbook_review"].get("related_slots", [])
        index[name]["related_handles"] = [slots[s] for s in related]
    prior_groups = [[slots[s] for s in group] for group in original["review_together"]]
    families = group_candidates(index)
    contacts = compare(index, links)
    summary = {
        "roles": dict(Counter(r["role"] for r in index.values())),
        "candidate_families": len(families),
        "candidate_splits": dict(Counter(r["split"] for r in index.values() if r["role"] == "candidate")),
        "contacts": len(contacts),
        "actions": dict(Counter(c["action"] for c in contacts)),
        "source_material": dict(Counter(c["material"] for c in contacts)),
        "withheld": dict(Counter(r["route"] for r in routes.values())),
        "reserved_blobs_verified": verify_reserved,
        "outside_review": extras, "new_admissions": 0, "pooling_authorized": False,
    }
    return dict(schema_version="qcb.cross_batch.v1", summary=summary, intake_commit=intake["commit"],
                catalog_hash=intake["catalog_hash"], snapshot_id=intake["snapshot_id"],
                graph_node_digest=intake["graph_digest"], graph_snapshot_digest=snapshot_digest,
                graph_source_commit=history["catalog"]["graph_source_commit"], index=index, families=families,
                workbook_groups=prior_groups, comparisons=contacts, withdrawals=routes)


def focus(report, name):
    index = report["index"]
    by_uuid = {r["proposal_id"]: key for key, r in index.items() if "proposal_id" in r}
    name = by_uuid.get(name, name)
    require(name in index, "use a qualified handle, short public core ID or complete proposal UUID")
    row = index[name]
    relatives = [n for n, r in index.items() if r["family"] == row["family"] and n != name]
    prior = [g for g in report["workbook_groups"] if name in g]
    contacts = [c for c in report["comparisons"] if name in (c["source"], c["target"])]
    return dict(handle=name, item=row, same_family=sorted(relatives), workbook_groups=prior,
                direct_comparisons=contacts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-complete", action="store_true", help="fail on new inbox files")
    parser.add_argument("--verify-reserved", action="store_true", help="check PR 114 blobs in local Git")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--json", action="store_true", help="print full report")
    mode.add_argument("--focus", help="show a single item and its direct contacts")
    args = parser.parse_args()
    result = run(args.require_complete, args.verify_reserved)
    if args.focus is not None:
        result = focus(result, args.focus)
    elif not args.json:
        result = result["summary"]
    print(json.dumps(result, sort_keys=True, ensure_ascii=False, indent=2))
