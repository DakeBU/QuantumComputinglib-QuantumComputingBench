"""Small, source-bound proof guides, independent of any scoring split."""
from html import escape as e
import json
from pathlib import Path
import re
from urllib.parse import quote

from qcb_proof_paths import ROOT, ROUTES, declaration

HUB = "quantumcomputingbench/study/proof-finder/"
REPO = "https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench/blob/"


def checked_node(route, name, nodes):
    fullname, path, line, end, code = declaration(route, name)
    node = nodes.get("declaration:" + fullname, {})
    if (node.get("fullName") != fullname or node.get("source") != path
            or node.get("line") != line or node.get("status") != "Compiled"
            or node.get("openProof") is not False or node.get("type") != "declaration"
            or not node.get("url", "").startswith("../library/modules/")):
        raise ValueError("Missing or stale declaration in proof guide: " + fullname)
    return node, path, line, end, code


def core_link(core_id):
    route = next((r for r in ROUTES if core_id == "qcb-core-" + r.core), None)
    if not route:
        return ""
    return ('<p class="qcb-meta"><a data-proof-guide href="../../../' + HUB + route.slug
            + '/index.html">Explore the proof step by step</a></p>')


def links(node):
    return ('<a href="../../../../' + e(node["url"][3:]) + '"><code>' + e(node["label"]) + '</code></a>'
            ' · <a data-proof-node href="../../../../lean-graph/index.html?focus=' + quote(node["id"], safe="")
            + '#interactive-graph">Locate in graph</a>')


def study_links(nodes, index, items):
    """Match published questions by exact identity. Keep the teaching overlay separate."""
    refs, questions, guides = {}, {}, {}
    for node_id, uses in index["reverse_index"].items():
        node = nodes.get(node_id, {})
        if (node.get("type") != "declaration" or node.get("status") != "Compiled"
                or node.get("openProof") is not False or "declaration:" + node["fullName"] != node_id):
            continue
        for use in uses:
            if use["kind"] != "core":
                continue
            key = use["id"]
            core = index["cores"][key]
            if (use["role"] not in ("target", "support")
                    or node_id not in core["target_nodes" if use["role"] == "target" else "supporting_nodes"]
                    or items[key]["split"] != core["split"]):
                raise ValueError("Question link does not match its anchor role")
            refs.setdefault(node_id, {})[key] = use["role"]
            questions[key] = {"family": core["family"].replace("-", " "), "split": core["split"],
                              "question": items[key]["question"], "topic": core["topic"].replace("_", " "),
                              "course": key in index["supplied_courses"]}
    for r in ROUTES:
        for step, name in enumerate([r.theorem] + [c.name for c in r.cards]):
            node, *_ = checked_node(r, name, nodes)
            guides[node["id"]] = {"title": r.title, "slug": r.slug, "step": step}
    return {"schema": "qcb.study_links.v1", "guides": guides, "questions": questions, "references": refs}


def landing(commit):
    content = ['<div class="pf-search" hidden><label for="pf-query">Search by concept, exercise ID or Lean name</label>'
               '<input id="pf-query" type="search" placeholder="Try clean columns, preserve norm or LCU">'
               '<p role="status" data-pf-count></p></div><div class="pf-choices">']
    for r in ROUTES:
        terms = " ".join([r.title, r.core, "QuantumBlockEncoding." + r.module, r.theorem, r.tags, *(c.name for c in r.cards)])
        content.append(f'<a class="pf-choice" data-pf-query="{e(terms)}" href="{r.slug}/index.html">'
                       f'<span>{r.core.upper()} · {e(r.module.split(".")[-1])}</span>'
                       f'<strong>{e(r.title)}</strong><code>{e(r.theorem)}</code></a>')
    return "".join(content) + ('</div><div data-pf-related hidden></div><p><a href="../../../library/index.html">Search the full library</a> '
        'or <a href="../../../functor-hypergraph/index.html">explore combinations of techniques</a>.</p>'
        '<details class="qcb-disclosure"><summary>How to test the value of the diagram</summary>'
        '<p>Compare the same six public claims with a question alone, a flat list of facts or the same facts with their relationships. '
        'This practice set reuses three exercises. It adds no held-out items or model scores.</p>'
        f'<a href="{REPO}{commit}/benchmarks/quantumcomputingbench/docs/graph-composition-study.md">Run the paired diagnostic</a></details>')


