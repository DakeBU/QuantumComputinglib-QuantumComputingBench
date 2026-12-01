"""Independent read-only OLD/CURRENT source association observations, no admission."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

OLD = "b5373332e9cdc8e1b4cfe997ccd8966d95fcaed5"
CURRENT = "32a5cc29db08839cd2429e0d60ad3a386c4223d7"
EXPECTED = "8364f8546a7d3caf7fc493c7be459301c095eeb556d865b2112afde2c0326f43"


def sha(raw): return hashlib.sha256(raw).hexdigest()
def lf(raw): return raw.replace(b"\r\n", b"\n")
def digest(obj): return sha(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--preparation", required=True)
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--show-context")
    ap.add_argument("--section")
    args = ap.parse_args()
    root = args.repo.resolve()
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0")
    cache = {}
    def blob(commit, path):
        key = commit + ":" + path
        if key not in cache:
            cache[key] = subprocess.check_output(["git", "show", key], cwd=root, env=env)
        return cache[key]
    def pointer(obj, path):
        for part in path.split("/")[1:]:
            part = part.replace("~1", "/").replace("~0", "~")
            obj = obj[int(part)] if isinstance(obj, list) else obj[part]
        return obj
    prep_raw = (root / args.preparation).read_bytes()
    p = json.loads(prep_raw)
    assert p["runtime_association_digest"] == EXPECTED
    specs = sorted({OLD + ":" + path for path in p["protected_artifacts"]} |
                   {OLD + ":" + row["artifact"] for row in p["operative_bindings"]["use_sites"]} |
                   {commit + ":" + row["path"] for row in p["source_pairs"] for commit in (OLD, CURRENT)} |
                   {OLD + ":benchmarks/quantumcomputingbench/tracks/lean/views/native-v1.json"})
    batch_raw = subprocess.check_output(["git", "cat-file", "--batch"], cwd=root, env=env,
                                        input=("\n".join(specs) + "\n").encode())
    offset = 0
    for key in specs:
        end = batch_raw.index(b"\n", offset)
        header = batch_raw[offset:end].split()
        assert len(header) == 3 and header[1] == b"blob", (key, header)
        size = int(header[2]); offset = end + 1
        cache[key] = batch_raw[offset:offset+size]; offset += size
        assert batch_raw[offset:offset+1] == b"\n"; offset += 1
    assert offset == len(batch_raw)
    pairs = {}
    for pair in p["source_pairs"]:
        path = pair["path"]
        old, new = blob(OLD, path), blob(CURRENT, path)
        assert sha(lf(old)) == pair["old_sha256_lf"], path
        assert sha(lf(new)) == pair["current_sha256_lf"], path
        assert lf((root / path).read_bytes()) == lf(new), path
        assert pair["old_commit"] == OLD
        pairs[path] = dict(pair, old_raw_sha256=sha(old), current_raw_sha256=sha(new))
    assert len(pairs) == 58
    uses = []
    groups = defaultdict(list)
    artifacts = {}
    context_display = defaultdict(list)
    for row in p["operative_bindings"]["use_sites"]:
        path, source = row["artifact"], row["source"]
        raw = (root / path).read_bytes()
        old = blob(OLD, path)
        assert lf(old) == lf(raw), path
        obj = json.loads(raw)
        actual = pointer(obj, row["pointer"])
        assert actual.get("path", actual.get("file")) == source and actual.get("sha256_lf") == row["expected_sha256_lf"], (row, actual)
        pair = pairs[source]
        assert (row["expected_sha256_lf"], row["current_sha256_lf"], row["pair_id"]) == (
            pair["old_sha256_lf"], pair["current_sha256_lf"], pair["pair_id"])
        context_pointer = row["pointer"].rsplit("/", 2)[0]
        context = pointer(obj, context_pointer) if context_pointer else obj
        label = {k: context[k] for k in ("core_id", "key", "id", "anonymous_id", "verdict", "question_contract_hash", "formal_context_digest", "item_digest", "raw_record_digest") if k in context}
        if not label:
            label = {k: obj[k] for k in ("schema_version", "core_id", "key", "id", "verdict") if k in obj}
        observed = dict(row, artifact_raw_sha256=sha(raw), artifact_lf_sha256=sha(lf(raw)),
                        old_artifact_lf_equal=True, unchanged_enclosing_claim_digest=digest(context),
                        claim_context=label)
        uses.append(observed)
        groups[source].append(observed)
        artifacts[path] = sha(raw)
        text = context.get("reasoning", context.get("reason", context.get("source_alignment", "")))
        context_display[source].append({"artifact": path, "pointer": row["pointer"], "label": label, "reason": str(text)[:1600]})
    assert len(uses) == 339 and len(groups) == 31 and len(artifacts) == 135
    assert {r["source"]: r["use_site_count"] for r in p["operative_bindings"]["source_groups"]} == {k: len(v) for k, v in groups.items()}
    protected = []
    for path, ref in p["protected_artifacts"].items():
        old = blob(OLD, path)
        now = (root / path).read_bytes()
        # Independent semantic preservation observation, NOT acceptance of the
        # preparation validator's transport policy or old-artifact protection.
        assert lf(old) == lf(now), path
        if path.endswith(".json"):
            assert json.loads(old) == json.loads(now), path
        protected.append({"path": path, "old_current_lf_equal": True, "current_raw_sha256": sha(now)})
    native = p["native_decoder_relocation"]
    for loc in native["locators"]:
        old_text = blob(OLD, loc["source"]).decode().splitlines()
        new_text = blob(CURRENT, loc["source"]).decode().splitlines()
        a,b = loc["frozen_lines"]; c,d = loc["current_lines"]
        assert "\n".join(old_text[a-1:b]) == loc["literal_text"]
        assert "\n".join(new_text[c-1:d]) == loc["literal_text"]
        assert sha(loc["literal_text"].encode()) == loc["text_sha256"]
    batch_path = "benchmarks/quantumcomputingbench/tracks/lean/views/native-v1.json"
    batch = json.loads(blob(OLD, batch_path))
    assert batch == json.loads((root / batch_path).read_bytes())
    reconstructed = {"schema_version": "qcb.source_blind_decode_packet.v1", "views": []}
    for v in batch["views"]:
        excerpts = [x for x in native["locators"] if x["view_id"] == v["view_id"]]
        reconstructed["views"].append({"anonymous_id": v["anonymous_id"], "formal_context": v["formal_context"], "ambient_definitions": [x["literal_text"] for x in excerpts]})
    assert reconstructed == native["literal_packet"]
    assert digest(reconstructed) == native["historical_packet_digest"] == native["current_literal_packet_digest"]
    old_sources = {s["id"]: s for s in json.loads(blob(OLD, "website/research/sources.json"))["sources"]}
    new_sources = {s["id"]: s for s in json.loads(blob(CURRENT, "website/research/sources.json"))["sources"]}
    source_delta = {"added": sorted(new_sources.keys()-old_sources.keys()), "removed": sorted(old_sources.keys()-new_sources.keys()), "changed": []}
    for sid in sorted(old_sources.keys() & new_sources.keys()):
        if old_sources[sid] != new_sources[sid]:
            changed = {k: {"old": old_sources[sid].get(k), "current": new_sources[sid].get(k)} for k in old_sources[sid].keys() | new_sources[sid].keys() if old_sources[sid].get(k) != new_sources[sid].get(k)}
            source_delta["changed"].append({"id": sid, "fields": changed})
    sys.path.insert(0, str(root / "benchmarks/quantumcomputingbench/src"))
    import qcb_snapshot
    frozen = json.loads((root / "benchmarks/quantumcomputingbench/manifests/release-v3/snapshot.json").read_bytes())
    graph = qcb_snapshot.snapshot(root)
    assert graph["snapshot_id"] == p["graph_crosswalk"]["current_snapshot_id"]
    old_nodes = {x["id"]: x for x in frozen["nodes"]}
    new_nodes = {x["id"]: x for x in graph["nodes"]}
    assert not (old_nodes.keys()-new_nodes.keys())
    changed_nodes = []
    for key in old_nodes:
        if old_nodes[key] != new_nodes[key]:
            changed_fields = [k for k in old_nodes[key].keys() | new_nodes[key].keys()
                              if old_nodes[key].get(k) != new_nodes[key].get(k)]
            assert changed_fields == ["line"], (key, changed_fields)
            changed_nodes.append(key)
    assert frozen["hyperedges"] == graph["hyperedges"]
    assert all(x in graph["edges"] for x in frozen["edges"])
    for node in p["graph_crosswalk"]["qa_nodes"]:
        key = node["id"]
        assert key in old_nodes and key in new_nodes
        assert (node["source"], node["frozen_line"], node["current_line"]) == (
            new_nodes[key]["source"], old_nodes[key].get("line"), new_nodes[key].get("line"))
    graph_observation = {"frozen_nodes": len(old_nodes), "current_nodes": len(new_nodes),
                         "added_nodes_not_admitted": len(new_nodes.keys()-old_nodes.keys()),
                         "changed_common_nodes_only_line": len(changed_nodes),
                         "qa_nodes": len(p["graph_crosswalk"]["qa_nodes"]),
                         "qa_line_moves": sum(x["frozen_line"] != x["current_line"] for x in p["graph_crosswalk"]["qa_nodes"]),
                         "current_snapshot_id": graph["snapshot_id"],
                         "hyperedges_exact_equal": True, "no_old_edge_removed": True,
                         "current_graph_digest": digest(graph), "hyperedges_digest": digest(graph["hyperedges"])}
    result = {"identity": "agent-task:lean433-publication-audit", "preparation_path": args.preparation,
              "preparation_raw_sha256": sha(prep_raw), "runtime_association_digest": EXPECTED,
              "old_source_commit": OLD, "runtime_source_commit": CURRENT,
              "subobject_digests": {k: digest(p[k]) for k in ("source_pairs", "operative_bindings", "graph_crosswalk", "native_decoder_relocation")},
              "pairs": list(pairs.values()), "use_sites": uses,
              "group_counts": {k: len(v) for k,v in groups.items()}, "context_display": dict(context_display),
              "artifact_raw_sha256": artifacts, "protected_artifact_count": len(protected),
              "protected_old_current_lf_and_json_equal": True,
              "native_seven_literal_spans_and_three_contexts_equal": True,
              "native_packet_digest": digest(reconstructed), "source_registry_delta": source_delta,
              "graph_observation": graph_observation,
              "preparation_code_reviewed_or_accepted": False, "benchmark_admission": False,
              "compiler_or_reference_replay_performed": False}
    if args.summary:
        result = {k:v for k,v in result.items() if k not in ("pairs", "use_sites", "artifact_raw_sha256", "context_display")}
    if args.show_context:
        result = context_display[args.show_context]
    if args.section == "pairs":
        result = list(pairs.values())
    elif args.section and args.section.startswith("uses-"):
        start = int(args.section.split("-")[1])
        result = [{"index": i, "artifact": r["artifact"], "pointer": r["pointer"],
                   "source": r["source"], "pair_id": r["pair_id"],
                   "historical_claim": r["claim_context"],
                   "unchanged_claim_digest": r["unchanged_enclosing_claim_digest"],
                   "old_artifact_lf_equal": r["old_artifact_lf_equal"]}
                  for i,r in enumerate(uses) if start <= i < start+50]
    elif args.section == "artifacts":
        result = artifacts
    elif args.section == "labels":
        result = {k: [{"at": x["pointer"], "claim": x["label"]} for x in v]
                  for k,v in context_display.items()}
    elif args.section == "subjects":
        result = {k: sorted({str(x["label"].get("core_id", x["label"].get("key", x["label"].get("anonymous_id", x["label"].get("schema_version", "context"))))) + ":" + str(x["label"].get("verdict", "retained-policy-context")) for x in v}) for k,v in context_display.items()}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__": main()
