"""Build read-only, maintainer-only review groups for pending public proposals."""
import argparse
from collections import Counter, defaultdict
import json
import sys

from reconcile import HERE, PENDING, PROPOSALS, digest, read_json, require

PACKAGES = HERE.parent / "packages"
PARITY = "201275fe-1f65-490d-8c07-370bf6ec0e13"
sys.path.insert(0, str(PACKAGES / PARITY))
from exposure import audit
from packet_audit import read

# Same reviewed intake, with or without inspecting the reserved Git objects.
PARENT = {
    False: "035ce1778c6904c84bc1b8e4dc21cc1431769992207bf006218abe173924de3b",
    True: "b641f86695875119f8f7d6b7e0d1c5e1c8e7fd0846ff8c6d66862e1dc60dc83a",
}
MANIFESTS = {
    "9e7be1b2": "87871e15cbf56fe288fb3aff1ca175657d97d0f4b778ded5f502b63a672dc2d9",
    "1b8f4a7e": "9ad733f2ccca0f59162017a8bcbdcf22be177ed1acc0b9cf5c58dec1707dacf7",
    "39fa70e1": "dd327fd3ab479efda641c0a95887f1240f05ccddc5e7e83810b20375ac2f7efb",
    "201275fe": "18e04fe5985f682b2d0a092b8bad2751505c1f136e077becd9347271c4a6c1df",
}
BEFORE = "review_before_assignment"


def partition(report):
    """Preserve the original workbook units, then keep every other family intact."""
    index = report["index"]
    pending = {name for name, row in index.items()
               if row["role"] == "candidate" and row["split"] == PENDING}
    workbook = {name for name in pending if "workbook_review" in index[name]}
    groups = [sorted(g) for g in report["workbook_groups"]]
    require(Counter(n for g in groups for n in g) == Counter(workbook)
            and all(groups), "incomplete or duplicate workbook membership")
    others = defaultdict(list)
    for name in pending - workbook:
        others[index[name]["family"]].append(name)
    groups.extend(sorted(names) for names in others.values())
    owners = {}
    for group in groups:
        for name in group:
            family = index[name]["family"]
            require(owners.setdefault(family, group) == group, "family split across review groups")
    return sorted(groups)


def route(report):
    """Each before-assignment comparison has one owner, even across two units."""
    index = report["index"]
    units = [dict(members=group, owned=[], outbound=[], context=[])
             for group in partition(report)]
    home = {name: unit for unit in units for name in unit["members"]}
    labels = {name: set() for name in home}
    seen = set()
    for link in report["comparisons"]:
        a, b = pair = (link["source"], link["target"])
        require(a != b and pair not in seen and a in index and b in index,
                "invalid or duplicate direction")
        seen.add(pair)
        if link["action"] == "context_only":
            for unit in units:
                if a in unit["members"] or b in unit["members"]:
                    unit["context"].append(pair)
            continue
        if a not in home and b not in home:
            require(link["action"] != BEFORE, "owner missing")
            continue
        require(link["action"] == BEFORE, "wrong pending disposition")
        owner = home[b] if b in home else home[a]
        owner["owned"].append(pair)
        if a in home and home[a] is not owner:
            home[a]["outbound"].append(pair)
        if a not in home:
            labels[b].add(index[a]["split"])
        if b not in home:
            labels[a].add(index[b]["split"])
    for unit in units:
        for field in ("owned", "outbound", "context"):
            unit[field].sort()
        unit["direct_split_contacts"] = {k: sorted(labels[k]) for k in unit["members"]}
        unit["mixed_direct"] = [k for k in unit["members"] if len(labels[k]) > 1]
    return units


def family_context(members, index, proposal_names):
    """Verify the later packets and keep whole-package neighbors separate."""
    prefix = members[0].split("/")[0]
    uid = index[members[0]]["proposal_id"]
    package = read_json(HERE.parent / "proposals" / (uid+".json"))["package_id"]
    manifest, rows, _ = read(PACKAGES / package, MANIFESTS[prefix])
    require(sorted(prefix+"/"+slot for slot in rows) == members
            and all(row["proposal_id"] == index[prefix+"/"+slot]["proposal_id"]
                    for slot, row in rows.items()), "wrong family packet")
    cores = {}
    for cid, evidence in manifest["core_neighbors"].items():
        name = cid.removeprefix("qcb-core-")
        require(index[name]["role"] == "core" and index[name]["core_id"] == cid
                and evidence.items() <= index[name].items(), "wrong active neighbor")
        cores[name] = dict(evidence, core_id=cid)
    neighbors = {}
    for uid, evidence in manifest["proposal_neighbors"].items():
        name = proposal_names[uid]
        require(index[name]["role"] == "candidate" and all(
            index[name][k] == evidence[k] for k in ("family", "split", "item_digest")),
            "wrong proposal neighbor")
        neighbors[name] = dict(evidence, proposal_id=uid)
    return dict(package=package, manifest_digest=MANIFESTS[prefix], cores=cores, proposals=neighbors)