def guide(r, nodes, edges, commit):
    edge = edges["transport:" + r.edge]
    root, path, start, end, proof = checked_node(r, r.theorem, nodes)
    src = f"{REPO}{commit}/{path}#L{start}-L{end}"
    core = f"../../../cores/qcb-core-{r.core}/index.html"
    content = [f'<p><a href="../index.html">All proof guides</a> · <a href="{core}#question">Exercise {r.core.upper()}</a></p>',
               f'<div class="pf-target"><p class="eyebrow">What you can prove</p><p>{e(r.conclusion)}</p>{links(root)}</div>',
               '<h2>Build the argument</h2><p>Tick the steps you can justify. Open a declaration to check one that you need.</p>']
    joint = len(r.joins) == 1
    content.append('<div data-pf-path class="pf-path ' + ('pf-joint' if joint else 'pf-chain') + '">')
    for i, card in enumerate(r.cards, 1):
        node, *_ = checked_node(r, card.name, nodes)
        content.append(f'<section class="pf-step" id="step-{i}"><h3><label><input type="checkbox" data-pf-check hidden>'
                       f'<span>{i}. {e(card.title)}</span></label></h3><p>{e(card.fact)}</p>'
                       f'<p class="qcb-meta">{links(node)}</p><p data-pf-hint>{e(card.check)}</p></section>')
    content.append('</div><div class="pf-join">' + ('All three certificates together' if joint else 'Combine the steps in order')
                   + ' ↓</div><p class="pf-next" role="status" hidden></p>'
                   f'<h2 id="argument">Why it works</h2><p>{e(r.proof)}</p>'
                   f'<details class="qcb-disclosure" id="limit"><summary>{e(r.limit)}</summary>'
                   f'<p>{e(r.witness)}</p><p class="qcb-meta">This example is a mathematical argument in the guide.</p></details>'
                   f'<details class="qcb-disclosure" id="source"><summary>Read the Lean proof · lines {start}–{end}</summary>'
                   f'<p><a href="{src}">Open this exact source on GitHub</a></p><pre class="tex2jax_ignore"><code>{e(proof)}</code></pre></details>'
                   f'<p class="qcb-meta">The steps highlight declarations used in the proof. Their order here is a reading guide. '
                   'Arrows in the Lean Graph show module imports.</p>'
                   f'<h2>Try the problem</h2><p><a href="{core}#question">Write the mathematical argument</a> · '
                   f'<a href="{core}#course">Inspect the Lean obligations</a></p>'
                   f'<p>Related technique · <a data-pf-edge href="../../../../functor-hypergraph/index.html#{r.edge}">{e(edge["label"])}</a> '
                   f'({e(edge["status"])}). {e(edge["failure_boundary"])}</p>')
    return "".join(content)


def pages(nodes, commit, course):
    if not re.fullmatch("[0-9a-f]{40}", commit):
        raise ValueError("Proof guides require a pinned source commit")
    atlas = json.loads((ROOT / "website/research/atlas.json").read_text(encoding="utf-8"))
    edges = {x["id"]: x for x in atlas["hyperedges"]}
    yield HUB, "Find a proof", "Try a worked proof or find a declaration cited by a public exercise. Check the assumptions before using the result.", landing(commit)
    for r in ROUTES:
        if "qcb-core-" + r.core not in {entry["core_id"] for entry in course["entries"]}:
            raise ValueError("Proof guide lost its course exercise")
        yield HUB + r.slug + "/", r.title, r.setup, guide(r, nodes, edges, commit)


def check(root: Path, nodes, commit, course):
    for route, title, _, fragment in pages(nodes, commit, course):
        page = (root / route / "index.html").read_text(encoding="utf-8")
        if fragment not in page or title not in page:
            raise ValueError("Stale proof guide: " + route)
    for r in ROUTES:
        page = root / f"quantumcomputingbench/cores/qcb-core-{r.core}/index.html"
        if core_link("qcb-core-" + r.core) not in page.read_text(encoding="utf-8"):
            raise ValueError("Missing proof guide link: " + r.core)
