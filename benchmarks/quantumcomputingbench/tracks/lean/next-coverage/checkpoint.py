"""Maintainer audit for the five existing LA cores identified at the end of v7."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[2]
ROOT = BENCH.parents[1]
sys.path.insert(0, str(BENCH / "src"))
from qcb_core import digest, read_json
from qcb_current_admission import load_current_admission
from qcb_curriculum import core_contract

VERSION = "qcb-current-lean433-v1"
FOCUS = tuple(f"qcb-core-la-{i:03d}" for i in (8, 9, 10, 15, 16))
REVIEWED = "3a5d1b8bbd2e084bd524945cca37eef0bb2b7ae8373252dcceea1d2ee748f84b"
LEAN = BENCH / "tracks/lean"
ACROSS = "coherent_control_global_relative_phase"
SPECTATOR = "b0b720f7-bb6f-465b-a378-1475a53fb236"


def require(condition, label):
    if not condition:
        raise ValueError(label)


def index(rows, key):
    result = {row[key]: row for row in rows}
    require(len(result) == len(rows), "duplicate " + key)
    return result


def header(text, name):
    """Only for the reviewed simple declaration syntax in four pinned files."""
    start = re.compile(r"^(?:@\[simp\] )?(?:theorem|def) " + re.escape(name) + r"\b", re.M)
    hits = list(start.finditer(text))
    require(len(hits) == 1, "missing or ambiguous declaration " + name)
    pos = hits[0].start()
    end = text.find(" :=", pos)
    require(end > pos and "\n\n" not in text[pos:end], "unrecognized boundary " + name)
    return text.count("\n", 0, pos)+1, text[pos:end]


def git_text(revision, path):
    require(re.fullmatch(r"[0-9a-f]{40}", revision), "revision")
    return subprocess.check_output(["git", "show", revision+":"+path],
                                   cwd=ROOT).decode("utf-8").replace("\r\n", "\n")


def sources(names, graph, historical, runtime):
    files, bindings, cache = {}, {}, {}
    for key in sorted(names):
        node = graph[key]
        path = node["source"]
        name = node["label"]
        require(re.fullmatch(r"QuantumBlockEncoding/[A-Za-z]+\.lean", path)
                and key == "declaration:"+path[:-5].replace("/", ".")+"."+name
                and node["id"] == key and node["inventory_status"] == "Compiled"
                and not node["open_obligation"], "graph binding " + key)
        if path not in cache:
            old, now = git_text(historical, path), (ROOT/path).read_text(encoding="utf-8")
            require(now == git_text(runtime, path), "runtime source drift " + path)
            cache[path] = old, now
            files[path] = dict(historical_sha256_lf=sha256(old.encode()).hexdigest(),
                               runtime_sha256_lf=sha256(now.encode()).hexdigest())
        old, now = cache[path]
        i, a = header(old, name)
        j, b = header(now, name)
        require(node["line"] == i and a == b, "recheck declaration header " + key)
        bindings[key] = dict(source=path, graph_line=i, checkout_line=j,
                             header_sha256=sha256(a.encode()).hexdigest(),
                             recorded_status=node["status"])
    return dict(files=files, declarations=bindings)


def public_inputs():
    proposals = {}
    for track in ("lean", "non-lean"):
        rows = []
        for path in sorted((BENCH/"tracks"/track/"proposals").glob("*.json")):
            row = read_json(path)
            require(path.stem == row["proposal_id"], "proposal path")
            rows.append(row)
        proposals[track] = index(rows, "proposal_id")
    seals = {v: read_json(LEAN/f"assessment-{v}/seal.json")["probe_index"] for v in ("v2", "v3")}
    learning = read_json(LEAN/"learning-validity/v1/cohort.json")["probes"]
    seals["learning-v1"] = [{k: row[k] for k in ("probe_id", "pair_id", "cluster_id",
                                                "parent_core_ids", "source_nodes")}
                            for row in learning]
    companions = {}
    for fixture, key in (("linear-circuit-v1", "la006_unused"), ("v1", "sp009_isometry")):
        cases = read_json(LEAN/f"fixtures/graph-course-{fixture}.json")["cases"]
        case, = (row for row in cases if key in row["references"])
        companions[key] = dict(view=case["view_id"], reference_digest=digest(case["references"][key]))
    manifest = BENCH / "manifests/nl-v12"
    duplicate = "qcb-core-be-005"
    registry = index(read_json(manifest/"core-registry.json")["new_cores"], "core_id")
    queue = index(read_json(manifest/"review-queue.json")["items"], "core_id")
    return dict(proposals=proposals, public_indexes=seals, companions=companions,
                v7=read_json(LEAN/"curriculum/course-v7.json"),
                sparse_group=read_json(LEAN/"assessment-sparse-v1/seal.json")["source_group"],
                sparse_exclusions=read_json(LEAN/"assessment-sparse-v1/training-profile.json")[
                    "excluded_core_ids"],
                duplicate=registry[duplicate], queue=queue[duplicate],
                transfers=read_json(BENCH/"tracks/non-lean/reconciliation/transfers.json"))


def nodes(row):
    return set(row["target_nodes"]+row["supporting_nodes"])


def match(cid, row, active, withheld, items, course, public):
    """Keep exact matches separate from judgment calls about public mechanisms."""
    keys = nodes(row)
    comparisons = []
    for status, others in (("active", active), ("withheld", withheld)):
        for oid, other in sorted(others.items()):
            if cid == oid:
                continue
            common = sorted(keys & nodes(other))
            group = status == "active" and items[oid]["split_group"] == items[cid]["split_group"]
            if common or group or other["family"] == row["family"]:
                comparisons.append(dict(core_id=oid, status=status, split=other["split"],
                                        same_split_group=group, shared_nodes=common,
                                        v7=course[oid]["view_id"] if oid in course else None))
    proposals = []
    for track, inbox in sorted(public["proposals"].items()):
        for pid, other in sorted(inbox.items()):
            common = sorted(keys & set(other["source_nodes"]))
            related = cid == FOCUS[4] and pid == SPECTATOR
            if common or other["core_id"] == cid or other["family"] == row["family"] or related:
                proposals.append(dict(track=track, proposal_id=pid, core_id=other["core_id"],
                                      same_core=other["core_id"] == cid, mechanism_match=related,
                                      split=other["split"], shared_nodes=common))
    probes = []
    for version, records in sorted(public["public_indexes"].items()):
        for probe in records:
            common = sorted(keys & set(probe["source_nodes"]))
            # The sign-under-control connection is a curated *mechanism* match.
            related = cid == FOCUS[4] and probe["cluster_id"] == ACROSS
            if common or cid in probe["parent_core_ids"] or related:
                probes.append(dict(version=version, pair_id=probe["pair_id"],
                                   probe_id=probe["probe_id"], parents=probe["parent_core_ids"],
                                   cluster=probe["cluster_id"], shared_nodes=common,
                                   mechanism_match=related))
    handles = [{k: t[k] for k in ("source", "material", "kind")}
               for group in public["transfers"].values() for t in group
               if t["target"] == cid.removeprefix("qcb-core-")]
    return dict(comparisons=comparisons, proposals=proposals,
                public_metadata=probes, transfer_sources=handles,
                sparse_profile_exclusion=cid in public["sparse_exclusions"])


def build(provider, public):
    catalog, items, graph = provider.catalog()
    plan, _, _ = provider.course_reader()
    identity = provider.identity
    active = index(catalog["cores"], "core_id")
    withheld = index(catalog["withheld_cores"], "core_id")
    course = index(plan["entries"], "core_id")
    require(catalog["catalog_hash"] == identity["source_catalog_hash"] == plan["catalog_hash"]
            and catalog["snapshot_id"] == plan["snapshot_id"], "registry or course mismatch")
    require(set(items) == set(active) and not active.keys() & withheld.keys(), "active set")
    # Runtime task hashes bind different Lean inputs. Pin both plans and
    # verify all remaining fields independently of the hash transition.
    old = public["v7"]
    updated = [{**e, "task_hash": course[e["core_id"]]["task_hash"]} for e in old["entries"]]
    require(dict(old, entries=updated) == plan, "course changed beyond runtime task hashes")
    rekeyed = sum(x["task_hash"] != y["task_hash"] for x, y in zip(old["entries"], updated))
    require(set(FOCUS).isdisjoint(course), "already in course")
    for binding in public["companions"].values():
        require(binding["view"] in {v["view_id"] for v in course.values()}, "companion mismatch")
    for cid, entry in course.items():
        require(all(entry[k] == active[cid][k] for k in ("contract_hash", "family", "split")),
                "v7 identity " + cid)
    duplicate, queue = public["duplicate"], public["queue"]
    require(duplicate["reviewed_core_status"] == "duplicate"
            and duplicate["reviewer_aliases"] == [FOCUS[0]]
            and duplicate["core_id"] == queue["core_id"] == "qcb-core-be-005"
            and duplicate["core_id"] not in active | withheld
            and any(r["verdict"] == "reject" for r in queue["latest_reviews"]), "BE005 status")
    selected = {}
    for cid in FOCUS:
        row, item = active[cid], items[cid]
        require(digest(core_contract(item)) == row["contract_hash"]
                and digest(item) == row["item_digest"] and item["id"] == row["item_id"]
                and all(row[k] == item[k] for k in ("core_id", "family", "split",
                                                     "target_nodes", "supporting_nodes")),
                "item contract " + cid)
        selected[cid] = {k: row[k] for k in ("contract_hash", "item_digest", "item_id", "family",
                                              "split", "target_nodes", "supporting_nodes")}
        selected[cid].update(split_group=item["split_group"], skills=item["skills"],
                             **match(cid, row, active, withheld, items, course, public))
    selected[FOCUS[0]]["duplicate_exposure"] = dict(
        core_id=duplicate["core_id"], reviewed_status=duplicate["reviewed_core_status"],
        queue_status=queue["status"], verdicts=[r["verdict"] for r in queue["latest_reviews"]])
    names = set.union(*(nodes(row) for row in selected.values()))
    source = sources(names, graph, catalog["graph_source_commit"], identity["runtime_revision"])
    declarations = source["declarations"]
    return dict(schema="qcb.course_next_coverage.v1", catalog=catalog["catalog_hash"],
                snapshot=catalog["snapshot_id"], graph_revision=catalog["graph_source_commit"],
                runtime=identity["runtime_revision"], qualification=identity["qualification_digest"],
                course_digest=digest(plan), historical_course_digest=digest(old), intake_digest=digest(public),
                review_digest=sha256((HERE/"REVIEW.md").read_text(encoding="utf-8").encode()).hexdigest(),
                counts=dict(active=len(active), withheld=len(withheld), course=len(course), changed_task_hashes=rekeyed,
                            proposals={k: len(v) for k, v in public["proposals"].items()},
                            selected=len(selected), splits=dict(Counter(r["split"] for r in selected.values())),
                            split_groups=len({r["split_group"] for r in selected.values()}),
                            declarations=len(declarations),
                            moved_lines=sum(r["graph_line"] != r["checkout_line"]
                                            for r in declarations.values())),
                focus=selected, sources=source, prior_obligations=public["companions"],
                sparse_source_group=public["sparse_group"], admissions_added=0,
                lean_run=False, model_run=False, private_assessment_access=False)


def check(report):
    require(digest(report) == REVIEWED, "checkpoint changed, repeat source and exposure review")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--json", action="store_true", help="print all maintainer evidence")
    mode.add_argument("--focus", choices=FOCUS, help="print one core's exposure and bindings")
    args = parser.parse_args()
    evidence = build(load_current_admission(VERSION), public_inputs())
    check(evidence)
    result = evidence if args.json else dict(digest=digest(evidence), counts=evidence["counts"])
    if args.focus:
        row = evidence["focus"][args.focus]
        result = {**row, "core_id": args.focus,
                  "bindings": {key: evidence["sources"]["declarations"][key] for key in sorted(nodes(row))}}
    print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
