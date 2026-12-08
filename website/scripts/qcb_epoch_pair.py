"""Exercise the published QCB edition AND its current checkout consumers.

Four immutable mutation tests require the original exact 207-file / 59-delta
fixture. Running them on arbitrary new proof inputs would test the wrong error.
The old runner executes its whole suite in a clean, pinned checkout; only
those four test IDs belong exclusively to that fixture. No verifier is patched.
"""
import argparse
import ast
from collections import Counter
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unittest

from website.scripts import qcb_contract_lanes as lanes

EPOCH = "c9f132c40f6f534b77ff1488980bff3269d89d46"
PREFIX = "benchmarks.quantumcomputingbench.tests."
FIXTURE_ONLY = frozenset(PREFIX + suffix for suffix in (
    "test_runtime_association.RuntimeAssociationTests.test_actual_source_drift_cannot_create_a_new_same_version_pair",
    "test_runtime_association.RuntimeAssociationTests.test_actual_graph_and_tail_or_missing_node_change_refused",
    "test_runtime_association.RuntimeAssociationTests.test_actual_stale_gate_rejected_without_running_lean",
    "test_runtime_inputs.RuntimeInputsTests.test_real_imported_helper_drift_plus_resealed_true_candidate_refused",
))


def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test


def partition(ids):
    names = set(ids)
    lanes.require(len(names) == len(ids) and FIXTURE_ONLY <= names,
                  "duplicate discovered ID or missing version-bound mutation test")
    return names - FIXTURE_ONLY


def live_units(root):
    modules = [lanes.module(p) for p in lanes.assignment(root)["current"]]
    suite = unittest.defaultTestLoader.loadTestsFromNames(modules)
    if unittest.defaultTestLoader.errors:
        raise ValueError("failed to discover all current QCB tests")
    tests = list(flatten(suite))
    selected = partition([t.id() for t in tests])
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.TestSuite(t for t in tests if t.id() in selected))
    lanes.require(result.wasSuccessful() and not result.skipped and result.testsRun == len(selected),
                  "incomplete live test execution")
    print(json.dumps({"live_count": result.testsRun, "live_test_ids": sorted(selected),
                      "fixture_only": sorted(FIXTURE_ONLY)}))


def frozen_success_ids(log):
    # Verbose unittest prints an optional first docstring line between the ID
    # and the outcome (notably the historical in-memory helper-drift test).
    matches = re.findall(r"^test_\w+ \(([^()\n]+)\)(?:\n(?!test_|Ran |ERROR|FAIL)[^\n]+)? \.\.\. ok$",
                         log, re.M)
    totals = re.findall(r"^Ran (\d+) tests? in", log, re.M)
    lanes.require(len(totals) == 1 and len(matches) == len(set(matches)) == int(totals[0])
                  and FIXTURE_ONLY <= set(matches), "missing actual pinned unit-test results")
    return set(matches)


def fixture_implementations(root):
    """Follow local Python imports (including lazy imports) in the fixed Git
    epoch. Include the graph adapter's two file-based dynamic modules
    explicitly. An altered implementation needs a new fixture comparison.
    """
    source_dir = lanes.BENCH + "src/"
    tracked = set(lanes.git(root, "ls-tree", "-r", "--name-only", EPOCH).decode().splitlines())
    pending = {lanes.BENCH + "tests/test_" + name + ".py" for name in ("runtime_association", "runtime_inputs")}
    pending.update({"website/scripts/proof_inputs.py", "website/scripts/lean_graph.py", "website/content.py",
                    source_dir + "qcb_learning_validity.py"})
    seen = set()
    while pending:
        path = pending.pop()
        if path in seen:
            continue
        seen.add(path)
        raw = lanes.git(root, "show", EPOCH + ":" + path).replace(b"\r\n", b"\n")
        lanes.require((root / path).read_bytes().replace(b"\r\n", b"\n") == raw, "revisit fixture assignment: " + path)
        for node in ast.walk(ast.parse(raw)):
            names = ([a.name for a in node.names] if isinstance(node, ast.Import)
                     else [node.module or ""] if isinstance(node, ast.ImportFrom) else [])
            for name in names:
                rel = name.replace(".", "/") + ".py"
                pending.update(tracked.intersection({source_dir + rel, "website/scripts/" + rel, rel}) - seen)
    return sorted(seen)