def question(name, index):
    """Recover the exact prompt and the two locations a reviewer needs."""
    item = index[name]
    filename = item["proposal_id"] + ".json"
    row = read_json(HERE.parent / "proposals" / filename)
    contract = row["proposed_contract"]
    require(row["proposal_id"] == item["proposal_id"] and row["split"] == PENDING
            and digest(contract) == item["contract_hash"] and row["item_digest"] == item["item_digest"]
            and row["package_id"][:8]+"/"+row["slot"] == name, "pending question changed")
    packet = item.get("workbook_review", {}).get("payload_path", PROPOSALS+filename)
    return dict(proposal=PROPOSALS+filename, reference=packet,
                prompt={key: contract[key] for key in ("question", "assumptions", "conventions")})


def build(verify_reserved=False):
    report = audit(strict=True, verify_reserved=verify_reserved)
    parent = digest(report)
    require(parent == PARENT[verify_reserved], "public review changed, recheck the group plan")
    index = report["index"]
    names = {v["proposal_id"]: name for name, v in index.items() if v["role"] == "candidate"}
    units = route(report)
    for unit in units:
        members = unit["members"]
        unit["questions"] = {name: question(name, index) for name in members}
        unit["mixed_workbook"] = [name for name in members
                                  if len(index[name].get("workbook_review", {})
                                         .get("active_split_contacts", [])) > 1]
        if "workbook_review" not in index[members[0]]:
            unit["family_comparators"] = family_context(members, index, names)
    owners = {pair: u["members"][0] for u in units for pair in u["owned"]}
    links = []
    for row in report["comparisons"]:
        owner = owners.get((row["source"], row["target"]))
        links.append(dict(row, owner=owner))
    return dict(schema_version="qcb.pending_review_units.v1", parent_digest=parent,
                catalog_hash=report["catalog_hash"], snapshot_id=report["snapshot_id"],
                reserved_blobs_verified=verify_reserved, new_admissions=0, pooling_authorized=False,
                units=units, index=index, comparisons=links, withdrawals=report["withdrawals"])


def focus(plan, handle):
    """Resolve either end of each comparison without including unrelated items."""
    unit = next((u for u in plan["units"] if handle in u["members"]), None)
    require(unit is not None, "expected full pending handle, including package prefix")
    members = set(unit["members"])
    links = [r for r in plan["comparisons"] if {r["source"], r["target"]} & members]
    touched = {r[k] for r in links for k in ("source", "target")} | members
    touched.update(r["owner"] for r in links if r["owner"] is not None)
    for key in ("cores", "proposals"):
        touched.update(unit.get("family_comparators", {}).get(key, {}))
    held = {}
    for name in members:
        item = plan["index"][name]
        touched.update(item.get("related_handles", []))
        for cid, ref in item.get("workbook_review", {}).get("comparisons", {}).items():
            if ref["withheld"]:
                held[cid] = plan["withdrawals"][cid]
            else:
                touched.add(cid.removeprefix("qcb-core-"))
    return dict(plan, units=[unit], comparisons=links, withdrawals=held,
                index={name: plan["index"][name] for name in sorted(touched)})


def summary(plan):
    units = []
    for u in plan["units"]:
        units.append(dict(members=u["members"], mixed_direct=u["mixed_direct"],
                          mixed_workbook=u["mixed_workbook"],
                          owned=len(u["owned"]), outbound=len(u["outbound"])))
    return dict(parent_digest=plan["parent_digest"], units=units,
                pending=sum(len(u["members"]) for u in units),
                actions=dict(Counter(c["action"] for c in plan["comparisons"])),
                reserved_blobs_verified=plan["reserved_blobs_verified"],
                new_admissions=plan["new_admissions"], pooling_authorized=plan["pooling_authorized"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-reserved", action="store_true")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true")
    output.add_argument("--focus", metavar="PACKAGE8/SLOT")
    args = parser.parse_args()
    plan = build(args.verify_reserved)
    if args.focus is not None:
        plan = focus(plan, args.focus)
    elif not args.json:
        plan = summary(plan)
    print(json.dumps(plan, ensure_ascii=False, indent=2, sort_keys=True))
