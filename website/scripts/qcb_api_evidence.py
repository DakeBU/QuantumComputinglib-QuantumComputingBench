"""Project the fixed public pilot onto the validated mathematical source index."""
from __future__ import annotations

from html import escape
from urllib.parse import quote

from website.scripts.research_atlas import slug

CANDIDATES = ("la-004", "be-001", "sp-005", "sp-007", "be-109", "be-112")
TRANSPORTS = ("transport:be-to-sp", "transport:sp-select-be")
ROUTE = "quantumcomputingbench/run/evaluation/graph-evidence/"


def project(registry, index):
    from qcb_api_eval import PILOT, pilot_tasks, suite_identity

    def core_binding(core_id):
        core = index["cores"][core_id]
        course = index["supplied_courses"].get(core_id)
        binding = {key: core[key] for key in (
            "core_id", "topic", "family", "split", "contract_hash", "target_nodes", "supporting_nodes", "href",
        )}
        binding["lean_course"] = None
        if course:
            binding["lean_course"] = {key: course[key] for key in ("view_id", "root_id", "task_hash", "evidence_class")}
            binding["lean_course"]["nodes"] = [{"id": n["id"], "depends_on": n["depends_on"]} for n in course["nodes"]]
        return binding

    tasks, bindings, suites = [], {}, {}
    for track in ("nonlean", "semantic"):
        suites[track] = suite_identity(registry, track)
        for task in pilot_tasks(registry, track):
            graph = task["graph"]
            parents = [core_binding(core_id) for core_id in task["core_ids"]]
            for parent in parents:
                bindings[parent["core_id"]] = parent
            if (graph["snapshot_id"] != index["snapshot_id"]
                    or any(p["split"] != task["split"] or p["contract_hash"] != task["contract_hashes"][p["core_id"]] for p in parents)):
                raise ValueError("API task and expert index source bindings differ")
            diagnostic = None
            if track == "semantic":
                diagnostic = index["diagnostics"][task["view_id"]]
                if (diagnostic["parent_core_ids"] != task["core_ids"] or diagnostic["split"] != task["split"]
                        or diagnostic["source_nodes"] != graph["target_nodes"] or graph["supporting_nodes"]):
                    raise ValueError("API semantic contrast and expert diagnostic differ")
            elif (len(parents) != 1 or parents[0]["target_nodes"] != graph["target_nodes"]
                  or parents[0]["supporting_nodes"] != graph["supporting_nodes"]):
                raise ValueError("API question and expert graph anchors differ")
            tasks.append({
                **{key: task[key] for key in ("task_id", "task_hash", "track", "view_id", "split", "core_ids")},
                "pair_id": task.get("pair_id"),
                "target_nodes": graph["target_nodes"] if diagnostic is None else [],
                "supporting_nodes": graph["supporting_nodes"],
                "diagnostic_nodes": diagnostic["source_nodes"] if diagnostic else [],
                "diagnostic_href": diagnostic["href"] if diagnostic else None,
            })

    candidates = ["qcb-core-" + name for name in CANDIDATES]
    for core_id in candidates:
        bindings[core_id] = core_binding(core_id)
    cited = {node_id for core in bindings.values() for key in ("target_nodes", "supporting_nodes") for node_id in core[key]}
    cited.update(node for task in tasks for node in task["diagnostic_nodes"])
    nodes = {node_id: {key: index["nodes"][node_id][key] for key in (
        "label", "kind", "inventory_status", "evidence_class", "frozen_source_url",
    )} for node_id in sorted(cited)}
    curated = {edge["id"]: edge for edge in index["curated_hyperedges"]}
    transports = []
    for name in TRANSPORTS:
        edge = curated[name]
        transports.append({
            **{key: edge[key] for key in ("id", "label", "tails", "heads", "status", "hypothesis_map",
                                         "conclusion_map", "failure_boundary", "review", "lean_refs", "evidence_class")},
            "href": "functor-hypergraph/index.html#" + slug(name),
            "used_by_public_api_scorer": False,
        })
    return {
        "schema_version": "qcb.api_evidence.v1", "scope": "operator_audit",
        "pilot": PILOT, "suite_hashes": suites, "snapshot_id": index["snapshot_id"],
        "graph_source_commit": index["frozen_source_commit"], "expert_index_digest": index["index_digest"],
        "tasks": tasks, "cores": bindings, "nodes": nodes, "study_core_ids": candidates,
        "study_transports": transports,
    }