def projection(root):
    # Two fresh interpreters: never inherit the other checkout's imported
    # exporter, graph adapter or content.py through sys.modules.
    source = ("import json,sys; from pathlib import Path; "
              "sys.path.insert(0,'benchmarks/quantumcomputingbench/src'); "
              "from qcb_snapshot import snapshot; s=snapshot(Path.cwd()); "
              "print(json.dumps({k:s[k] for k in ('snapshot_id','nodes','edges','hyperedges')}))")
    return json.loads(subprocess.check_output([sys.executable, "-B", "-c", source], cwd=root,
                      env=dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", GIT_NO_LAZY_FETCH="1")))


def graph_check(base, live, used):
    def index(rows):
        result = {row["id"]: row for row in rows}
        lanes.require(len(result) == len(rows), "ambiguous node or AND identity")
        return result
    a, b = (index(s["nodes"]) for s in (base, live))
    before, after = (index(s["hyperedges"]) for s in (base, live))
    facts = lambda n: {k: v for k, v in n.items() if k != "line"}
    lanes.require(len(used) == 472 and used <= a.keys() and used <= b.keys(), "published QA target/support missing")
    lanes.require(all(i in b and facts(b[i]) == facts(node) for i, node in a.items()), "old graph node meaning changed")
    lanes.require(all(after.get(i) == edge for i, edge in before.items()), "old AND hyperedge changed")
    def edges(s):
        return Counter(json.dumps(e, sort_keys=True, separators=(",", ":")) for e in s["edges"])
    lanes.require(not (edges(base) - edges(live)), "old graph edge removed")
    name = "QuantumBlockEncoding.LatticeRotationTree"
    refs = [name + "." + local for local in ("firstColumn_error_sq_le", "rotationTree_tableAngles", "normalized_target_error_sq_le")]
    for ref in refs:
        i = "declaration:" + ref
        node = b.get(i, {})
        lanes.require(i not in a and i not in used and node.get("kind") == "declaration"
                      and node.get("declaration_kind") == "theorem" and node.get("source") == "QuantumBlockEncoding/LatticeRotationTree.lean"
                      and sum(e.get("type") == "module-declares-leaf" and e.get("source") == "module:" + name
                              and e.get("target") == i for e in live["edges"]) == 1, "lattice owner/theorem edge unverified")
    family, route, transport = "family:conditional-mass-preparation", "spw-conditional-mass", "transport:conditional-mass-state"
    lanes.require(family not in a and b.get(family, {}).get("lean_refs") == refs
                  and "anthropic-lattices-2026" in b[family]["source_ids"]
                  and route not in a and b.get(route, {}).get("status") == "open_obligation", "lattice family/route drift")
    edge = after.get(transport, {})
    lanes.require(transport not in before and edge.get("tails") == [family, "family:matrix-contract", "family:charged-access"]
                  and edge.get("heads") == ["family:state-action"] and edge.get("status") == "proposal"
                  and edge.get("lean_refs") == [], "new conditional transport changed")


def projection_check(recorded, root):
    a, b = projection(recorded), projection(root)
    used = set()
    for path in ("data/public/nl-v12/release.json", "data/public/release-v3/items.json"):
        path = lanes.BENCH + path
        items = json.loads((recorded / path).read_bytes())
        lanes.require(items == json.loads((root / path).read_bytes()), "protected benchmark item changed")
        for item in items:
            used.update(item["target_nodes"] + item["supporting_nodes"])
    graph_check(a, b, used)
    # Mutate only observations in memory. These exercise the live crosswalk,
    # not a mocked successful snapshot or a change to any frozen benchmark.
    victim = sorted(used)[0]
    old_and = next(e for e in a["hyperedges"] if e["tails"])
    for expected, altered in (
        ("published QA target/support missing", {**b, "nodes":[n for n in b["nodes"] if n["id"] != victim]}),
        ("old AND hyperedge changed", {**b, "hyperedges":[{**e,"tails":e["tails"][1:]} if e["id"] == old_and["id"] else e for e in b["hyperedges"]]}),
        ("new conditional transport changed", {**b, "hyperedges":[{**e,"heads":["family:matrix-contract"]} if e["id"] == "transport:conditional-mass-state" else e for e in b["hyperedges"]]}),
    ):
        try:
            graph_check(a, altered, used)
        except ValueError as exc:
            lanes.require(str(exc) == expected, "graph control failed for wrong reason")
        else:
            raise ValueError("graph control unexpectedly passed: " + expected)
    def stats(s):
        return {"snapshot": s["snapshot_id"], **{k: len(s[k]) for k in ("nodes", "edges", "hyperedges")}}
    return {"recorded": stats(a), "live": stats(b), "protected_qa_node_ids": len(used),
            "all_old_edges_preserved_with_multiplicity": True, "graph_controls_rejected": 3,
            "projection_is_not_proof_or_learner_performance": True}


def run_pair(root, recorded, output):
    root, recorded, output = (p.resolve() for p in (root, recorded, output))
    lanes.require(not output.exists() and not any(output.is_relative_to(p) for p in (root, recorded))
                  and not root.is_relative_to(recorded) and not recorded.is_relative_to(root),
                  "two distinct checkouts and fresh external evidence directory required")
    lanes.require(lanes.git(recorded, "rev-parse", "HEAD").decode().strip() == EPOCH
                  and not lanes.git(recorded, "status", "--porcelain", "--untracked-files=all"),
                  "recorded full-suite checkout must be clean and exact")
    lanes.git(root, "merge-base", "--is-ancestor", EPOCH, "HEAD")
    # Never redirect a newly edited test body or a changed tested backend to
    # an old checkout. A change to these frozen implementations needs a new
    # reviewed fixture assignment, not a pass from the previous edition.
    live_state = lanes.git_state(root)
    live_bytes = lanes.inventory_digest(lanes.source_inventory(root))
    pinned = fixture_implementations(root)
    output.mkdir(parents=True)
    old = output / "recorded-lean433-v1"
    subprocess.run([sys.executable, "-B", "website/scripts/qcb_contract_lanes.py", "--lane", "current",
                    "--root", ".", "--output", str(old)], cwd=recorded, check=True,
                   env=dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1"))
    previous = json.loads((old / "receipt.json").read_bytes())
    lanes.require(previous["passed"] is True and previous["git_state_before"]["head"] == EPOCH,
                  "missing successful release-edition receipt")
    old_ids = frozen_success_ids((old / "command-001.private.log").read_text(encoding="utf-8"))
    live = output / "live"
    current = lanes.run(root, "live", live)
    dispatch = json.loads((live / "command-001.private.log").read_text(encoding="utf-8").splitlines()[-1])
    lanes.require(current["passed"] is True and set(dispatch["fixture_only"]) == FIXTURE_ONLY
                  and not FIXTURE_ONLY.intersection(dispatch["live_test_ids"])
                  and old_ids - FIXTURE_ONLY <= set(dispatch["live_test_ids"]),
                  "a previously exercised test was lost from the combined release checks")
    crosswalk = projection_check(recorded, root)
    lanes.require(current["git_state_before"] == live_state == lanes.git_state(root)
                  and current["source_inventory_sha256"] == live_bytes == lanes.inventory_digest(lanes.source_inventory(root)),
                  "candidate changed during recorded/live comparison")
    lanes.require(not lanes.git(recorded, "status", "--porcelain", "--untracked-files=all")
                  and lanes.git(recorded, "rev-parse", "HEAD").decode().strip() == EPOCH,
                  "recorded checkout changed during projection")
    summary = {"schema_version": "qcb.post_migration_epoch_pair.v1", "recorded_edition": EPOCH,
               "actual_graph_crosswalk": crosswalk, "fixture_implementation_files_compared": pinned,
               "recorded_count": len(old_ids), "live_count": dispatch["live_count"],
               "fixture_only": sorted(FIXTURE_ONLY), "live_head": current["git_state_before"]["head"],
               "new_benchmark_items_admitted": False, "new_learner_results_claimed": False, "passed": True}
    (output / "pair.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--live-unit-tests", action="store_true")
    mode.add_argument("--frozen", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.live_unit_tests:
        live_units(Path.cwd())
    elif args.output:
        run_pair(Path.cwd(), args.frozen, args.output)
    else:
        parser.error("--frozen requires --output")
