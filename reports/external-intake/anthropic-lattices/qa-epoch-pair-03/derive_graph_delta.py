"""Derive the exact QCB graph additions from the two previously verified subjects.

Use the same Python environment as the paired run. All positional paths may
be relative. The output is supplementary evidence, not a promotion or score.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys


def canonical(obj):
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for p in ("recorded", "live", "pair_results", "output"):
        cli.add_argument(p, type=Path)
    arg = cli.parse_args()
    a, b, evidence, output = (getattr(arg, n).resolve() for n in ("recorded", "live", "pair_results", "output"))
    require(not output.exists() and not any(output.is_relative_to(p) for p in (a, b, evidence)), "fresh independent output required")
    sys.path.insert(0, str(b))
    from website.scripts import qcb_epoch_pair as pair
    from website.scripts import qcb_contract_lanes as lanes

    pair_path = evidence / "pair.json"
    result = json.loads(pair_path.read_bytes())
    require(result["passed"] is True and result["recorded_edition"] == pair.EPOCH, "a completed pair is required")
    roots = {"recorded-lean433-v1": a, "live": b}
    receipts = {key: json.loads((evidence / key / "receipt.json").read_bytes()) for key in roots}

    def check_subjects():
        for key, root in roots.items():
            r = receipts[key]
            require(r["passed"] is True and r["source_inventory_sha256"] == lanes.inventory_digest(lanes.source_inventory(root))
                    and r["git_state_before"] == lanes.git_state(root), "not the exact observed pair subject: " + key)

    check_subjects()
    prior, current = pair.projection(a), pair.projection(b)
    crosswalk = result["actual_graph_crosswalk"]
    for label, snap in (("recorded", prior), ("live", current)):
        require(crosswalk[label] == {"snapshot": snap["snapshot_id"], **{k:len(snap[k]) for k in ("nodes","edges","hyperedges")}},
                "mismatched graph projection")
    def indexed(s, key):
        d = {x["id"]:x for x in s[key]}
        require(len(d) == len(s[key]), "duplicate " + key)
        return d
    pn, cn = indexed(prior, "nodes"), indexed(current, "nodes")
    ph, ch = indexed(prior, "hyperedges"), indexed(current, "hyperedges")
    require(pn.keys() <= cn.keys() and ph.keys() <= ch.keys(), "unexpected removal")
    no_line = lambda n: {k:v for k,v in n.items() if k != "line"}
    require(all(no_line(cn[i]) == no_line(v) for i,v in pn.items()), "changed old node content")
    require(all(ch[i] == v for i,v in ph.items()), "changed old hyperedge")
    pe, ce = (Counter(canonical(x) for x in s["edges"]) for s in (prior,current))
    require(not (pe - ce), "removed old edge")
    delta = {"added_nodes":[cn[i] for i in sorted(cn.keys()-pn.keys())],
             "added_edges":[json.loads(row) for row in sorted((ce-pe).elements())],
             "added_hyperedges":[ch[i] for i in sorted(ch.keys()-ph.keys())],
             "line_only_changes":[{"id":i,"old":pn[i].get("line"),"new":cn[i].get("line")} for i in sorted(pn) if cn[i] != pn[i]]}
    validation = {}
    for key, root in roots.items():
        p = evidence / key / "command-002.private.log"
        receipt = receipts[key]
        require(receipt["outcomes"][1]["private_log_sha256"] == digest(p)
                and receipt["outcomes"][1]["command"][-1] == "validate" and receipt["outcomes"][1]["exit_code"] == 0,
                "missing bound validation output")
        validation[key] = json.loads(p.read_bytes())
    require(validation["recorded-lean433-v1"] == validation["live"], "recorded and live qualification differ")
    check_subjects()
    record = {"schema":"qcb.graph-additions-in-paired-run.v1", "paired_receipt_raw_sha256":digest(pair_path),
              "subjects": {k:{"head":v["git_state_before"]["head"],"source_inventory_sha256":v["source_inventory_sha256"],
                              "raw_receipt_sha256":digest(evidence / k / "receipt.json")} for k,v in receipts.items()},
              "crosswalk":crosswalk, "same_recorded_qualification":validation["live"], "delta":delta,
              "delta_canonical_sha256":sha256(canonical(delta).encode("ascii")).hexdigest(),
              "canonicalization":"JSON sorted keys, no whitespace, ASCII escapes; nodes and AND sorted by id; full edge records sorted by canonical serialization with repetition; include line-only changes.",
              "boundary":"Actual graph associations and previously qualified benchmark only; no new QA item, model result, supplier certificate or paper-level cost."}
    with output.open("x", encoding="utf-8", newline="\n") as fp:
        json.dump(record, fp, indent=2, ensure_ascii=True, allow_nan=False)
        fp.write("\n")
    print(canonical({"delta_sha256":record["delta_canonical_sha256"], "file_sha256":digest(output),
                      "counts":{k:len(v) for k,v in delta.items()}}))


if __name__ == "__main__":
    main()
