"""A read-only, release-bound view of cases, research questions and syllabus gaps."""
from __future__ import annotations

import json
import re
import shutil
from html import escape
from pathlib import Path
from urllib.parse import quote

from website.scripts import build_site as site

WEB = Path(__file__).resolve().parents[1]
INDEX = "data/research/frontiers.json"
ASSETS = ("quantum-frontier.css", "quantum-frontier.js")
ANGLE = "QuantumBlockEncoding.LatticeRotationTree.tableAngles"
CDF = "spw-conditional-mass"
ROBIN = "robin-ghl-one-term"
HERMITE = "hermite-smooth-state-preparation"
KINDS = {"case": "Certified case", "question": "Open question", "chapter": "Textbook chapter"}
PART = {"statePreparation": "Part I", "operatorBlockEncoding": "Part II"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def project(cases, catalog, parts, commit, declarations, graph_ids):
    """Join on existing identities. Never infer a bound, QA admission or proof edge."""
    records = []
    for c in cases:
        if c["status"] != "certified":
            raise ValueError("Review the evidence tier before featuring " + c["slug"])
        records.append(dict(id=c["slug"], part=PART[c["kind"]], kind="case",
                            title=c["shortTitle"], question=c["problem"], result=c["summary"],
                            limit=c["limitations"], model=c["semanticTier"], contract=c["contract"],
                            lean=c["leanAnchors"], path="example-cases/" + c["slug"] + "/index.html"))
    family = next(f for f in catalog["atlas"]["families"] if f["id"] == "family:conditional-mass-preparation")
    transport = next(e for e in catalog["atlas"]["hyperedges"] if e["id"] == "transport:conditional-mass-state")
    for route in catalog["wiki"]["routes"]:
        key = route["setting_id"]
        lower = route["lower_bound"]
        if route["status"] != "research-target" or key != lower["comparison_key"]:
            raise ValueError("Review research target / comparison key: " + route["id"])
        refs = list(route["lean_refs"])
        if route["id"] == CDF:
            refs.extend(family["reference_example"]["declarations"])
        records.append(dict(id=route["id"], part="Part I", kind="question",
                            title=route["title"], question=route["goal"], result=route["known_boundary"],
                            limit=lower["task"], lowerStatus=lower["status"], model=route["input_model"],
                            target=route["target_bound"], setting=key, next=route["next"],
                            lean=list(dict.fromkeys(refs)), path="state-preparation-wiki/" + route["id"] + "/index.html"))
    for part in parts:
        for chapter in part["chapters"]:
            if chapter["status"] not in {"Planned", "Compiled", "Partial route"}:
                raise ValueError("Review chapter evidence: " + chapter["id"])
            records.append(dict(id=chapter["id"], part=part["label"], kind="chapter",
                                title=chapter["title"], question=chapter["summary"],
                                status=chapter["status"], path=part["route"] + "index.html#" + chapter["id"], lean=[]))
    ids = set()
    for item in records:
        key = item["id"]
        if key in ids or not re.fullmatch("[a-z][a-z0-9-]*", key):
            raise ValueError("Invalid frontier identity: " + key)
        ids.add(key)
        for name in item["lean"]:
            if name not in declarations or "declaration:" + name not in graph_ids:
                raise ValueError("Unresolved frontier declaration: " + name)
    if not {CDF, ROBIN, HERMITE} <= ids:
        raise ValueError("Missing featured frontier")
    robin = next(c for c in cases if c["slug"] == ROBIN)
    stages = [{"name": s["name"], "score": s["score"]} for s in robin["evolution"]["stages"]
              if s["score"] is not None]
    if len(stages) < 2 or any(len(s["score"]) != 4 or not all(type(n) is int and n >= 0 for n in s["score"])
                             for s in stages) or not max(s["score"][0] for s in stages):
        raise ValueError("Robin comparison needs same-model resource tuples")
    return dict(schema="quantum-frontiers-v1", commit=commit, records=records,
                parts={p["label"]: p["title"] for p in parts}, kinds=KINDS,
                comparison=dict(case=ROBIN, metrics=["gates", "depth", "ancillas", "oracle calls"], stages=stages),
                conditionalInputs=transport["tails"])


def complete_angle_note(root, declarations, *, check=False):
    """Keep both branches of the definition visible in the reader, not just sentence one."""
    item = declarations[ANGLE]
    path = root / site.module_url("", item).split("#")[0]
    page = path.read_text(encoding="utf-8")
    anchor = site.declaration_anchor(ANGLE)
    marker = f'<article class="module-declaration" id="{anchor}">'
    if page.count(marker) != 1:
        raise ValueError("Missing or duplicate tableAngles article")
    before, rest = page.split(marker)
    article, end, after = rest.partition("</article>")
    note = item["technicalNote"]
    if not end or "used levels take the split angle, which may also be zero" not in note:
        raise ValueError("Audit the tableAngles convention")
    full = f'<p>{escape(note)}</p>'
    if article.count(full) == 1:
        return
    short = f'<p>{escape(item["plainEnglish"])}</p>'
    if check or article.count(short) != 1:
        raise ValueError("Incomplete tableAngles reader explanation")
    path.write_text(before + marker + article.replace(short, full) + end + after, encoding="utf-8")


def comparison(data):
    stages = data["comparison"]["stages"]
    largest = max(s["score"][0] for s in stages)
    rows = []
    for s in stages:
        gates, depth, aux, calls = s["score"]
        rows.append(f"""<tr><th scope="row">{escape(s["name"])}</th>
        <td><span class="qf-meter" aria-hidden="true"><i style="width:{100*gates/largest:.3f}%"></i></span>{gates}</td>
        <td>{depth}</td><td>{aux}</td><td>{calls}</td></tr>""")
    return f"""<figure class="qf-figure">
      <figcaption><span class="qf-kicker">01 / Block encoding</span>
        <h2>Can we encode the same stencil with fewer gates?</h2>
        <p>Robin Eq. (9) · Dimensionless N = 8 stencil, A₁ = B₁ = 0, α = 56/3.
        Exact primitives, clean workspaces and all-to-all connectivity.</p></figcaption>
      <table aria-label="Resource comparison for the same Robin instance">
        <thead><tr><th scope="col">Construction</th><th scope="col">Gates</th><th scope="col">Depth</th>
        <th scope="col">Aux.</th><th scope="col">Calls</th></tr></thead>
        <tbody>{''.join(rows)}</tbody>
      </table>
      <p>Aux. counts auxiliary qubits; calls count oracle queries. The bars show gates.
      This comparison depends on the compiler. It does not prove optimality.</p>
      <a href="#{ROBIN}">Inspect the fixed contract →</a>
    </figure>"""


def links(names, declarations):
    if not names:
        return ""
    rows = []
    for name in names:
        page = site.module_url("../", declarations[name])
        graph = "../lean-graph/index.html?focus=" + quote("declaration:" + name, safe="")
        rows.append(f'<li><a href="{escape(page)}"><code>{escape(name)}</code></a>'
                    f' · <a href="{graph}" aria-label="Graph for {escape(name)}">Graph</a></li>')
    return f"""<details class="qf-refs"><summary>Lean references ({len(names)})</summary>
      <p>These declarations support parts of the argument. They do not certify the entire research goal.</p>
      <ul>{''.join(rows)}</ul></details>"""


def row(item, declarations):
    key, kind = item["id"], item["kind"]
    fields = [("Problem" if kind == "case" else "Goal", item["question"])]
    actions = [f'<a href="../{escape(item["path"])}">'
               + {"case": "Read the case", "question": "Follow the research route",
                  "chapter": "Read the syllabus"}[kind] + ' →</a>']
    if kind == "case":
        actions.append(f'<a href="../task-builder/index.html?case={key}">Load in task builder</a>')
        actions.append(f'<a href="../community/index.html?case={key}">Contribute a variant</a>')
        fields.extend([("Evidence tier", item["model"]), ("Result", item["result"]),
                       ("Contract", item["contract"]), ("Limits", item["limit"])])
    if kind == "question":
        fields.extend([("Input model", item["model"]), ("What is known", item["result"]),
                       ("Target, not a result", item["target"]),
                       ("Lower bound · " + item["lowerStatus"].replace("-", " "), item["limit"]),
                       ("Next step", item["next"]), ("Comparison key", item["setting"])])
        actions.append(f'<a download href="../data/research/{key}-packet.json">Download task JSON</a>')
    if kind == "chapter":
        fields.append(("Syllabus status", item["status"] + " · This label applies to the listed route, not an entire textbook."))
        if key == "qsc-block-encoding":
            actions.append('<a href="../block-encoding/index.html">Shared material · Part II</a>')
    actions.append(f'<a href="#{key}" aria-label="Permalink to {escape(item["title"])}">Permalink</a>')
    content = "".join(f"<dt>{escape(label)}</dt><dd>{escape(value)}</dd>" for label, value in fields)
    return f"""<details class="qf-item" id="{key}" data-kind="{kind}" data-part="{item['part']}">
      <summary><span class="qf-tag">{escape(item.get("status", KINDS[kind]))}</span><strong>{escape(item["title"])}</strong>
      <span>{item["part"]}</span></summary>
      <div class="qf-body"><dl>{content}</dl>{links(item["lean"], declarations)}
      <div class="qf-actions">{''.join(actions)}</div></div></details>"""


def render(data, declarations, context):
    records = data["records"]
    count = lambda kind: sum(r["kind"] == kind for r in records)
    options = "".join(f'<option value="{p}">{p} · {escape(name)}</option>' for p, name in data["parts"].items())
    filters = "".join(f'<option value="{k}">{v} ({count(k)})</option>' for k, v in KINDS.items())
    evidence = site.external_source_url("reports/external-intake/anthropic-lattices/reviewed-reader-64db/README.md", 1, context)
    control = f'<a href="{escape(evidence)}">Inspect the negative control</a>.' if evidence else ""
    inputs = " + ".join(escape(t.split(":")[-1].replace("-", " ")) for t in data["conditionalInputs"])
    return f"""<div class="qf">
    <header class="qf-lead">
      <p class="qf-kicker">Quantum computing / Research atlas</p>
      <h1>Quantum research frontiers</h1>
      <p>What can a quantum circuit do, what does it cost, and what still needs a proof?</p>
      <div class="qf-actions"><a href="#explore">Browse {len(records)} entries ↓</a>
      <a href="#contribute">Contribute a result</a><a download href="../{INDEX}">Download index · JSON</a></div>
    </header>
    {comparison(data)}
    <div class="qf-pair">
      <article><span class="qf-kicker">02 / State preparation</span>
      <h2>When is a larger grid cheap?</h2>
      <p>For Hermite samples, reuse a small register instead of storing an amplitude for every grid point.</p>
      <div class="qf-equation">≤ 48 n<sub>p</sub> (2k + 6)³</div>
      <p>Ideal rotation and CNOT instructions. Linear in grid qubits n<sub>p</sub> for fixed order k.
      This does not price finite-bit synthesis.</p>
      <a href="#{HERMITE}">Read the Hermite bound →</a></article>
      <article><span class="qf-kicker">03 / Proof and replay</span>
      <h2>Can the right state hide a bug?</h2>
      <p>Yes. A branch with zero probability never contributes to the output. A wrong split there can
      pass a state check but fail the local contract. {control}</p>
      <div class="qf-equation">2<sup>g</sup> − 1 RY · 2(2<sup>g</sup> − 1 − g) CX</div>
      <p>The g-qubit cumulative-weight reference circuit still grows exponentially. These are counts, not lower bounds.</p>
      <a href="#{CDF}">Find the missing cost argument →</a></article>
    </div>
    <section id="explore">
      <p class="qf-kicker">Atlas / {escape(data['commit'][:12])}</p>
      <h2>Explore the frontier</h2>
      <p>{count('case')} certified cases · {count('question')} open questions · {count('chapter')} textbook chapters.
      Compare costs only within the same access, error and gate model.</p>
      <form class="qf-tools" hidden role="search" aria-label="Filter research entries">
        <label>Search<input type="search" placeholder="Topic or Lean name" name="term"></label>
        <label>Textbook<select name="part"><option value="">All parts</option>{options}</select></label>
        <label>Evidence<select name="kind"><option value="">All entries</option>{filters}</select></label>
        <button type="reset">Reset</button>
      </form>
      <p role="status" class="qf-count"></p>
      {''.join(row(r, declarations) for r in records)}
    </section>
    <section id="contribute">
      <p class="qf-kicker">From question to contribution</p>
      <h2>How to advance a result</h2>
      <ol class="qf-steps">
        <li><a href="../task-builder/index.html">Fix the problem</a>
        Specify the input, output, allowed error and what one oracle call costs.</li>
        <li><a href="../mathematical-methods/index.html">Find a method</a>
        Check every input. For <a href="../functor-hypergraph/index.html#conditional-mass-state">conditional mass</a>:
        {inputs}. A conceptual connection is not a proof.</li>
        <li><a href="../lean-graph/index.html">Trace the proof</a>
        Inspect the actual Lean statement. Replay a small circuit and include a failing control alongside it.</li>
        <li><a href="../research-protocol/index.html">Submit evidence</a>
        Report costs and residual gaps. A <a href="../quantumcomputingbench/index.html">Bench</a> task needs separate review.</li>
      </ol>
      <div class="qf-actions"><a href="../community/index.html">Join the project →</a>
      <a href="../progress/index.html">Check textbook progress</a>
      <a href="../ecosystem/index.html">Explore the ecosystem</a></div>
    </section>
    <footer>Inspired by the way <a href="https://colombo-frontier.github.io/">Colombo</a> connects
    open questions, bounds and evidence
    (<a href="https://arxiv.org/abs/2611.23080v2">paper v2</a> ·
    <a href="https://github.com/Colombo-frontier/Colombo_Code/tree/34cb2f84bdc760f00467d41b8fd6f761c1cdadf7">code snapshot</a>).
    The quantum results and comparison models here come from QuantumComputinglib.</footer>
    </div>"""


def publish(root, catalog, declarations, graph_ids, report, context):
    data = project(load(root / "data/example-cases.json")["cases"], catalog,
                   load(WEB / "curriculum-parts.json")["parts"], context["commit"], declarations, graph_ids)
    complete_angle_note(root, declarations)
    (root / INDEX).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for asset in ASSETS:
        shutil.copyfile(WEB / "static" / asset, root / "static" / asset)
    title = "Quantum research frontiers"
    page = site.page_template(title=title, route="frontiers/", current="frontiers/",
                              body=render(data, declarations, context), coverage=report["coverage"],
                              gate=report["leanGate"], context=context,
                              extra_styles=("static/" + ASSETS[0],), extra_scripts=("static/" + ASSETS[1],))
    site.write_page(root, "frontiers/", page)
    return dict(type="page", kind="research", title=title, url="frontiers/index.html",
                summary="Browse quantum circuit costs, open research questions and textbook plans. "
                        "Robin, Hermite and conditional-mass preparation.")


def check(root, catalog):
    declarations = {d["fullName"]: d for d in load(root / "library/declarations.json")["declarations"]}
    graph_ids = {n["id"] for n in load(root / "data/lean-graph.json")["nodes"]}
    report = load(root / "build-report.json")
    expected = project(load(root / "data/example-cases.json")["cases"], catalog,
                       load(WEB / "curriculum-parts.json")["parts"], report["commit"], declarations, graph_ids)
    if not report["leanGate"]["passed"] or report["leanGate"]["commit"] != report["commit"] or load(root / INDEX) != expected:
        raise ValueError("Stale frontier projection or Lean gate")
    complete_angle_note(root, declarations, check=True)
    for asset in ASSETS:
        if (root / "static" / asset).read_bytes() != (WEB / "static" / asset).read_bytes():
            raise ValueError("Stale frontier asset: " + asset)
    page = (root / "frontiers/index.html").read_text(encoding="utf-8")
    for entry in expected["records"]:
        key = entry["id"]
        path, _, fragment = entry["path"].partition("#")
        if page.count(f'id="{key}"') != 1 or not (root / path).is_file():
            raise ValueError("Missing or duplicate frontier destination: " + key)
        if fragment and f'id="{fragment}"' not in (root / path).read_text(encoding="utf-8"):
            raise ValueError("Missing syllabus anchor: " + key)
        if entry["kind"] == "question" and not (root / f"data/research/{key}-packet.json").is_file():
            raise ValueError("Missing research packet: " + key)
