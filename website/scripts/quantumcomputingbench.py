#!/usr/bin/env python3
"""Publish one hierarchical reader over the evidence-qualified shared QA cores."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
import sys
import tempfile
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path, PurePosixPath
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
B = ROOT / "benchmarks/quantumcomputingbench"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(B / "src"))
from qcb_core import digest, read_json, write_json
from qcb_curriculum import load_catalog, reader_source_digest, stable_readiness
from qcb_integrity import text_sha
from qcb_textbook_policy import public_reader_item

HUB = "quantumcomputingbench/"
REPO = "https://github.com/DakeBU/QuantumComputinglib-QuantumComputingBench"
SOURCE_COMMIT = "86b9e677566498da04faebcf4e5ed57f177c6bb1"
TRACKS = ("non-lean", "lean")


def esc(value):
    return html.escape(str(value), quote=True)


def prose(value):
    """Render source-bound mathematics without changing the underlying QA record."""
    from website.scripts.qcb_math import render_prose
    return render_prose(value)


def title_of(topic):
    return topic.removeprefix("planned_").replace("_", " ").title()


def section(title, content, anchor):
    return f'<section class="qcb-section" id="{esc(anchor)}"><h2>{esc(title)}</h2>{content}</section>'


def disclosure(title, content, anchor):
    return (f'<details class="qcb-disclosure" id="{esc(anchor)}"><summary>{esc(title)}</summary>'
            '<div class="qcb-details-content tex2jax_ignore" data-qcb-math-deferred>' + content + '</div></details>')


def reader_sources(provider=None):
    if provider is None:
        return reader_source_digest()
    from website.scripts.qcb_current_reader import checked_identity, DISPATCH_FILES
    return digest({"reader_sources": reader_source_digest(), "qualification": checked_identity(provider),
                   "dispatch_sources_lf": {path: text_sha(ROOT / path) for path in DISPATCH_FILES}})


def presentation_contract():
    paths = ("website/scripts/qcb_math.py", "website/static/qcb-math.css",
             "website/scripts/qcb_expert.py", "website/static/qcb-expert.css", "website/static/qcb-expert.js",
             "website/scripts/qcb_benchmark_center.py", "website/scripts/qcb_api_results.py",
             "website/scripts/qcb_api_evidence.py", "website/scripts/qcb_proof_finder.py",
             "benchmarks/quantumcomputingbench/src/qcb_proof_paths.py",
             "benchmarks/quantumcomputingbench/src/qcb_api_eval.py", "benchmarks/quantumcomputingbench/src/qcb_bench_runtime.py",
             "website/scripts/qcb_navigation.py", "website/static/quantumcomputingbench.css", "website/static/quantumcomputingbench.js",
             "website/scripts/qcb_lean_reader.py", "website/scripts/qcb_lean_qa_reader.py",
             "website/scripts/qcb_linear_circuit_reader.py", "website/scripts/qcb_circuit_basics_reader.py",
             "website/scripts/qcb_assessment_reader.py", "benchmarks/quantumcomputingbench/src/qcb_assessment_bank.py",
             "benchmarks/quantumcomputingbench/src/qcb_assessment_protocol.py", "benchmarks/quantumcomputingbench/scripts/assessment.py",
             "benchmarks/quantumcomputingbench/tracks/lean/assessment-v2/seal.json",
             "benchmarks/quantumcomputingbench/reports/assessment-v2/qualification.json",
             "benchmarks/quantumcomputingbench/reports/assessment-v2/software-checks.json",
             "benchmarks/quantumcomputingbench/src/qcb_assessment_v3.py",
             "benchmarks/quantumcomputingbench/src/qcb_assessment_v3_reference.py",
             "benchmarks/quantumcomputingbench/src/qcb_assessment_training.py",
             "benchmarks/quantumcomputingbench/scripts/assessment_v3.py",
             "benchmarks/quantumcomputingbench/tracks/lean/assessment-v3/seal.json",
             "benchmarks/quantumcomputingbench/tracks/lean/assessment-v3/training-profiles.json",
             "benchmarks/quantumcomputingbench/reports/assessment-v3/qualification.json",
             "benchmarks/quantumcomputingbench/reports/assessment-v3/software-checks.json",
             "website/scripts/qcb_lean_downloads.py", "benchmarks/quantumcomputingbench/src/qcb_course_training.py",
             "benchmarks/quantumcomputingbench/src/qcb_course_registry.py", "benchmarks/quantumcomputingbench/scripts/lean_training.py",
             "website/scripts/reader_hierarchy.py", "website/scripts/qcb_hierarchy_browser.py",
             "website/scripts/qcb_workbook_reader.py", "benchmarks/quantumcomputingbench/src/qcb_nonlean_workbook.py",
             "website/scripts/qcb_nonlean_browser.py", "benchmarks/quantumcomputingbench/src/qcb_workbook_geometry.py",
             "benchmarks/quantumcomputingbench/reports/nonlean-intake-20261104/reader-comparison.json",
             "benchmarks/quantumcomputingbench/reports/nonlean-intake-20261109/intake.json",
             "benchmarks/quantumcomputingbench/reports/nonlean-intake-20261114/intake.json",
             "website/scripts/qcb_ecosystem_browser.py",
             "benchmarks/quantumcomputingbench/scripts/bench.py",
             "benchmarks/quantumcomputingbench/reports/ecosystem-v1/math-notation-review.json")
    sources = {p: text_sha(ROOT / p) for p in paths}
    return {"schema_version": "qcb.reader_presentation.v1", "sources_lf": sources, "digest": digest(sources)}


def math_notation_contract(catalog_hash):
    from website.scripts.qcb_math import _QUESTION_COMPANIONS, notation_source_bindings
    review = read_json(B / "reports/ecosystem-v1/math-notation-review.json")
    bindings = notation_source_bindings()
    rows = review.get("per_item_review", [])
    if (review.get("schema_version") != "qcb.math_notation_semantic_review.v1"
            or review.get("catalog_hash") != catalog_hash
            or review.get("notation_source_bindings") != bindings
            or review.get("notation_source_bindings_digest") != digest(bindings)
            or review.get("notation_annotations_digest") != digest(_QUESTION_COMPANIONS)
            or len(rows) != len(bindings) or {r["record_id"] for r in rows} != set(bindings)
            or any(r["verdict"] != "accepted_notation_excerpt"
                   or r["extra_assumptions_introduced"] is not False
                   or r["source_claim_replaced"] is not False
                   or r["gold_verdict_counterexample_or_repair_inserted"] is not False for r in rows)):
        raise ValueError("question notation changed without its bound mathematical review")
    return {"review_digest": digest(review), "annotations_digest": digest(_QUESTION_COMPANIONS),
            "reviewed_notation_excerpts": len(rows), "human_expert_approval": review["human_expert_approval"]}


def environment_record(registry):
    source = ROOT / "_out/qcb-container-smoke/public-summary.json"
    if not source.exists():
        return {"schema_version": "qcb.portable_environment_smoke.v1", "execution_status": "not_run", "passed": None,
                "registry_hash": registry["registry_hash"], "source_commit": registry["source_commit"],
                "model_performance_measured": False}
    record = read_json(source)
    if (record.get("schema_version") != "qcb.portable_environment_smoke.v1" or record.get("passed") is not True
            or record.get("execution_status") != "passed" or record.get("registry_hash") != registry["registry_hash"]
            or record.get("source_commit") != registry["source_commit"]
            or record.get("student_workspace_verified") is not True or record.get("oracle_decision_accuracy") != 1
            or record.get("wrong_decision_accuracy") != 0 or record.get("not_run_decision_accuracy") != 0
            or record.get("tampered_task_rejected") is not True or record.get("model_performance_measured") is not False):
        raise ValueError("portable environment evidence does not match the actual registry or controls")
    return record


COURSE_LABELS = {
    "sp-009": "From real core rows to complex isometries",
    "be-105": "Normalization and a planar rotation",
    "be-107": "Unitary operators with controlled blocks",
    "be-109": "Tensor lifts across three registers",
    "la-102": "Row rotations and determinants",
    "sp-005": "Norms under a last-bit marginal",
    "sp-007": "Sequential amplitudes and transfer contractions",
    "sp-008": "Probability along a sequential preparation",
    "sp-114": "Polynomial arrays and rank factorization",
    "be-106": "Amplitude readout and its domain",
    "be-112": "LCU composition and inverse requirements",
    "sp-113": "A conditioning anchor and the normalizer",
    "sp-120": "A cutoff search and its exact-real cost",
    "be-110": "Controlled permutations and their inverses",
    "be-111": "Permutation matrices and circuit chronology",
    "sp-104": "Two-point polynomial interpolation",
    "sp-101": "Taylor data and prescribed derivatives",
    "be-102": "Reversible arithmetic with clean and dirty work",
    "sp-110": "Restricting Bernstein coefficients to an interval",
    "be-101": "An XOR loader and two-step cancellation",
    "be-104": "Compiler correctness with an explicit phase ledger",
    "be-011": "Repair the phase cancellation",
    "la-019": "When is a tensor sum Hermitian?",
    "la-006": "Preserve columns, fix orientation",
    "la-013": "Rename wires, preserve circuit meaning",
    "la-004": "Register layout and block projection",
    "la-007": "Linearity on a two-term state",
    "la-017": "Reversible controlled flips",
    "la-018": "When control and target overlap",
}
COURSE_BANDS = {
    "D0": ("Read the contract", "Identify the objects, dimensions, register order and assumptions before proving anything. This is a knowledge facet of the same questions, not another set of questions."),
    "D1": ("Understand and apply", "Translate a mathematical statement faithfully and select a disclosed library interface."),
    "D2": ("Construct locally", "Work through matrix entries, finite sums, polynomial coefficients or a concrete reversible action."),
    "D3": ("Connect interfaces", "Combine several mathematical ingredients, preserving every required assumption at the join."),
    "D4": ("Control a whole family", "Use induction, invariants or a global degree argument to handle a parameterized family."),
}


@lru_cache(maxsize=1)
def _historical_course_reader():
    """A separate, qualified sidecar; never mutate canonical formal admissions."""
    sys.path.insert(0, str(B / "scripts"))
    from lean_course_v7 import load_course
    plan, views, _, _, report = load_course()
    return plan, views, report


def course_reader(provider=None):
    return _historical_course_reader() if provider is None else provider.course_reader()


DIAGNOSTIC_CLUSTERS = {
    "state_core_isometry_and_mass": (
        "Core orientation, mass and isometry",
        "Track the input bond and the output registers through statements about mass, normalization and matrix orientation.",
        "ᵀ denotes transpose, † denotes conjugate transpose, and I_l is the identity on l coordinates. Old bond, physical bit and new bond name distinct index registers.",
        ("Mass and normalization", "Changing output order", "Operators on the output space")),
    "state_marginal_norm_and_linearity": (
        "Marginal amplitudes and linearity",
        "Compare an amplitude table with its last-bit marginal, checking both the norm statement and the proposed linear action.",
        "An n-bit prefix b records all but the last wire; (b,v) appends the bit v. The square root is the nonnegative real square root.",
        ("A last-bit marginal",)),
    "controlled_permutation_semantics": (
        "Controlled permutations and register order",
        "Follow the selector and coefficient through basis relabeling, inverse maps and chronological composition.",
        "For k=(x,(c,s)), k.1=x, k.2.1=c and k.2.2=s. A matrix entry uses an output row and an input column. The stated column-vector convention fixes how matrix products act.",
        ("Relabeling a controlled register", "A selector and its inverse", "Chronological composition")),
    "hermite_endpoint_multiplicity": (
        "Endpoint jets and the degree boundary",
        "Compare matching endpoint derivative data under two different degree budgets.",
        "Derivative order zero means the polynomial itself. Higher orders are ordinary repeated derivatives. Each degree bound applies separately to p and q.",
        ("Two degree budgets",)),
}


def diagnostic_reader(provider=None):
    """Requalify the actual public cohort on every publication/check, without cache."""
    from qcb_learning_reference import qualify
    from qcb_learning_validity import load_cohort
    if provider is None:
        packet, _ = load_cohort()
        qualification = qualify(packet)
    else:
        packet, qualification = provider.diagnostic_reader()
    if (qualification.get("status") != "PUBLIC_SEMANTIC_REFERENCE_PILOT_QUALIFIED"
            or qualification.get("cohort_digest") != digest(packet)
            or qualification.get("formal_coverage") != "decision_polarity_only"
            or qualification.get("actual_model_performance_measured") is not False
            or qualification.get("learning_gain") is not None or qualification.get("hidden_holdout") is not False
            or qualification.get("canonical_admissions_changed") is not False):
        raise ValueError("diagnostic reader requires the actual content-bound reference qualification")
    if {p["cluster_id"] for p in packet["probes"]} != set(DIAGNOSTIC_CLUSTERS):
        raise ValueError("diagnostic reader cluster coverage needs an explicit editorial update")
    return packet, qualification


def diagnostic_source_link(path, publication_commit, label=None):
    """Only the publication context supplies source revisions; never use main."""
    relative = PurePosixPath(path)
    if (relative.is_absolute() or ".." in relative.parts or "\\" in path or ":" in path):
        raise ValueError("diagnostic source links must be repository-relative paths")
    label = label or path
    if not isinstance(publication_commit, str) or not re.fullmatch(r"[0-9a-f]{40}", publication_commit):
        return '<span>' + esc(label) + ' (publication source link unavailable)</span>'
    url = REPO + '/blob/' + publication_commit + '/' + quote(path, safe='/')
    return '<a href="' + esc(url) + '">' + esc(label) + '</a>'


def diagnostic_manifest(packet, qualification, publication_commit):
    return {"schema_version": "qcb.public_semantic_diagnostics.v1", "cohort_id": packet["cohort_id"],
            "cohort_digest": digest(packet), "reference_receipt_digest": qualification["reference_receipt_digest"],
            "qualification": qualification["status"], "source_commit": publication_commit,
            "reader_renderer_sha256_lf": text_sha(Path(__file__)),
            "diagnostic_candidates": len(packet["probes"]),
            "contrast_pairs": len({p["pair_id"] for p in packet["probes"]}),
            "clusters": dict(Counter(p["cluster_id"] for p in packet["probes"])),
            "reference_replay_count": qualification["reference_replay_count"],
            "formal_coverage": "decision_polarity_only", "admission": "candidate_not_counted",
            "new_canonical_core_ids": 0, "new_canonical_lean_admissions": 0, "new_course_companions": 0,
            "hidden_holdout": False, "model_performance_measured": False, "learning_gain": None,
            "routes": [HUB + "diagnostics/index.html"] + [HUB + "diagnostics/" + key + "/index.html" for key in DIAGNOSTIC_CLUSTERS]}


def diagnostic_evidence(packet, qualification, publication_commit):
    base = 'benchmarks/quantumcomputingbench/'
    paths = ((base + 'tracks/lean/learning-validity/v1/cohort.json', 'Exact candidate questions, answers and rubrics'),
             (base + 'reports/learning-validity-v1/decoder.json', 'Independent formal-statement reconstruction'),
             (base + 'reports/learning-validity-v1/source-comparison.json', 'Distinct source-aware semantic comparison'),
             (base + 'reports/learning-validity-v1/answer-review.json', 'Independent explanation and rubric review'),
             (base + 'reports/learning-validity-v1/reference-checks.json', 'Actual authored Lean reference receipt'))
    body = '<p>The authored Lean reference batch checks the decision target P or ¬P, including fresh final-root replays. It covers the decision polarity only. The explanatory answer and rubric have separate content-bound mathematical review; a compiled root does not certify every explanatory sentence or proposed repair.</p>'
    body += '<p>Authoring and review are AI-assisted. Recorded distinct reviewers and exact hashes establish provenance; they do not authenticate real-world independence or imply human expert approval. No model evaluation is needed to read this public reference pilot.</p><ul>'
    body += ''.join('<li>' + diagnostic_source_link(path, publication_commit, label) + '</li>' for path, label in paths) + '</ul>'
    body += '<p>Cohort SHA-256: <code>' + esc(digest(packet)) + '</code><br>Reference receipt SHA-256: <code>' + esc(qualification["reference_receipt_digest"]) + '</code><br>Actual reference checks: ' + esc(qualification["reference_replay_count"]) + '.</p>'
    source_revision = publication_commit
    if packet.get("library_revision") == "32a5cc29db08839cd2429e0d60ad3a386c4223d7":
        source_revision = packet["library_revision"]
        current_path = 'reports/lean-433-integration-20261201/fresh-reference-evidence/001/index.json'
        body += '<p>The review links above retain the historical cohort and failed predecessor references. The displayed proof-only successors and current Lean 4.33 checks are separately bound in ' + diagnostic_source_link(current_path, publication_commit, 'the current reference evidence inventory') + '. Recorded source/sequence consistency is not execution authentication or a model score.</p>'
    body += '<h3>Bound library sources</h3><ul>' + ''.join('<li>' + diagnostic_source_link(s["path"], source_revision) + '<br><small>Source SHA-256 (LF): <code>' + esc(s["sha256_lf"]) + '</code></small></li>' for s in packet["source_bindings"]) + '</ul>'
    return disclosure("Sources, independent review and actual reference evidence", body, "diagnostic-evidence")


def diagnostic_probe_body(probe, number, packet, expert_index=None):
    from qcb_learning_validity import challenge_task

    from website.scripts.qcb_math import question_equations
    anchor = 'probe-' + probe["probe_id"]
    body = '<article class="qcb-part" id="' + esc(anchor) + '" data-qcb-diagnostic="' + esc(probe["probe_id"]) + '"><h3>Question ' + str(number) + '</h3>'
    body += '<p class="qcb-meta">Candidate diagnostic · provisional ' + esc(probe["difficulty"]["band"]) + ' · ' + esc(probe["reasoning_kind"].replace('_', ' ')) + ' · inherited split: ' + esc(probe["split"]) + '</p>'
    for field in ("assumptions", "conventions"):
        body += '<h4>' + field.title() + '</h4><ul data-qcb-diagnostic-' + field + '>' + ''.join('<li>' + prose(value) + '</li>' for value in probe[field]) + '</ul>'
        if not probe[field]:
            body += '<p class="qcb-meta">None listed separately; all premises stated in the question still apply.</p>'
    body += '<div data-qcb-diagnostic-question>' + prose(probe["question"]) + '</div>'
    body += question_equations(probe["probe_id"], probe["question"])
    body += disclosure("Reference decision and mathematical explanation", '<p><strong>Reference decision: ' + esc(probe["gold"]["decision"]) + '</strong></p>' + prose(probe["gold"]["answer"]), 'answer-' + probe["probe_id"])
    rubric = '<ol>' + ''.join('<li>' + prose(row["criterion"]) + ' <small>(weight ' + esc(row["weight"]) + ')</small></li>' for row in probe["gold"]["rubric"]) + '</ol>'
    body += disclosure("Assessment rubric", rubric, 'rubric-' + probe["probe_id"])
    # The same evaluator-owned construction used by reference qualification.
    task = challenge_task(probe, probe["gold"]["decision"], snapshot_id=packet["snapshot_id"], library_revision=packet["library_revision"])
    formal = '<p>Optional Lean syntax. The exact checked target is P or ¬P according to the reference decision. This certificate covers polarity, not the complete explanation, witness, repair or physical/resource interpretation.</p><p>Imports: <code>' + esc(', '.join(task["imports"])) + '</code>.</p>'
    formal += '<pre><code data-qcb-diagnostic-target>' + esc(task["nodes"][0]["target"]) + '</code></pre>'
    formal += disclosure("Fixed authored reference proof", '<pre><code>' + esc(probe["gold"]["reference_proof"]) + '</code></pre>', 'proof-' + probe["probe_id"])
    body += disclosure("Optional Lean target and polarity certificate", formal, 'formal-' + probe["probe_id"])
    provenance = '<p>Separate candidate contract; no new canonical core or Lean admission is created. Parent contract bindings:</p><ul>'
    for core in probe["parent_core_ids"]:
        provenance += '<li><a href="../../cores/' + esc(core) + '/index.html">' + esc(core) + '</a> · <code>' + esc(probe["parent_contracts"][core]) + '</code></li>'
    provenance += '</ul><p>Exact source declaration anchors:</p><ul>' + ''.join('<li><code>' + esc(node) + '</code></li>' for node in probe["source_nodes"]) + '</ul>'
    provenance += '<p>Provisional construction-band rationale: ' + esc(probe["difficulty"]["rationale"]) + ' This is not measured model difficulty.</p>'
    body += disclosure("Parent contracts and source anchors", provenance, 'parents-' + probe["probe_id"])
    if expert_index is not None:
        from website.scripts.qcb_expert import diagnostic_panel
        body += diagnostic_panel(probe["probe_id"], expert_index)
    return body + '</article>'


def diagnostic_cluster_body(packet, cluster, expert_index=None):
    rows = [p for p in packet["probes"] if p["cluster_id"] == cluster]
    pair_ids = list(dict.fromkeys(p["pair_id"] for p in rows))
    labels = DIAGNOSTIC_CLUSTERS[cluster][3]
    if len(pair_ids) != len(labels):
        raise ValueError("diagnostic contrast hierarchy needs an explicit editorial update")
    body = '<p class="qcb-status-line">Public diagnostic questions · provisional construction levels · answers and formal companions folded.</p>'
    body += section("Reading the notation", prose(DIAGNOSTIC_CLUSTERS[cluster][2]), "notation")
    number = 0
    for pair, label in zip(pair_ids, labels):
        content = ''
        for probe in rows:
            if probe["pair_id"] == pair:
                number += 1
                content += diagnostic_probe_body(probe, number, packet, expert_index)
        body += section(label, content, 'contrast-' + pair)
    return body


def publish_diagnostics(write, intro, packet, qualification, publication_commit, expert_index=None):
    manifest = diagnostic_manifest(packet, qualification, publication_commit)
    body = intro("Reason about quantum contracts", "Read each proposition, decide whether it follows from exactly the supplied assumptions, then explain your reasoning or give a precise counterexample. The mathematics is readable without Lean.")
    body += '<p><a href="../index.html">Exercise book</a> / Semantic diagnostics · <a href="../non-lean/index.html">Mathematical path</a> · <a href="../lean/index.html">Lean path</a></p>'
    body += '<p class="qcb-status-line">' + str(manifest["diagnostic_candidates"]) + ' public candidate propositions · ' + str(manifest["contrast_pairs"]) + ' contrasts · reference mathematics and optional Lean evidence.</p>'
    body += section("Attempt the question before inspecting evidence", '<ol><li>Read every assumption and convention, including dimensions and empty cases.</li><li>Decide whether the exact proposition holds. An invalid statement needs a precise witness; distinguish any repaired claim from the original.</li><li>Open the folded mathematical reference and rubric to compare the argument.</li><li>Inspect the optional Lean target to see exactly which polarity is certified.</li></ol><p>D1–D4 describe provisional construction routes, not measured model difficulty. Existing train/dev/public-test source splits stay visible. Contrasted statements are not interchangeable fresh pre/post forms.</p>', "reading")
    cards = '<div class="qcb-grid">'
    for key, (title, description, _, _) in DIAGNOSTIC_CLUSTERS.items():
        cards += '<article class="qcb-card"><h3><a href="' + key + '/index.html">' + esc(title) + '</a></h3>' + prose(description) + '<p>' + str(manifest["clusters"][key]) + ' candidate propositions</p></article>'
    body += section("Four mathematical themes", cards + '</div>', "themes")
    body += diagnostic_evidence(packet, qualification, publication_commit)
    write(HUB + "diagnostics/", "Public quantum-semantic diagnostics", body + '</div>', "Public candidate propositions about quantum assumptions, representation, composition and boundary cases; separate reference evidence, no new canonical admissions.")
    for key, (title, description, _, _) in DIAGNOSTIC_CLUSTERS.items():
        body = intro(title, description)
        body += '<p><a href="../index.html">All diagnostic themes</a> · <a href="../../non-lean/index.html">Mathematical path</a> · <a href="../../lean/index.html">Lean path</a></p>'
        body += diagnostic_cluster_body(packet, key, expert_index) + diagnostic_evidence(packet, qualification, publication_commit)
        write(HUB + "diagnostics/" + key + "/", title + " · public diagnostics", body + '</div>', description + " Public candidate questions; reference answers and exact polarity certificates are folded.")
    return manifest


def check_diagnostic_pages(root, packet, qualification, manifest, expert_index=None):
    if manifest.get("public_semantic_diagnostics") != diagnostic_manifest(packet, qualification, manifest["source_commit"]):
        raise ValueError("diagnostic projection has stale cohort, receipt, source or counting bindings")
    index = (root / HUB / "diagnostics/index.html").read_text(encoding="utf-8")
    if (diagnostic_evidence(packet, qualification, manifest["source_commit"]) not in index
            or any('href="' + key + '/index.html"' not in index for key in DIAGNOSTIC_CLUSTERS)):
        raise ValueError("diagnostic index lost its evidence binding or theme hierarchy")
    for key in DIAGNOSTIC_CLUSTERS:
        page = (root / HUB / "diagnostics" / key / "index.html").read_text(encoding="utf-8")
        if diagnostic_cluster_body(packet, key, expert_index) not in page:
            raise ValueError("diagnostic question, premises, closed answer or exact formal projection changed")
        if diagnostic_evidence(packet, qualification, manifest["source_commit"]) not in page:
            raise ValueError("diagnostic source/evidence projection changed")


def course_label(core_id):
    key = core_id.removeprefix("qcb-core-")
    return COURSE_LABELS.get(key, key.upper())


def course_cards(entries, prefix, views):
    cards = []
    for entry in entries:
        core_id = entry["core_id"]
        band = entry["difficulty"]["construction_band"]
        cards.append('<article class="qcb-card"><p class="eyebrow">' + esc(band + ' · ' + core_id.removeprefix('qcb-core-').upper()) + '</p><h3><a href="' + prefix + HUB + 'cores/' + core_id + '/index.html">' + esc(course_label(core_id)) + '</a></h3><p>' + esc(entry["difficulty"]["rationale"]) + '</p><p class="qcb-meta">' + esc(entry["split"]) + ' · ' + str(entry["topology"]["obligation_nodes"]) + ' supplied obligations</p><a href="' + prefix + HUB + 'cores/' + core_id + '/index.html#course">Inspect the course companion</a></article>')
    return '<div class="qcb-grid">' + ''.join(cards) + '</div>'


def course_panel(core, prefix, publication_commit=None, provider=None):
    plan, views, _ = course_reader(provider)
    entry = next((e for e in plan["entries"] if e["core_id"] == core["core_id"]), None)
    if not entry:
        return ""
    task = views[entry["view_id"]]["task"]
    root = next(node for node in task["nodes"] if node["id"] == task["root_id"])
    body = '<h3>Formal target</h3><pre><code>' + esc(root["target"]) + '</code></pre>'
    scope = views[entry["view_id"]].get("formal_scope")
    if scope:
        body += '<p class="qcb-status-line"><strong>Formal coverage:</strong> ' + esc(scope.removeprefix("PARTIAL_WHOLE_QUESTION: ")) + '</p>'
    body += '<p><strong>' + esc(entry["difficulty"]["construction_band"] + ': ' + COURSE_BANDS[entry["difficulty"]["construction_band"]][0]) + '</strong>. ' + esc(entry["difficulty"]["rationale"]) + '</p>'
    body += '<p><a href="' + prefix + HUB + 'course/index.html">Follow the difficulty course</a> · <a href="' + prefix + HUB + 'reasoning/index.html">Understand these graph connections</a></p>'
    body += '<p><strong>Library shortcut:</strong> ' + esc(entry["difficulty"]["imported_shortcut"]) + '</p>'
    parents = entry["prerequisite_core_ids"]
    if parents:
        body += '<p>Suggested reading, not required theorem dependencies: ' + ', '.join('<a href="' + prefix + HUB + 'cores/' + p + '/index.html">' + esc(course_label(p)) + '</a>' for p in parents) + '.</p>'
    obligations = '<p>This map comes from the evaluator’s task. Each subgoal lists the earlier results supplied together. For Lean proof-term dependencies, inspect the proof itself.</p><ol class="qcb-obligations">'
    for node in task["nodes"]:
        obligations += '<li><code>' + esc(node["id"]) + '</code><p class="qcb-meta">' + ('Inputs: ' + esc(', '.join(node['depends_on'])) if node['depends_on'] else 'No preceding supplied obligation') + (' · final root' if node['id'] == task['root_id'] else '') + '</p><pre><code>' + esc(node["target"]) + '</code></pre></li>'
    obligations += '</ol><p>Imports: <code>' + esc(', '.join(task['imports'])) + '</code>. Both protocols use this supplied decomposition. The supplied-DAG protocol checks and reuses intermediate proofs.</p>'
    body += disclosure("Supplied subgoals and imports", obligations, "course-subgoals")
    evidence = '<p>Lean checked the fixed targets using authored references. See Sources and provenance for the natural-language review scope. The difficulty band describes the supplied route. Real-model scores and isolated candidate proof execution remain pending.</p>'
    if provider is not None:
        evidence += '<p>The original sealed course manifest is unchanged. Inspect the separately paired <a href="' + prefix + 'data/quantumcomputingbench/current-lean433-v1/course-plan.json">Lean 4.33 course plan</a>, <a href="' + prefix + 'data/quantumcomputingbench/current-lean433-v1/course-coverage.json">current reference coverage</a> and <a href="' + prefix + 'data/quantumcomputingbench/current-lean433-v1/release.json">release context</a>. Historical companion downloads retain their original epoch.</p>'
    elif publication_commit and re.fullmatch(r'[0-9a-f]{40}', publication_commit):
        base = REPO + '/tree/' + publication_commit + '/benchmarks/quantumcomputingbench/'
        evidence += '<p>Inspect the <a href="' + base + 'tracks/lean/curriculum/course-v7.json">cumulative course manifest</a> and <a href="' + prefix + 'data/quantumcomputingbench/lean-course-v7/coverage.json">qualified cohort identities</a>. Each earlier cohort retains its own execution commit and scope in the <a href="' + base + 'reports/">reference reports</a>.</p>'
    body += disclosure("Verification evidence", evidence, "course-evidence")
    return disclosure("Guided course and optional Lean obligations", body, "course")


def public_catalog(catalog):
    """Display agent identities as identities, never as apparent host paths.

    The catalog hash still binds the unmodified internal registry. This explicit,
    reversible display projection does not change the identities used by the
    independent-review checks, and does not exempt paths from the leak scanner.
    """
    projected = deepcopy(catalog)
    for collection in ("cores", "withheld_cores"):
        for core in projected.get(collection, []):
            identity = core.get("author_identity")
            if isinstance(identity, str) and re.fullmatch(r"/root(?:/[a-z0-9_]+)*", identity):
                core["author_identity"] = "agent-task:" + identity[1:]
    projected["public_projection"] = {
        "schema_version": "qcb.public_catalog_projection.v1",
        "catalog_hash_binds": "unmodified_internal_registry",
        "author_identity_encoding": "agent-task:root[/task...] represents /root[/task...]; other identities are unchanged",
    }
    return projected


def reader_item(item, provider=None):
    """Keep the original historical identity separate from privacy projection."""
    value = public_reader_item(item)
    if provider is None:
        return value
    identities = provider.item_identities
    row = identities[item["core_id"]]
    if value["source_item_digest"] != row["projection_digest"]:
        raise ValueError("reader item is not the exact admitted historical projection")
    return {**value, "source_item_digest": row["original_item_digest"],
            "projection_item_digest": row["projection_digest"], "contract_hash": row["contract_hash"],
            "source_item_digest_scope": "unmodified_historical_item_not_privacy_projection"}


def formal_warmups(provider=None):
    """Bind semantic review to exact fixed references, without admitting new cores."""
    if provider is not None:
        return provider.formal_warmups()
    review = read_json(B / "reports/textbook-v1/formal-view-review.json")
    for binding in review["file_bindings"]:
        if text_sha(ROOT / binding["path"]) != binding["sha256_lf"]:
            raise ValueError("formal view review is stale: " + binding["path"])
    raw = read_json(B / "data/authored/repairs-v3.json")
    records = raw if isinstance(raw, list) else raw["items"]
    by_key = {r["key"]: r for r in records}
    selected = []
    for row in review["reviews"]:
        item = by_key[row["key"]]
        if digest(item) != row["raw_record_digest"] or row["verdict"] != "accept":
            raise ValueError("formal warmup review does not match the exact record")
        selected.append((item, row))
    return selected


def graph_link(node, prefix, graph, live_ids):
    if node in live_ids:
        href = prefix + "lean-graph/index.html?focus=" + quote(node, safe="")
        return '<a data-qcb-graph href="' + esc(href) + '">' + esc(graph[node].get("label", node)) + '</a>'
    # A frozen planned/curated identity may not be a live declaration identity.
    return '<span>' + esc(graph[node].get("label", node)) + ' <small>(frozen curriculum anchor; see graph registry)</small></span>'


def source_list(item):
    rows = []
    for source in item.get("source_refs", []):
        path = source.get("path", "")
        relative = PurePosixPath(path)
        if path and not relative.is_absolute() and ".." not in relative.parts and "\\" not in path:
            href = REPO + "/blob/" + SOURCE_COMMIT + "/" + quote(path, safe="/")
            label = '<a href="' + esc(href) + '">' + esc(path) + '</a>'
        else:
            label = esc(path or "Source record")
        rows.append('<li>' + label + prose(source.get("anchor", "")) +
                    '<small>Source SHA-256: <code>' + esc(source.get("sha256", "not recorded")) +
                    '</code> · ' + esc(source.get("license", "license not recorded")) + '</small></li>')
    for source in item.get("primary_sources", []):
        url = source.get("url", "")
        label = source.get("title", source.get("id", "Primary source"))
        if urlsplit(url).scheme in {"http", "https"}:
            label = '<a href="' + esc(url) + '">' + esc(label) + '</a>'
        else:
            label = esc(label)
        rows.append('<li>' + label + prose(source.get("anchor", source.get("section", ""))) + '</li>')
    return '<ul class="qcb-sources">' + "".join(rows) + '</ul>'


def core_body(core, item, catalog, graph, live_ids, prefix, publication_commit=None, expert_index=None, provider=None):
    from website.scripts.qcb_math import question_equations
    from website.scripts.qcb_navigation import exercise_contents
    part = next(p for p in catalog["parts"] if p["id"] == core["part"])
    parent = prefix + HUB + "non-lean/" + part["id"] + "/" + core["topic"] + "/index.html"
    body = '<article class="qcb-reader"><p class="qcb-breadcrumb"><a href="' + esc(parent) + '">' + esc(part["title"]) + ' / ' + esc(title_of(core["topic"])) + '</a></p>'
    body += '<p class="eyebrow">' + esc(title_of(core["topic"])) + '</p><h1>Exercise ' + esc(core["core_id"].removeprefix("qcb-core-").upper()) + '</h1>'
    body += '<p class="qcb-meta">' + esc(item["difficulty"]["level"]) + ' · ' + esc(item["task_kind"]) + ' · ' + esc(core["split"]) + '</p>'
    if core["core_id"].removeprefix("qcb-core-") in COURSE_LABELS:
        body += '<p class="qcb-deck">' + esc(course_label(core["core_id"])) + '</p><p class="qcb-meta"><a href="' + prefix + HUB + 'course/index.html">Guided course</a> · <a href="#course">Optional course companion</a></p>'
    review_status = ('Explicit question version ' + str(core["question_version"]) + ' with distinct contract-change review; the predecessor question is not equivalent current gold. Core, family and split are retained.' if core.get("question_successor") else
                    'Additive answer successor with distinct content-bound review; historical rejected answer retained only for audit.' if core.get("textbook_successor") else
                    'Current content-bound mathematical second pass accepted.' if core.get("editorial_second_pass") == "content_bound_review_accepted" else
                    'Inherited reviews only; a current content-bound mathematical second pass remains pending.')
    course = course_panel(core, prefix, publication_commit, provider)
    links = [('assumptions', 'Set-up'), ('question', 'Question'), ('solution', 'Solution'), ('rubric', 'Scoring')]
    if course:
        links.append(('course', 'Lean proof route'))
    elif 'lean' in core['views']:
        links.append(('lean', 'Lean statement'))
    links.append(('graph', 'Lean Graph'))
    body += exercise_contents(links)
    premises = ''.join('<h3>' + title + '</h3><ul data-qcb-active-' + field + '>' + ''.join(
        '<li>' + prose(s) + '</li>' for s in item[field]) + '</ul>'
        for field, title in (('assumptions', 'Assumptions'), ('conventions', 'Notation and conventions')) if item[field])
    body += section("Assumptions and conventions", premises, "assumptions")
    if core.get("question_successor"):
        body += '<p class="qcb-boundary" data-qcb-question-version="' + esc(core["question_version"]) + '">This question explicitly revises its historical contract. A Lean companion must bind the current contract hash, not the predecessor hash. This is one reserved core, not two exercises.</p>'
        if "conventions" in core["question_successor"]["changed_contract_fields"]:
            body += '<p class="qcb-boundary" data-qcb-convention-revision="2">The conventions above are the current premises. The superseded convention list is retained in the revision audit below, not as active assumptions. A question may quote a historical claim to assess or refute it.</p>'
        if "assumptions" in core["question_successor"]["changed_contract_fields"]:
            body += '<p class="qcb-boundary" data-qcb-assumption-revision="2">The assumptions above are the current premises. The superseded assumptions are retained in the folded historical audit, not as current premises. This is an explicit correction, not an equivalent restatement.</p>'
    body += section("Question", prose(item["question"]) + question_equations(core["core_id"], item["question"]), "question")
    roadmap = '<ol>' + "".join('<li>' + prose(s["claim"]) + '</li>' for s in item["semantic_steps"]) + '</ol>'
    body += disclosure("Hint: mathematical route", prose(core["title"]) + roadmap, "hint")
    body += disclosure("Reference solution", prose(item["reference_answer"]), "solution")
    rubric = '<ol>' + "".join('<li>' + prose(r["criterion"]) + ' <small>(' + esc(r["weight"]) + ' weight)</small></li>' for r in item["rubric"]) + '</ol>'
    body += disclosure("Assessment rubric", rubric, "rubric")
    body += course
    if expert_index is not None:
        from website.scripts.qcb_expert import expert_panel, graph_summary
        body += disclosure("Location in the Lean graph", graph_summary(core["core_id"], expert_index, prefix), "graph")
        body += expert_panel(core["core_id"], expert_index, prefix)
    else:
        body += disclosure("Graph-grounded prerequisites", '<p>Support/source anchors:</p><ul>' + "".join('<li>' + graph_link(n, prefix, graph, live_ids) + '</li>' for n in dict.fromkeys(core["target_nodes"] + core["supporting_nodes"])) + '</ul>', "graph")
    formal = core["views"].get("lean")
    if formal:
        formal_body = '<p class="qcb-boundary">Exact formal conclusion: independently decoded and compared with this question, then checked with the fixed reference in Lean. This is a library-lemma application, not a deep proof-search result. The kernel does not certify every sentence of the natural-language explanation.</p>'
        formal_body += '<pre><code>' + esc(json.dumps(formal["formal_context"], ensure_ascii=False, indent=2)) + '</code></pre>'
        formal_body += disclosure("Fixed reference proof", '<pre><code>' + esc(formal["reference_proof"]) + '</code></pre>', "lean-reference")
        formal_body += prose(formal["boundary"]) + '<p>Execution class: trusted local reference; not isolated model-output evaluation. The same core, family and split apply to both views.</p>'
        if publication_commit and re.fullmatch(r'[0-9a-f]{40}', publication_commit):
            formal_body += '<p>Source-blind reconstruction, distinct comparison and actual reference receipts: <a href="' + REPO + '/tree/' + publication_commit + '/benchmarks/quantumcomputingbench/' + esc(formal["evidence_directory"]) + '">inspect the evidence records</a>.</p>'
    else:
        formal_body = '<p>No aligned Lean view has been admitted for this native core in this textbook checkpoint. This is not a claim that the underlying mathematics lacks a formal proof. Contributions must preserve this exact target contract and split.</p>'
    formal_body += '<p><a href="' + prefix + HUB + 'lean/index.html">Read the Lean track and existing diagnostic warmups</a></p>'
    body += disclosure("Lean view and evidence boundary", formal_body, "lean")
    body += disclosure("Sources and provenance", '<p>Source relation: ' + esc(core["evidence_relation"].replace("_", " ")) + '.</p><p>' + esc(review_status) + ' No new Lean verification is claimed for this NL view.</p>' + source_list(item) + '<p>Contract: <code>' + esc(core["contract_hash"]) + '</code></p><p>Item digest: <code>' + esc(core["item_digest"]) + '</code></p><p>Graph snapshot: <code>' + esc(core["snapshot_id"]) + '</code></p><p>Authored support steps: ' + str(core["semantic_steps"]) + '. This is not measured graph distance or model difficulty.</p>', "sources")
    if core.get("textbook_successor"):
        body += disclosure("Answer revision lineage", prose(json.dumps(core["textbook_successor"], indent=2)), "revision")
    if core.get("question_successor"):
        lineage = core["question_successor"]
        revision_body = ""
        if "conventions" in lineage["changed_contract_fields"]:
            for title, key in (("Historical conventions (audit only)", "original_conventions"),
                               ("Current conventions", "current_conventions")):
                revision_body += '<h3>' + title + '</h3><ul data-qcb-' + key + '>' + ''.join(
                    '<li>' + prose(s) + '</li>' for s in lineage[key]) + '</ul>'
        if "assumptions" in lineage["changed_contract_fields"]:
            for title, key in (("Historical assumptions (audit only)", "original_assumptions"),
                               ("Current assumptions", "current_assumptions")):
                revision_body += '<h3>' + title + '</h3><ul data-qcb-' + key + '>' + ''.join(
                    '<li>' + prose(s) + '</li>' for s in lineage[key]) + '</ul>'
        body += disclosure("Question revision lineage", revision_body + prose(json.dumps(lineage, indent=2)), "revision")
    return body + '</article>'


def exercise_cards(cores, prefix, items, track="non-lean"):
    content = '<div class="qcb-grid">'
    for c in cores:
        href = prefix + HUB + "cores/" + c["core_id"] + "/index.html"
        if track == "lean":
            href += "#lean"
        question = items[c["core_id"]]["question"]
        label = (' · aligned Lean reference checked' if "lean" in c["views"] else ' · formal view pending') if track == "lean" else ''
        preview = disclosure('Preview question', prose(question), 'preview-' + c['core_id'])
        content += '<article class="qcb-card" data-qcb-card data-qcb-search="' + esc(c["core_id"] + ' ' + c["topic"] + ' ' + c["evidence_relation"] + ' ' + question) + '"><p class="qcb-meta">' + esc(c["split"]) + ' · ' + esc(items[c["core_id"]]["task_kind"]) + esc(label) + '</p><h3><a href="' + esc(href) + '">Exercise ' + esc(c["core_id"].removeprefix("qcb-core-").upper()) + '</a></h3>' + preview + '</article>'
    return content + '</div>'


def filters():
    return '<div class="qcb-filter" data-qcb-controls hidden><label for="qcb-query">Find an exercise (questions and topics, not solutions)</label><input id="qcb-query" data-qcb-query type="search" autocomplete="off"><p data-qcb-count role="status" aria-live="polite"></p></div>'


def publish_course(write, intro, plan, views, report):
    """Project the checked course without creating new question identities."""
    body = intro("A course in connected quantum reasoning", "Start with mathematical contracts, then build local derivations, combine interfaces and tackle whole parameterized families. You can follow every question and solution without reading Lean syntax.")
    body += '<p><a href="../index.html">Exercise book</a> / Guided course · <a href="../reasoning/index.html">How reasoning graphs work</a></p>'
    body += '<p><a href="../lean/index.html">Follow the staged Lean learning route →</a></p>'
    body += '<p>This course provides ' + str(report["distinct_shared_cores"]) + ' experimental companions to existing questions. Each question has one core ID, one family and one split across its natural-language and formal views. The course does not increase the question count or change canonical Lean admissions.</p>'
    body += '<ol class="qcb-ladder">' + ''.join('<li><a href="' + b.lower() + '/index.html"><span class="qcb-level">' + b + '</span><strong>' + esc(label) + '</strong></a><p>' + esc(description) + '</p></li>' for b, (label, description) in COURSE_BANDS.items()) + '</ol>'
    body += disclosure("How to use a level", '<ol><li>Read the assumptions and conventions, then attempt the mathematical question.</li><li>Open the hint only when needed. Compare your reasoning with the folded solution and rubric.</li><li>Inspect the optional course companion to see the exact supplied subgoals and their inputs.</li><li>Keep the source relation and shortcut disclosure in view: calling an existing theorem tests a different skill from constructing its proof.</li></ol><p>D1–D4 are provisional assessments of the disclosed construction route, not measured model difficulty. D0 is a reading facet of these same cores. We do not assign course levels to unannotated questions elsewhere in the book.</p>', "method")
    body += '<p class="qcb-boundary">Public authored reference tasks: exact formal roots have bounded reference evidence; whole-question exposition and required proof methods have only partial formal coverage. No model baseline, calibrated process reward or isolated generated-proof execution is claimed. <a href="../evidence/index.html">Read the release boundaries</a>.</p>'
    write(HUB + "course/", "Guided reasoning course", body + '</div>', "A provisional D0–D4 reading and construction course over existing shared quantum-computing questions.")
    for band, (label, description) in COURSE_BANDS.items():
        entries = plan["entries"] if band == "D0" else [e for e in plan["entries"] if e["difficulty"]["construction_band"] == band]
        body = intro(band + ' · ' + label, description)
        body += '<p><a href="../index.html">All course levels</a> · <a href="../../reasoning/index.html">Reasoning graph guide</a></p>'
        if band == "D0":
            body += section("Before opening any solution", '<ol><li>State what the objects represent: amplitudes, operators, polynomials or classical basis labels.</li><li>List the dimensions, register order, normalization and clean-work assumptions.</li><li>Separate the requested conclusion from stronger claims: unitarity, a projected block and auxiliary cleanup are different properties.</li><li>Find the linked source anchors. Identify what is compiled, what is source-backed and what is still planned.</li></ol><p>Apply these questions to any core below. These are knowledge and statement-understanding facets, not independently admitted benchmark items.</p>', "reading-checklist")
        else:
            body += '<p>Suggested entry points grouped by the reference construction route. Every card opens the original mathematical question; solutions and formal details remain folded.</p>'
        body += course_cards(entries, '../../../', views)
        body += '<p class="qcb-meta">Levels are not graph-distance scores. Imported theorems, supplied subgoals, model strength and execution budgets can change solving difficulty. Existing splits remain fixed.</p>'
        write(HUB + 'course/' + band.lower() + '/', band + ' · ' + label, body + '</div>', description)

    body = intro("How a connection becomes a reasoning question", "A library graph helps us choose related mathematical ingredients. A question then specifies what must be understood or proved, under explicit assumptions. You do not need Lean to follow these examples.")
    body += '<p><a href="../index.html">Exercise book</a> / Reasoning guide · <a href="../course/index.html">Follow the guided course</a></p>'
    body += section("Read the edge before counting it", '<dl class="qcb-legend"><dt>Library node</dt><dd>A definition, theorem or documented interface. Its evidence says whether it is compiled, source-backed or planned.</dd><dt>Pedagogical prerequisite</dt><dd>Suggested earlier reading, not a claim of theorem dependency.</dd><dt>Supplied obligation arrow</dt><dd>An earlier subgoal is available to a later subgoal in a specific task. At an AND join, all listed inputs are supplied together.</dd><dt>Import or conceptual relationship</dt><dd>A module import gives availability. An upper-level Functor Hypergraph relationship records a conceptual or compositional interface. Neither alone proves the requested conclusion.</dd></dl><p>The examples below describe supplied course obligations and their mathematical routes, not extracted Lean proof-term dependencies. More nodes or edges need not mean harder reasoning.</p>', "legend")
    examples = [
        ("single-root", "One root: understand the interface", "SP009", "A real core has orthonormal rows. Reinterpret its entries as complex numbers and orient them as output rows and input columns. The task asks for the corresponding isometry condition. A single formal root can test a subtle representation convention.", '<div class="qcb-flow-step">Real row condition and stated orientation → complex isometry target</div>'),
        ("chain", "A chain: justify the next transformation", "BE111", "A permutation matrix selects one surviving term in a matrix-product sum. Use that row-action identity to determine which order of matrix multiplication implements a chronological pair of permutations. This tests a link between finite-sum algebra and circuit composition, rather than two unrelated facts.", '<div class="qcb-flow-step">Surviving finite-sum term</div><div class="qcb-flow-arrow" aria-hidden="true">↓</div><div class="qcb-flow-step">Matrix action and chronological composition</div>'),
        ("and-join", "An AND join: retain both ingredients", "BE106", "A real rotation is unitary for every angle. Separately, a cosine entry can represent a requested real amplitude only in [−1,1]. With an angle function satisfying the stipulated inverse-cosine relation on that interval, combine unitarity and the readout-range fact. Unitarity alone does not establish the requested readout.", '<div class="qcb-flow-row"><div class="qcb-flow-step">Rotation unitarity</div><div class="qcb-flow-step">Readout range</div></div><div class="qcb-flow-arrow" aria-hidden="true">↓ both inputs</div><div class="qcb-flow-step">Combined unitarity and exact readout-domain conclusion</div>'),
    ]
    equations = {
        'SP009': r'\(C_{(b,r),a}=A_{a,(b,r)}\), with \(AA^{\mathsf T}=I\) giving \(C^\dagger C=I\) for real entries.',
        'BE111': r'\(\sum_k P(e)_{r,k}O_{k,c}=O_{e^{-1}(r),c}\), hence \(P(\mathrm{second})P(\mathrm{first})=P(\mathrm{second}\circ\mathrm{first})\).',
        'BE106': r'\(R(\theta)=\begin{pmatrix}\cos\theta&-\sin\theta\\\sin\theta&\cos\theta\end{pmatrix}\), with \(R(\theta)^\dagger R(\theta)=I\); exact clean-entry readout is a separate condition.',
    }
    for anchor, title, short_id, explanation, diagram in examples:
        core_id = 'qcb-core-' + short_id[:2].lower() + '-' + short_id[2:]
        body += section(title, '<p>' + esc(explanation) + '</p>' + prose(equations[short_id]) + '<figure class="qcb-flow">' + diagram + '<figcaption>Mathematical reading of the supplied task. Ambient assumptions still apply.</figcaption></figure><p><a href="../cores/' + core_id + '/index.html">Try ' + short_id + ': ' + esc(course_label(core_id)) + '</a></p>', anchor)
    body += section("A shared provider and a reconvergent diamond", '<p>In SP104, two polynomials have degree at most 2k+1 and matching derivatives through order k at −1 and 0. A generic result connects matching derivatives at a point a with divisibility of their difference by (X−a)^(k+1). Reuse it at both endpoints. The branches join with a separate coprimality fact; a separate degree argument completes the proof.</p><p>For \\(d=p-q\\), the product \\((X+1)^{k+1}X^{k+1}\\) has degree \\(2k+2\\), while the difference has degree at most \\(2k+1\\). Product divisibility therefore forces \\(d=0\\).</p><figure class="qcb-flow"><div class="qcb-flow-step">Shared provider: derivatives at a ↔ divisibility by (X−a)^(k+1)</div><div class="qcb-flow-arrow" aria-hidden="true">↓ reused independently</div><div class="qcb-flow-row"><div class="qcb-flow-step">Left endpoint: (X+1)^(k+1) divides p−q</div><div class="qcb-flow-step">Right endpoint: X^(k+1) divides p−q</div><div class="qcb-flow-step">Separate input: endpoint factors are coprime</div></div><div class="qcb-flow-arrow" aria-hidden="true">↓ all three inputs</div><div class="qcb-flow-step">Their product divides p−q</div><div class="qcb-flow-row"><div class="qcb-flow-step">Separate input: product degree is 2k+2 → a divisible difference of degree ≤2k+1 must vanish</div></div><div class="qcb-flow-arrow" aria-hidden="true">↓ combine divisibility and the vanishing argument</div><div class="qcb-flow-step">Final root: p = q, using both endpoint data and both degree bounds</div><figcaption>The endpoint branches share a provider and reconverge. Coprimality, product degree and the degree-to-vanishing argument are retained as side inputs. The exact eight-obligation map is available in the optional course panel.</figcaption></figure><p>This tests reuse, separate endpoint reasoning, premise selection and a global degree budget. Every graph combination is not automatically a meaningful new question.</p><p><a href="../cores/qcb-core-sp-104/index.html">Try SP104: two-point polynomial interpolation</a> · <a href="../cores/qcb-core-sp-104/index.html#course">Inspect every supplied obligation</a></p>', "diamond")
    body += section("From coverage map to useful evaluation", '<p>We aim to sample knowledge, local derivations, counterexamples, compositions and parameterized arguments across the library. Shared core identities prevent natural-language and Lean variants from being counted twice; shared contracts preserve assumptions and splits. Reusable interfaces make deeper checks practical without rebuilding lower-level mathematics for every task.</p><p>The course does not yet cover the entire library. Source-only and planned nodes guide future work but are not verified gold. A passed Lean root certifies its exact proposition under permitted assumptions; it does not grade every explanatory sentence or establish that an intermediate step helped a model.</p><p><a href="../non-lean/index.html">Browse by subject</a> · <a href="../course/index.html">Browse by construction level</a> · <a href="../evidence/index.html">Inspect current evidence</a></p>', "coverage")
    write(HUB + "reasoning/", "How reasoning graphs work", body + '</div>', "A mathematical guide to single nodes, chains, AND joins and shared-provider reasoning, with exact evidence boundaries.")


def home_panel():
    return '<!-- qcb-textbook:start --><section class="qcb-home" id="quantumcomputingbench"><h2>Evaluate quantum-mathematical AI</h2><p>Two tracks: closed-book mathematical reasoning and interactive Lean-assisted proof. Both are grounded in the library graph.</p><p><a class="button" href="quantumcomputingbench/run/index.html">Run the benchmark</a> <a href="quantumcomputingbench/tasks/index.html">Explore tasks</a></p></section><!-- qcb-textbook:end -->'


def publish(root, *, provider=None):
    from qcb_bench_runtime import build_registry, write_downloads
    from qcb_nonlean_workbook import check_publication_sources, load_workbook
    from qcb_nonlean_workbook import write_downloads as write_workbook_downloads

    from website.scripts import build_site as site
    from website.scripts.qcb_benchmark_center import publish_center
    from website.scripts.qcb_navigation import local_nav, overview, publish_navigation
    from website.scripts.qcb_lean_reader import publish_lean_route
    from website.scripts.qcb_lean_downloads import write_downloads as write_lean_downloads
    from website.scripts import qcb_lean_qa_reader, qcb_linear_circuit_reader, qcb_circuit_basics_reader
    from website.scripts.qcb_expert import build_expert_index, publish_expert
    from website.scripts.qcb_workbook_reader import publish_workbook
    from website.scripts.research_atlas import patch_navigation
    root = root.resolve()
    if provider is not None:
        from website.scripts.qcb_current_reader import checked_identity, historical_payload, historical_revision, publication_context, evidence_notice, current_payloads
        checked_identity(provider)
    catalog, items, graph = load_catalog() if provider is None else provider.catalog()
    native_lean_count = sum("lean" in c["views"] for c in catalog["cores"])
    course_plan, course_views, course_report = course_reader(provider)
    # Fail before any output mutation if the actual new reference receipt is
    # absent or stale. Historical course evidence cannot qualify these probes.
    diagnostic_packet, diagnostic_qualification = diagnostic_reader(provider)
    notation_contract = math_notation_contract(catalog["catalog_hash"])
    report = read_json(root / "build-report.json")
    context = site.git_context()
    if not report["leanGate"].get("passed") or report["leanGate"].get("commit") != context["commit"]:
        raise ValueError("textbook publication requires the current passed repository Lean gate")
    lean_qa = qcb_lean_qa_reader.publication(context["commit"], provider=provider)
    linear_circuit = qcb_linear_circuit_reader.publication(context["commit"], provider=provider)
    circuit_basics = qcb_circuit_basics_reader.publication(context["commit"], provider=provider)
    graph_path = root / "data/lean-graph.json"
    graph_hash = hashlib.sha256(graph_path.read_bytes()).hexdigest()
    live_nodes = {n["id"]: n for n in read_json(graph_path)["nodes"]}
    live_ids = set(live_nodes)
    data_dir = root / "data/quantumcomputingbench"
    if provider is not None:
        for name, value in current_payloads(provider, context["commit"]).items():
            write_json(data_dir / "current-lean433-v1" / name, value)
    lean_downloads = write_lean_downloads(data_dir / 'lean-course', provider=provider)
    registry = build_registry() if provider is None else provider.registry()
    workbook = load_workbook() if provider is None else historical_payload(provider, "workbook")
    workbook_commit = context['commit'] if provider is None else historical_revision(provider)
    check_publication_sources(workbook, workbook_commit)
    write_workbook_downloads(data_dir / 'nonlean-workbook', workbook)
    runtime_environment = environment_record(registry)
    write_json(data_dir / "environment-smoke.json", runtime_environment)
    publication_commit = context["commit"] if re.fullmatch(r'[0-9a-f]{40}', context["commit"]) else None
    expert_index = build_expert_index(catalog, items, graph, live_ids, publication_commit,
        snapshot=read_json(B / "manifests/release-v3/snapshot.json"),
        course_plan=course_plan, course_views=course_views, diagnostics=diagnostic_packet)
    write_json(data_dir / "expert-index.json", expert_index)
    # The export command preserves user artifacts; the site publisher materializes
    # its deterministic outputs through a fresh staging directory for idempotence.
    with tempfile.TemporaryDirectory(prefix="qcb-reader-downloads-") as staging:
        staged_downloads = Path(staging) / "downloads"
        write_downloads(staged_downloads, registry=registry)
        runtime_dir = data_dir / "runtime"
        runtime_dir.mkdir(parents=True, exist_ok=True)
        for exported in staged_downloads.iterdir():
            if not exported.is_file():
                raise ValueError("unexpected runtime download directory")
            shutil.copyfile(exported, runtime_dir / exported.name)
    write_json(data_dir / "cores.json", public_catalog(catalog))
    write_json(data_dir / "reader-items.json", {"schema_version": "qcb.current_reader_export.v1" if provider is None else "qcb.current_reader_export.v2", "stable": False,
        "catalog_hash": catalog["catalog_hash"], "use": "Open reader views; not a stable training/scoring release.", "items": [reader_item(i, provider) for i in items.values()]})
    for name in ("quantumcomputingbench.css", "quantumcomputingbench.js", "qcb-math.css", "qcb-expert.css", "qcb-expert.js"):
        shutil.copyfile(ROOT / "website/static" / name, root / "static" / name)
    entries, routes = [], []

    def write(route, title, body, description, searchable=True):
        companion_link = (qcb_lean_qa_reader.entry_links(route, lean_qa)
                          + qcb_linear_circuit_reader.entry_links(route, linear_circuit)
                          + qcb_circuit_basics_reader.entry_links(route, circuit_basics))
        if companion_link:
            marker = '</h1>' if route.startswith(HUB + 'cores/') else '</div>'
            body = body.replace(marker, marker + companion_link, 1)
        notice = evidence_notice(provider) if provider is not None else ""
        if route.startswith(HUB + "study/proof-finder/"):
            body = local_nav(route) + body + notice
        else:
            body = local_nav(route) + notice + body
        site.write_page(root, route, site.page_template(
            title=title, route=route, current=route, body=body,
            coverage=report["coverage"], gate=report["leanGate"], context=context,
            description=description, extra_styles=("static/quantumcomputingbench.css", "static/qcb-math.css", "static/qcb-expert.css"),
            extra_scripts=("static/quantumcomputingbench.js", "static/qcb-expert.js")))
        routes.append(route + "index.html")
        if searchable:
            entries.append({"type": "page", "kind": "quantumcomputingbench", "title": title,
                            "summary": description, "url": route + "index.html"})

    def intro(title, subtitle):
        heading = 'QuantumComputing<wbr>Bench' if title == 'QuantumComputingBench' else esc(title)
        return '<div class="qcb-reader"><p class="eyebrow">QuantumComputingBench</p><h1>' + heading + '</h1><div class="qcb-deck">' + prose(subtitle) + '</div>'

    write(HUB, "QuantumComputingBench", overview(intro, catalog, native_lean_count, len(course_plan['entries'])),
          "Graph-grounded evaluation of quantum-computing knowledge, mathematical reasoning and Lean proof skills.")
    from website.scripts import qcb_proof_finder
    write_json(data_dir / "study-links.json", qcb_proof_finder.study_links(live_nodes, expert_index, items))
    for route, title, description, content in qcb_proof_finder.pages(live_nodes, publication_commit, course_plan):
        write(route, title, intro(title, description) + content + '</div>', description)
    hierarchy_report = publish_navigation(write, intro, catalog, items, registry, course_plan)
    publish_course(write, intro, course_plan, course_views, course_report)
    diagnostic_report = publish_diagnostics(write, intro, diagnostic_packet, diagnostic_qualification, context["commit"], expert_index)
    expert_report = publish_expert(write, intro, expert_index)
    from website.scripts.qcb_api_results import approved_runs
    from website.scripts.qcb_api_evidence import project as api_evidence_project
    api_runs = approved_runs(registry)
    api_evidence = api_evidence_project(registry, expert_index)
    write_json(data_dir / "api-evidence.json", api_evidence)
    write_json(data_dir / "api-results.json", {"schema_version": "qcb.api_results.v1", "runs": api_runs})
    benchmark_center = publish_center(write, intro, catalog, registry, context["commit"], runtime_environment, api_runs, api_evidence, provider=provider)
    from qcb_assessment_bank import public_status as assessment_public_status
    from qcb_assessment_v3 import public_status as assessment_v3_status
    from website.scripts.qcb_assessment_reader import publish_assessment, training_package as assessment_training_package
    from qcb_assessment_reader import publication_record
    assessment_v2 = (publication_record(assessment_public_status(), context['commit']) if provider is None
                     else historical_payload(provider, "assessment-v2"))
    write_json(data_dir / 'assessment-v2.json', assessment_v2)
    assessment_record = (publication_record(assessment_v3_status(), context['commit']) if provider is None
                         else historical_payload(provider, "assessment-v3"))
    write_json(data_dir / 'assessment-v3.json', assessment_record)
    assessment_report = publish_assessment(write, intro, assessment_record,
                                         context['commit'] if provider is None else assessment_record['source_commit'])
    combined_training = (assessment_training_package(registry, read_json(data_dir / 'lean-course/train-references.json'), context['commit'])
                         if provider is None else historical_payload(provider, "assessment-train"))
    write_json(data_dir / 'assessment-train.json', combined_training)
    assessment_report['training_download_sha256'] = hashlib.sha256((data_dir / 'assessment-train.json').read_bytes()).hexdigest()
    from qcb_assessment_training import apply_profile, core_bindings, PROFILES
    profile_registry = read_json(PROFILES) if provider is None else historical_payload(provider, "assessment-training-profiles")
    family_training = (apply_profile(combined_training, core_bindings(registry), profile_registry['profile']) if provider is None
                       else historical_payload(provider, "assessment-train-family-holdout"))
    write_json(data_dir / 'assessment-train-family-holdout.json', family_training)
    write_json(data_dir / 'assessment-training-profiles.json', profile_registry)
    assessment_report['family_training_download_sha256'] = hashlib.sha256((data_dir / 'assessment-train-family-holdout.json').read_bytes()).hexdigest()
    assessment_report['family_training_counts'] = family_training['counts']
    assessment_report['training_profile_digest'] = digest(profile_registry['profile'])
    admitted = [core for core in catalog["cores"] if "lean" in core["views"]]
    lean_subjects = '<div class="qcb-grid">' + ''.join('<article class="qcb-card"><h2><a href="' + part['id'] + '/index.html">' + esc(part['title']) + '</a></h2>' + prose(part['summary']) + '</article>' for part in catalog['parts']) + '</div>'
    lean_route = publish_lean_route(write, intro, catalog, course_plan, course_label,
                                   exercise_cards(admitted, '../../', items, 'lean') if admitted else '', lean_subjects)
    def companion_source_url(path, line):
        return site.external_source_url(path, line, context) if context.get("repository") else None

    def historical_companion_source(record):
        if provider is None or record is None:
            return companion_source_url
        historical_context = {**context, "commit": record[0]["source_commit"]}
        return lambda path, line: (site.external_source_url(path, line, historical_context)
                                  if historical_context.get("repository") else None)

    lean_qa_report = qcb_lean_qa_reader.publish(
        write, intro, section, disclosure, historical_companion_source(lean_qa), data_dir, lean_qa, live_nodes, historical_sources=provider is not None)
    linear_circuit_report = qcb_linear_circuit_reader.publish(
        write, intro, section, disclosure, historical_companion_source(linear_circuit), data_dir, linear_circuit, live_nodes, historical_sources=provider is not None)
    circuit_basics_report = qcb_circuit_basics_reader.publish(
        write, intro, section, disclosure, historical_companion_source(circuit_basics), data_dir, circuit_basics, live_nodes, historical_sources=provider is not None)
    workbook_start = len(routes)
    workbook_report = publish_workbook(write, intro, workbook, graph, live_ids, workbook_commit)
    if provider is not None:
        workbook_report['historical_source_commit'] = workbook_commit
    workbook_report['routes'] = routes[workbook_start:]
    for track in TRACKS:
        prefix = "../../"
        is_lean = track == "lean"
        if not is_lean:
            body = intro("Mathematical questions", "Choose a subject and then a topic. Read and solve quantum-computing problems without learning Lean syntax.")
            body += '<p><a href="../course/index.html">Choose a difficulty level</a> · <a href="workbook/index.html">Supplementary workbook</a></p>'
            body += '<div class="qcb-grid">' + "".join('<article class="qcb-card"><h2><a href="' + p["id"] + '/index.html">' + esc(p["title"]) + '</a></h2>' + prose(p["summary"]) + '</article>' for p in catalog["parts"]) + '</div>'
            write(HUB + track + "/", "Non-Lean exercise book", body + '</div>', "Shared curriculum and exact evidence boundaries for the " + track + " track.")
        for part in catalog["parts"]:
            body = intro(part["title"], part["summary"])
            body += '<p><a href="../index.html">Back to the ' + track + ' reader path</a></p><ol class="qcb-topic-list">' + "".join('<li><a href="' + topic + '/index.html">' + esc(title_of(topic)) + '</a> <small>(' + str(sum(c["topic"] == topic for c in catalog["cores"])) + ' shared cores' + (', ' + str(sum(c["topic"] == topic and "lean" in c["views"] for c in catalog["cores"])) + ' aligned Lean views' if is_lean else '') + ')</small></li>' for topic in part["topics"]) + '</ol>'
            write(HUB + track + "/" + part["id"] + "/", part["title"] + " · " + track, body + '</div>', part["summary"])
            for topic in part["topics"]:
                rows = [c for c in catalog["cores"] if c["topic"] == topic]
                body = intro(title_of(topic), part["summary"])
                if topic.startswith("planned_"):
                    body += '<p class="qcb-boundary">Source-backed / planned formal frontier. These questions do not establish compiled Lean closure for this topic.</p>'
                body += '<p><a href="../index.html">Back to ' + esc(part["title"]) + '</a></p>'
                if is_lean:
                    body += '<p class="qcb-boundary">These links open the shared core\'s formal companion panel. Each card distinguishes admitted fixed-reference views from pending formalization. Preserve the exact core contract and split; a formal view is not another core.</p>'
                body += filters() + exercise_cards(rows, "../../../../", items, track)
                write(HUB + track + "/" + part["id"] + "/" + topic + "/", title_of(topic) + " · " + track, body + '</div>', "Graph-grounded " + title_of(topic) + " questions; shared targets for both reader paths.")
    for core in catalog["cores"]:
        title = title_of(core["topic"]) + " · Exercise " + core["core_id"].removeprefix("qcb-core-").upper()
        content = core_body(core, items[core["core_id"]], catalog, graph, live_ids, "../../../", context["commit"], expert_index, provider)
        guide = qcb_proof_finder.core_link(core["core_id"])
        if guide:
            content = content.replace('</h1>', '</h1>' + guide, 1)
        extras = [e for e in workbook['entries'] if e['packet']['contribution_type'] == 'existing_core_view' and e['packet']['core_id'] == core['core_id']]
        if extras:
            more = disclosure('Additional mathematical exposition', '<ul>' + ''.join('<li><a href="../../non-lean/workbook/' + e['slot'].lower() + '/index.html">' + esc(e['packet']['title']) + '</a> · same core and split</li>' for e in extras) + '</ul>', 'supplementary')
            content = content.removesuffix('</article>') + more + '</article>'
        write(HUB + "cores/" + core["core_id"] + "/", title, content, items[core["core_id"]]["question"])
    withheld_routes = []
    decisions = {d["core_id"]: d for d in catalog["reader_decisions"]}
    for core in catalog.get("withheld_cores", []):
        route = HUB + "cores/" + core["core_id"] + "/"
        decision = decisions[core["core_id"]]
        body = intro("Exercise withheld pending correction", "This historical core remains reserved, but its rejected or ambiguous content is excluded from current exercise listings, reader downloads and scoring. No approved replacement is implied by this notice.")
        body += '<p class="qcb-boundary" data-qcb-withheld>' + esc(core["core_id"]) + ': ' + esc(decision["reason"]) + '</p>'
        body += '<p>The frozen preview and original review records remain available for audit. Withdrawal does not close this core\'s stable-release obligation and does not authorize a different split or duplicate core ID.</p>'
        body += '<p><a href="../../../' + HUB + 'evidence/index.html#answer-decisions">Inspect the current reader decisions</a> · <a href="../../../' + HUB + 'contribute/index.html">Contribute a separately reviewed correction</a></p>'
        write(route, "Withheld exercise · " + core["core_id"], body + '</div>', "Historical content withheld pending mathematical correction.", searchable=False)
        withheld_routes.append(route + "index.html")
    body = intro("Three reference warmups", "Small API applications, not deep proof synthesis. A distinct semantic review checked exact definitions, angle conventions and assumptions; inherited fixed-reference elaboration is separate from this review. The review is not a strictly source-blind decoder certificate.")
    for i, (item, review) in enumerate(formal_warmups(provider), 1):
        formal = item["formal"]
        content = prose(item["question"]) + '<pre><code>' + esc(json.dumps({k: formal[k] for k in ("imports", "target")}, ensure_ascii=False, indent=2)) + '</code></pre>'
        content += disclosure("Reference proof and semantic reconstruction", '<pre><code>' + esc(formal["reference_proof"]) + '</code></pre>' + prose(review["independent_reconstruction"]["meaning"]) + prose(review["independent_reconstruction"]["proof"]), "warmup-proof-" + str(i))
        content += '<p>Historical same-core alias: ' + esc(", ".join(review["suggested_core_aliases"])) + '. Not added to the native core count.</p>'
        body += section(item["key"], content, "warmup-" + str(i))
    write(HUB + "lean/warmups/", "Lean reference warmups", body + '</div>', "Three exact-target, semantic-audited diagnostic warmups with inherited trusted reference checks.")
    body = intro("Contribute without conflicting datasets", "Two evaluation tracks, one shared mathematical core registry. Choose a contributor goal according to your tools and expertise.")
    goals_url = REPO + '/blob/' + context['commit'] + '/benchmarks/quantumcomputingbench/CONTRIBUTOR_GOALS.md'
    body += '<p><a class="button" href="' + esc(goals_url) + '">Open the contributor goals</a></p>'
    for track, title, description in (
        ('non-lean', 'Non-agentic Mathematical QA', 'No Lean installation required. Author and review mathematical questions and solutions.'),
        ('lean', 'Agentic Lean-assisted QA', 'Qualify exact formal companions and reference proofs with the pinned toolchain.'),
        ('structured-graph', 'Optional graph-given diagnostics', 'A shared information condition for both tracks. Draft typed proof-planning questions; the distinct diagnostic scorer is not yet admitted.'),
    ):
        file = 'README.md' if track == 'structured-graph' else 'AGENT_GOAL.md'
        body += section(title, '<p>' + esc(description) + '</p><p><a href="' + REPO + '/blob/' + context['commit'] + '/benchmarks/quantumcomputingbench/tracks/' + track + '/' + file + '">Track instructions</a></p>', track)
    body += disclosure("Full compatibility contract", prose((B / "shared/CONTRACT.md").read_text(encoding="utf-8")), "contract")
    write(HUB + "contribute/", "Contribution contract", body + '</div>', "Shared core IDs, UUID proposals, exact contracts, compatible views and split-safe collaboration.")
    body = intro("Evidence and release readiness", "An inspectable textbook is not automatically a fully validated benchmark. These are the current acceptance boundaries, not claimed completions.")
    readiness = stable_readiness(catalog) if provider is None else provider.readiness(None)
    body += '<pre><code>' + esc(json.dumps(readiness, indent=2)) + '</code></pre>'
    body += '<p>A bounded historical cross-cohort review is available as <a href="' + REPO + '/blob/' + context["commit"] + '/benchmarks/quantumcomputingbench/reports/textbook-v1/cohort-reconciliation/review-at-8533b9b.json">an exact snapshot audit</a>. It identifies an equivalent target and cross-split mechanism overlap, not exhaustive global deduplication. Its inventory predates current withdrawals and later answer repairs; it does not authorize pooling.</p>'
    body += '<p>Historical integration quarantines, current rejected/ambiguous records and inherited provisional material are excluded from the normal reader. Historical releases and all source/review records are retained in the repository. Existing AI reviews are fallible, content-bound provenance, not newly invented expert approval. No model baseline or isolated arbitrary-Lean prediction evaluation is claimed.</p><p>The frozen benchmark graph is not the current whole-library inventory. Exact live node links are offered only when identities exist; planned/source-only anchors remain graph metadata. An import edge is not theorem entailment and a curated AND hyperedge is not a completed proof.</p>'
    body += disclosure("Versioned reader decisions", '<pre><code>' + esc(json.dumps(catalog["reader_decisions"], indent=2)) + '</code></pre><p>The frozen preview contains historical predecessor questions and answers. Do not treat their bytes as current gold after a withdrawal. Answer-only repairs preserve the question contract. Explicit question successors bind both old and new contract hashes and require a distinct contract-change review; old acceptance and Lean views do not transfer. Neither kind creates another mathematical core.</p><p><a href="../../data/quantumcomputingbench/reader-items.json">Download current open reader views (not a stable training release)</a></p>', "answer-decisions")
    write(HUB + "evidence/", "Evidence and release readiness", body + '</div>', "Current second-pass review, split/dedup, formal-view, isolation and publication boundaries.")
    home = root / "index.html"
    text = home.read_text(encoding="utf-8")
    text = re.sub(r'<!-- qcb-textbook:start -->.*?<!-- qcb-textbook:end -->', '', text, flags=re.DOTALL)
    panel = home_panel()
    text = text.replace('<main id="main-content">', '<main id="main-content">' + panel, 1)
    if 'static/quantumcomputingbench.css' not in text:
        text = text.replace('</head>', '<link rel="stylesheet" href="./static/quantumcomputingbench.css"></head>', 1)
    home.write_text(text, encoding="utf-8")
    from website.scripts.reader_hierarchy import publish as publish_site_hierarchy, write_library_guide
    write_library_guide(root, site, report, context)
    patch_navigation(root)
    site_hierarchy_report = publish_site_hierarchy(root)
    search_path = root / "search-index.json"
    search = read_json(search_path)
    search["entries"] = [e for e in search["entries"] if e.get("kind") != "quantumcomputingbench"] + entries
    search["entryCount"] = len(search["entries"])
    search["pageEntryCount"] = sum(e.get("type") == "page" for e in search["entries"])
    write_json(search_path, search)
    manifest = {"schema_version": 1, "catalog_hash": catalog["catalog_hash"],
                "reader_source_digest": reader_sources(provider), "routes": routes,
                "native_core_ids": len(catalog["cores"]), "admitted_native_lean_views": native_lean_count,
                "experimental_course": {"course_id": course_plan["course_id"], "course_digest": course_report["course_digest"], "distinct_shared_cores": course_report["distinct_shared_cores"], "new_mathematical_cores": 0, "canonical_admissions_changed": False, "by_construction_band": course_report["by_construction_band"]},
                "lean_course_downloads": lean_downloads,
                "public_semantic_diagnostics": diagnostic_report,
                "expert_atlas": expert_report,
                "benchmark_center": benchmark_center,
                "sealed_assessment": assessment_report,
                "lean_learning_route": lean_route,
                "reader_hierarchy": hierarchy_report,
                "site_hierarchy": site_hierarchy_report,
                "supplementary_workbook": workbook_report,
                "runtime_registry_hash": registry["registry_hash"],
                "presentation": presentation_contract(),
                "math_notation": notation_contract,
                "benchmark_environment": runtime_environment,
                "withheld_routes": withheld_routes, "historical_native_core_count": catalog["historical_native_core_count"],
                "legacy_reference_warmups": 3, "stable": False,
                "leanGraphSha256": graph_hash, "source_commit": context["commit"]}
    if lean_qa_report is not None:
        manifest["lean_qa_v1"] = lean_qa_report
    if linear_circuit_report is not None:
        manifest["lean_course_v6"] = linear_circuit_report
    if circuit_basics_report is not None:
        manifest["lean_course_v7"] = circuit_basics_report
    if provider is not None:
        manifest["qa_release"] = publication_context(provider, context["commit"])
    write_json(data_dir / "reader.json", manifest)
    for filename in ("site-metadata.json", "build-report.json"):
        value = read_json(root / filename)
        value["searchEntryCount"] = search["entryCount"]
        value["quantumComputingBench"] = manifest
        write_json(root / filename, value)
    if hashlib.sha256(graph_path.read_bytes()).hexdigest() != graph_hash:
        raise ValueError("textbook publisher mutated the authoritative Lean graph")
    return {"pages": len(routes), "native_core_ids": len(catalog["cores"]), "stable": False}


def check_site(root, *, provider=None):
    from qcb_nonlean_workbook import load_workbook
    from qcb_nonlean_workbook import verify_downloads as verify_workbook_downloads
    from website.scripts import qcb_lean_qa_reader, qcb_linear_circuit_reader, qcb_circuit_basics_reader
    manifest = read_json(root / "data/quantumcomputingbench/reader.json")
    if provider is not None:
        from website.scripts.qcb_current_reader import historical_payload, historical_revision, publication_context, current_payloads
        if manifest.get("qa_release") != publication_context(provider, manifest["source_commit"]):
            raise ValueError("current QA publication has a stale or cross-version provider")
        folder = root / "data/quantumcomputingbench/current-lean433-v1"
        expected = current_payloads(provider, manifest["source_commit"])
        if {p.name for p in folder.iterdir()} != set(expected) or any(
                read_json(folder / name) != value for name, value in expected.items()):
            raise ValueError("current QA sidecars differ from the exact qualified release")
    elif "qa_release" in manifest:
        raise ValueError("current QA publication must be checked with its explicit version")
    qcb_lean_qa_reader.check(root, manifest, provider=provider)
    qcb_linear_circuit_reader.check(root, manifest, provider=provider)
    qcb_circuit_basics_reader.check(root, manifest, provider=provider)
    if provider is not None:
        from website.scripts.qcb_current_reader import check_historical_reader_links
        check_historical_reader_links(root, provider)
    catalog, items, graph = load_catalog() if provider is None else provider.catalog()
    workbook = load_workbook() if provider is None else historical_payload(provider, "workbook")
    verify_workbook_downloads(root / 'data/quantumcomputingbench/nonlean-workbook', workbook)
    from qcb_assessment_bank import public_status as assessment_public_status
    from qcb_assessment_v3 import public_status as assessment_v3_status
    assessment_record = read_json(root / 'data/quantumcomputingbench/assessment-v3.json')
    from qcb_assessment_reader import publication_record
    expected_v3 = (publication_record(assessment_v3_status(), manifest['source_commit']) if provider is None
                   else historical_payload(provider, "assessment-v3"))
    expected_v2 = (publication_record(assessment_public_status(), manifest['source_commit']) if provider is None
                   else historical_payload(provider, "assessment-v2"))
    if (assessment_record != expected_v3
            or read_json(root / 'data/quantumcomputingbench/assessment-v2.json') != expected_v2):
        raise ValueError('assessment public metadata or software qualification is stale')
    assessment_routes = manifest.get('sealed_assessment', {}).get('routes', [])
    if len(assessment_routes) != 4 or not set(assessment_routes) <= set(manifest['routes']):
        raise ValueError('assessment hierarchy is incomplete')
    from website.scripts.qcb_assessment_reader import training_package as assessment_training_package
    from qcb_bench_runtime import build_registry as assessment_runtime_registry
    train_path = root / 'data/quantumcomputingbench/assessment-train.json'
    if provider is None:
        assessment_registry = assessment_runtime_registry()
        expected_training = assessment_training_package(assessment_registry,
            read_json(root / 'data/quantumcomputingbench/lean-course/train-references.json'), manifest['source_commit'])
    else:
        expected_training = historical_payload(provider, "assessment-train")
    if (read_json(train_path) != expected_training
            or hashlib.sha256(train_path.read_bytes()).hexdigest() != manifest['sealed_assessment'].get('training_download_sha256')):
        raise ValueError('combined training download is stale or leaked another split')
    from qcb_assessment_training import apply_profile, core_bindings, PROFILES
    profile_registry = read_json(PROFILES) if provider is None else historical_payload(provider, "assessment-training-profiles")
    family_path = root / 'data/quantumcomputingbench/assessment-train-family-holdout.json'
    expected_family = (apply_profile(expected_training, core_bindings(assessment_registry), profile_registry['profile']) if provider is None
                       else historical_payload(provider, "assessment-train-family-holdout"))
    if (read_json(family_path) != expected_family
            or read_json(root / 'data/quantumcomputingbench/assessment-training-profiles.json') != profile_registry
            or hashlib.sha256(family_path.read_bytes()).hexdigest() != manifest['sealed_assessment'].get('family_training_download_sha256')
            or manifest['sealed_assessment'].get('family_training_counts') != expected_family['counts']
            or manifest['sealed_assessment'].get('training_profile_digest') != digest(profile_registry['profile'])):
        raise ValueError('family profile download/whole-core selection changed')
    if manifest.get('supplementary_workbook', {}).get('workbook_digest') != workbook['workbook_digest']:
        raise ValueError('supplementary workbook projection is stale')
    if provider is not None and manifest['supplementary_workbook'].get('historical_source_commit') != historical_revision(provider):
        raise ValueError('supplementary workbook lost its exact historical source epoch')
    plan, views, course_report = course_reader(provider)
    from website.scripts.qcb_lean_reader import check_lean_route
    check_lean_route(root, manifest, plan)
    diagnostic_packet, diagnostic_qualification = diagnostic_reader(provider)
    if manifest.get("presentation") != presentation_contract():
        raise ValueError("math, expert atlas or runtime presentation sources changed")
    if manifest.get("math_notation") != math_notation_contract(catalog["catalog_hash"]):
        raise ValueError("notation review does not match the displayed mathematical source")
    from qcb_bench_runtime import build_registry, verify_downloads

    from website.scripts.qcb_expert import build_expert_index
    registry = build_registry() if provider is None else provider.registry()
    if manifest.get("runtime_registry_hash") != registry["registry_hash"]:
        raise ValueError("runtime registry is stale")
    from website.scripts.qcb_api_results import approved_runs, render_results
    runs = approved_runs(registry)
    results_page = (root / HUB / "run/results/index.html").read_text(encoding="utf-8")
    if (read_json(root / "data/quantumcomputingbench/api-results.json") != {"schema_version": "qcb.api_results.v1", "runs": runs}
            or manifest["benchmark_center"]["published_api_runs"] != len(runs) or render_results(runs) not in results_page):
        raise ValueError("API results page differs from inspected public records")
    verify_downloads(root / "data/quantumcomputingbench/runtime", registry)
    from website.scripts.qcb_lean_downloads import check_downloads as check_lean_downloads
    check_lean_downloads(root / 'data/quantumcomputingbench/lean-course', manifest.get('lean_course_downloads'), provider=provider)
    if (manifest.get("benchmark_environment") != environment_record(registry)
            or read_json(root / "data/quantumcomputingbench/environment-smoke.json") != environment_record(registry)):
        raise ValueError("published environment report lost its execution/source binding")
    expert_index = read_json(root / "data/quantumcomputingbench/expert-index.json")
    live_ids = {n["id"] for n in read_json(root / "data/lean-graph.json")["nodes"]}
    source_commit = manifest["source_commit"]
    publication_commit = source_commit if re.fullmatch(r'[0-9a-f]{40}', source_commit) else None
    from website.scripts import qcb_proof_finder
    proof_nodes = {n["id"]: n for n in read_json(root / "data/lean-graph.json")["nodes"]}
    qcb_proof_finder.check(root, proof_nodes, publication_commit, plan)
    expected_expert = build_expert_index(catalog, items, graph, live_ids, publication_commit,
        snapshot=read_json(B / "manifests/release-v3/snapshot.json"), course_plan=plan,
        course_views=views, diagnostics=diagnostic_packet)
    if (read_json(root / "data/quantumcomputingbench/study-links.json")
            != qcb_proof_finder.study_links(proof_nodes, expected_expert, items)):
        raise ValueError("Study links differ from the public question and declaration index")
    if expert_index != expected_expert:
        raise ValueError("expert graph/source projection differs from the exact current registry")
    from website.scripts.qcb_api_evidence import ROUTE as api_evidence_route, project as api_evidence_project, render_evidence
    api_evidence = api_evidence_project(registry, expected_expert)
    evidence_page = (root / api_evidence_route / "index.html").read_text(encoding="utf-8")
    if (read_json(root / "data/quantumcomputingbench/api-evidence.json") != api_evidence
            or manifest["benchmark_center"]["api_evidence_digest"] != digest(api_evidence)
            or render_evidence(api_evidence) not in evidence_page):
        raise ValueError("API graph evidence differs from the qualified source index")
    check_diagnostic_pages(root, diagnostic_packet, diagnostic_qualification, manifest, expert_index)
    if (manifest.get("experimental_course", {}).get("course_digest") != course_report["course_digest"]
            or manifest["experimental_course"]["distinct_shared_cores"] != course_report["distinct_shared_cores"]
            or manifest["experimental_course"]["new_mathematical_cores"] != 0
            or manifest["experimental_course"]["canonical_admissions_changed"] is not False):
        raise ValueError("course projection changed its qualified scope or core counting")
    for entry in plan["entries"]:
        page = (root / HUB / "cores" / entry["core_id"] / "index.html").read_text(encoding="utf-8")
        task = views[entry["view_id"]]["task"]
        if ('id="course"' not in page or any(esc(n["target"]) not in page for n in task["nodes"])):
            raise ValueError("missing or incomplete supplied course obligation map")
    if manifest["catalog_hash"] != catalog["catalog_hash"] or manifest["reader_source_digest"] != reader_sources(provider):
        raise ValueError("textbook projection is stale")
    if read_json(root / "data/quantumcomputingbench/cores.json") != public_catalog(catalog):
        raise ValueError("public catalog differs from its declared identity display projection")
    if manifest["leanGraphSha256"] != hashlib.sha256((root / "data/lean-graph.json").read_bytes()).hexdigest():
        raise ValueError("textbook graph binding differs")
    current_routes = {HUB + "cores/" + c["core_id"] + "/index.html": items[c["core_id"]] for c in catalog["cores"]}
    for route in manifest["routes"]:
        page = (root / route).read_text(encoding="utf-8")
        if provider is not None:
            from website.scripts.qcb_current_reader import check_evidence_notice
            check_evidence_notice(page, provider)
        if '<html lang="en"' not in page or 'class="qcb-reader"' not in page:
            raise ValueError("missing shared English reader shell: " + route)
        if route in current_routes:
            item = current_routes[route]
            if prose(item["question"]) not in page or prose(item["reference_answer"]) not in page or 'id="solution"' not in page:
                raise ValueError("page changed the exact reviewed question or answer: " + route)
    entries = [e for e in read_json(root / "search-index.json")["entries"] if e.get("kind") == "quantumcomputingbench"]
    expected = {HUB + "cores/" + c["core_id"] + "/index.html": items[c["core_id"]]["question"] for c in catalog["cores"]}
    actual = {e["url"]: e["summary"] for e in entries if e["url"] in expected}
    withheld = set(manifest.get("withheld_routes", []))
    expected_withheld = {HUB + "cores/" + c["core_id"] + "/index.html" for c in catalog.get("withheld_cores", [])}
    if withheld != expected_withheld or any(e["url"] in withheld for e in entries):
        raise ValueError("quarantined content entered ordinary question search")
    exported = read_json(root / "data/quantumcomputingbench/reader-items.json")
    expected_items = {key: reader_item(item, provider) for key, item in items.items()}
    if (exported.get("schema_version") != ("qcb.current_reader_export.v1" if provider is None else "qcb.current_reader_export.v2")
            or exported.get("catalog_hash") != catalog["catalog_hash"] or exported.get("stable") is not False
            or len(exported["items"]) != len(expected_items)
            or {i["core_id"]: i for i in exported["items"]} != expected_items):
        raise ValueError("current reader export differs from exact reviewed content or includes quarantined content")
    for route in withheld:
        page = (root / route).read_text(encoding="utf-8")
        if 'data-qcb-withheld' not in page or 'id="solution"' in page or 'id="hint"' in page or 'id="rubric"' in page:
            raise ValueError("quarantine notice exposed an unapproved answer")
    if actual != expected or len(entries) != len(manifest["routes"]) - len(withheld):
        raise ValueError("question-only search or route coverage changed")
    return {"pages": len(manifest["routes"]), "question_only_search": True, "graph_unchanged": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("publish", "check-site"))
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--qa-version", choices=("qcb-current-lean433-v1",))
    args = parser.parse_args()
    from website.scripts.qcb_current_reader import load_provider
    provider = load_provider(args.qa_version)
    print(json.dumps(publish(args.root, provider=provider) if args.command == "publish"
                     else check_site(args.root, provider=provider), indent=2))