def render_evidence(evidence):
    prefix = "../../../../"
    def link(href, label):
        return f'<a href="{escape(href, quote=True)}">{escape(label)}</a>'

    def anchors(ids):
        return ", ".join(link("../../../../quantumcomputingbench/expert/node/index.html?node=" + quote(node, safe=""),
                              evidence["nodes"][node]["label"]) for node in ids)

    def core_link(core_id, fragment, label):
        return link(prefix + evidence["cores"][core_id]["href"] + fragment, label)

    parts = [
        '<p>' + link(prefix + 'data/quantumcomputingbench/api-evidence.json', 'Download task and evidence bindings') + ' · '
        + link('../../../expert/index.html', 'Open the expert graph atlas') + '</p>',
        '<p>Use these sources to audit an evaluation. The public API pilot sends only the problem, assumptions and conventions, '
        'with response instructions. Inventory, supplied Lean obligations and research proposals carry different evidence.</p>',
    ]
    for track, label in (("nonlean", "Mathematical answers"), ("semantic", "Semantic contrasts")):
        tasks = [task for task in evidence["tasks"] if task["track"] == track]
        parts.append(f'<section class="qcb-section"><h2>{label} ({len(tasks)})</h2>')
        for i, task in enumerate(tasks, 1):
            name = label + " " + str(i) if track == "semantic" else task["core_ids"][0].removeprefix("qcb-core-").upper()
            topics = "/".join(dict.fromkeys(evidence["cores"][core]["topic"].replace("_", " ").capitalize() for core in task["core_ids"]))
            parts.append(f'<details class="qcb-disclosure" id="{escape(task["task_id"])}"><summary>{escape(name + " · " + topics)}</summary>')
            parts.append("<p>" + " · ".join(core_link(core, "#expert", core.removeprefix("qcb-core-").upper() + " source map")
                                            for core in task["core_ids"]) + "</p>")
            for key, role in (("target_nodes", "Target anchors"), ("supporting_nodes", "Supporting anchors"),
                              ("diagnostic_nodes", "Diagnostic anchors")):
                if task[key]:
                    parts.append(f"<p><strong>{role}</strong><br>" + anchors(task[key]) + "</p>")
            if task["diagnostic_href"]:
                parts.append("<p>" + link(prefix + task["diagnostic_href"], "Review contrast evidence") + "</p>")
            for core in task["core_ids"]:
                course = evidence["cores"][core]["lean_course"]
                if course:
                    parts.append("<p>" + core_link(core, "#course", "Review supplied Lean obligations")
                                 + f' ({len(course["nodes"])} nodes, with authored reference evidence).</p>')
            parts.append("</details>")
        parts.append("</section>")
    parts.append('<section class="qcb-section"><h2>Design the next experiment</h2>'
                 '<p>These existing cases and candidate transports help design matched comparisons. Their present splits and evidence status remain in force.</p><ul>')
    for core_id in evidence["study_core_ids"]:
        core = evidence["cores"][core_id]
        parts.append("<li>" + core_link(core_id, "#expert", core_id.removeprefix("qcb-core-").upper()) + " · "
                     + escape(core["family"] + " · " + core["split"]) + "</li>")
    parts.append("</ul>")
    for edge in evidence["study_transports"]:
        parts.append('<details class="qcb-disclosure"><summary>' + escape(edge["label"] + " · " + edge["status"])
                     + "</summary><p><strong>Joint requirements</strong><br>" + escape(edge["hypothesis_map"])
                     + "</p><p><strong>Conclusion</strong><br>" + escape(edge["conclusion_map"])
                     + "</p><p><strong>Failure boundary</strong><br>" + escape(edge["failure_boundary"])
                     + "</p><p>" + link(prefix + edge["href"], "Inspect this Functor Hypergraph edge")
                     + f' · {len(edge["lean_refs"])} attached Lean references.</p></details>')
    parts.append('<p><a href="../../../study/proof-finder/index.html">Work through three proof guides</a></p>')
    return "".join(parts) + "</section>"
