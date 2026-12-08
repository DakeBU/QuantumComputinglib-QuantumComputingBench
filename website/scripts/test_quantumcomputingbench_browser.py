#!/usr/bin/env python3
"""Real-browser reader acceptance; screenshots are not mathematical certification."""
from __future__ import annotations

import argparse
import functools
import hashlib
import http.server
import json
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from website.scripts.qcb_ecosystem_browser import check_ecosystem, settle_math
from website.scripts.qcb_nonlean_browser import check_workbook
from website.scripts.qcb_hierarchy_browser import check_hierarchy
from website.scripts.qcb_render_test_support import recover_prose_source
from website.scripts.quantumcomputingbench import HUB, check_site
from website.scripts.research_browser_contract import THEMES
from website.scripts.test_research_browser import QuietHandler


def source_list_matches(locator, originals):
    """Compare original premises after MathJax replaces their display text."""
    return locator.count() == len(originals) and all(
        recover_prose_source(locator.nth(i).inner_html(), original) == original
        for i, original in enumerate(originals))


def run(root, output, channel=None, *, provider=None):
    from playwright.sync_api import sync_playwright
    root, output = root.resolve(), output.resolve()
    check_site(root, provider=provider)
    output.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((root / "data/quantumcomputingbench/reader.json").read_text(encoding="utf-8"))
    catalog = json.loads((root / "data/quantumcomputingbench/cores.json").read_text(encoding="utf-8"))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(root)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}/"
    rows, formal_rows, withdrawal_rows, revision_rows, course_rows, diagnostic_rows, failures = [], [], [], [], [], [], []
    ecosystem_checks, workbook_checks, hierarchy_checks = {}, {}, {}
    checks = {k: False for k in ("mobile_no_overflow", "desktop_no_overflow", "themes", "solution_disclosure", "graph_links", "search_excludes_answers", "native_formal_panels", "quarantined_content_excluded", "question_revision_lineage", "convention_revision_lineage", "assumption_revision_lineage")}
    checks.update(semantic_diagnostics_closed=False, semantic_diagnostic_panels=False)
    checks.update(actual_corpus_math_compilation=False, expert_graph_workflow=False, benchmark_entry_points=False)
    checks.update(supplementary_workbook=False)
    core_route = HUB + "cores/" + catalog["cores"][0]["core_id"] + "/index.html"
    routes = [HUB + "index.html", HUB + "non-lean/index.html", HUB + "lean/index.html",
              HUB + "non-lean/state-preparation/structured_preparation/index.html",
              HUB + "lean/warmups/index.html", core_route, HUB + "course/index.html",
              HUB + "course/d0/index.html", HUB + "course/d2/index.html",
              HUB + "course/d4/index.html", HUB + "reasoning/index.html"]
    routes += manifest["public_semantic_diagnostics"]["routes"]
    routes += manifest["benchmark_center"]["routes"] + manifest["expert_atlas"]["routes"]
    routes += manifest.get('sealed_assessment', {}).get('routes', [])
    routes += manifest.get('reader_hierarchy', {}).get('routes', [])
    routes += [route for route in manifest.get('lean_learning_route', {}).get('routes', []) if route not in routes]
    routes += [route for route in manifest.get('lean_course_v7', {}).get('routes', []) if route not in routes]
    routes += [HUB + 'non-lean/workbook/index.html', HUB + 'non-lean/workbook/normalization/index.html',
               HUB + 'non-lean/workbook/levels/d3/index.html', HUB + 'non-lean/workbook/graph/index.html']
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel=channel)
            page = browser.new_page()
            page.on("pageerror", lambda e: failures.append(str(e)))
            for width in (390, 1280):
                page.set_viewport_size({"width": width, "height": 900})
                for theme in THEMES:
                    for n, route in enumerate(routes):
                        page.goto(base + route, wait_until="networkidle")
                        page.evaluate("theme => document.documentElement.dataset.theme = theme", theme)
                        settle_math(page)
                        if page.evaluate("document.documentElement.scrollWidth > innerWidth + 2"):
                            failures.append(f"overflow: {route} {width} {theme}")
                        if page.locator("mjx-merror").count():
                            failures.append("math rendering error: " + route)
                        if route == core_route:
                            solution = page.locator('#solution')
                            if solution.get_attribute("open") is not None:
                                failures.append("solution exposed by default")
                            solution.locator("summary").focus()
                            page.keyboard.press("Enter")
                            settle_math(page)
                            if solution.get_attribute("open") is None:
                                failures.append("keyboard solution disclosure failed")
                            if page.evaluate("document.documentElement.scrollWidth > innerWidth + 2"):
                                failures.append("expanded solution overflow")
                        if route.startswith(HUB + 'lean/circuit-foundations/') and route != HUB + 'lean/circuit-foundations/index.html':
                            if not page.locator('#question mjx-container').count():
                                failures.append('circuit foundation notation did not typeset: ' + route)
                            if page.locator('main .qcb-disclosure[open]').count():
                                failures.append('circuit foundation details exposed by default: ' + route)
                            for panel_id in ('setup', 'obligations', 'evidence'):
                                panel = page.locator('#' + panel_id)
                                panel.locator(':scope > summary').focus()
                                page.keyboard.press('Enter')
                                settle_math(page)
                                if panel.get_attribute('open') is None:
                                    failures.append('circuit foundation disclosure failed: ' + route + panel_id)
                                if page.evaluate('document.documentElement.scrollWidth > innerWidth + 2') or page.locator('mjx-merror').count():
                                    failures.append('circuit foundation expanded rendering failed: ' + route + panel_id)
                            if not page.locator('#evidence a[href*="lean-graph/index.html?focus="]').count():
                                failures.append('circuit foundation graph anchors missing: ' + route)
                        page.screenshot(path=str(output / f"reader-{n}-{width}-{theme}.png"), full_page=False)
                        rows.append({"route": route, "width": width, "theme": theme})
            # Every new semantic question, with the actual expanded formal proof.
            for width in (390, 1280):
                page.set_viewport_size({"width": width, "height": 900})
                for theme in THEMES:
                    for cluster, expected in manifest["public_semantic_diagnostics"]["clusters"].items():
                        route = HUB + "diagnostics/" + cluster + "/index.html"
                        page.goto(base + route, wait_until="networkidle")
                        page.evaluate("t => document.documentElement.dataset.theme = t", theme)
                        if page.locator('.qcb-disclosure[open]').count():
                            failures.append("diagnostic answers exposed by default: " + route)
                        probes = page.locator('[data-qcb-diagnostic]')
                        if probes.count() != expected:
                            failures.append("diagnostic questions missing: " + route)
                        for n in range(probes.count()):
                            probe = probes.nth(n)
                            probe_id = probe.get_attribute('data-qcb-diagnostic')
                            opened = True
                            for kind in ('answer', 'rubric', 'formal', 'proof'):
                                panel = page.locator('#' + kind + '-' + probe_id)
                                panel.locator(':scope > summary').focus()
                                page.keyboard.press('Enter')
                                settle_math(page)
                                if panel.get_attribute('open') is None:
                                    opened = False
                                    failures.append("diagnostic keyboard disclosure failed: " + kind + '-' + probe_id)
                            if (not probe.locator('[data-qcb-diagnostic-target]').is_visible()
                                    or page.evaluate("document.documentElement.scrollWidth > innerWidth + 2")):
                                failures.append("expanded diagnostic target/proof overflow or hidden: " + probe_id)
                            diagnostic_rows.append({'probe_id': probe_id, 'width': width, 'theme': theme,
                                                    'four_panels_opened': opened})
                        page.screenshot(path=str(output / f"diagnostic-{cluster}-{width}-{theme}.png"), full_page=False)
            # Every core, not merely one flattering sample: folded defaults and layout.
            # Optional course deep-links open only the selected panel, with all inputs.
            from website.scripts.quantumcomputingbench import course_reader
            plan, views, _ = course_reader(provider)
            for width in (390, 1280):
                page.set_viewport_size({"width": width, "height": 900})
                for entry in plan["entries"]:
                    route = HUB + "cores/" + entry["core_id"] + "/index.html#course"
                    page.goto(base + route, wait_until="networkidle")
                    settle_math(page)
                    if provider is not None and (page.locator('[data-qcb-evidence-epochs]').count() != 1
                            or not page.locator('[data-qcb-evidence-epochs]').is_visible()):
                        failures.append('missing or hidden evidence epoch disclosure: ' + route)
                    panel = page.locator('#course')
                    if panel.get_attribute('open') is None:
                        failures.append('course deep-link did not open: ' + route)
                    summary_box = panel.locator(':scope > summary').bounding_box()
                    header_box = page.locator('.mobile-header').bounding_box()
                    if header_box and header_box['height'] and summary_box['y'] < header_box['y'] + header_box['height']:
                        failures.append('course heading hidden beneath sticky header: ' + route)
                    if page.locator('#solution[open], #hint[open], #lean[open]').count():
                        failures.append('course deep-link exposed another panel: ' + route)
                    expected = len(views[entry['view_id']]['task']['nodes'])
                    if panel.locator('.qcb-obligations > li').count() != expected:
                        failures.append('course graph dropped obligations: ' + route)
                    if page.evaluate("document.documentElement.scrollWidth > innerWidth + 2"):
                        failures.append('expanded course overflow: ' + route)
                    course_rows.append({'core_id': entry['core_id'], 'width': width, 'obligations': expected})
            page.set_viewport_size({"width": 390, "height": 900})
            for core in catalog["cores"]:
                route = HUB + "cores/" + core["core_id"] + "/index.html"
                page.goto(base + route, wait_until="domcontentloaded")
                settle_math(page)
                if page.locator('.qcb-disclosure[open]').count():
                    failures.append("unfolded answer/evidence: " + route)
                if page.evaluate("document.documentElement.scrollWidth > innerWidth + 2"):
                    failures.append("core overflow: " + route)
            # Check actual expanded targets/proofs, not only folded companions.
            for core in catalog.get("withheld_cores", []):
                route = HUB + "cores/" + core["core_id"] + "/index.html"
                page.goto(base + route, wait_until="domcontentloaded")
                if not page.locator('[data-qcb-withheld]').count() or page.locator('#solution, #hint, #rubric').count():
                    failures.append("quarantine notice exposed original exercise content: " + route)
                if page.evaluate("document.documentElement.scrollWidth > innerWidth + 2"):
                    failures.append("quarantine notice overflow: " + route)
                withdrawal_rows.append({"core_id": core["core_id"], "width": 390, "excluded_from_reader": True})
            # check_site also checks ordinary search and reader JSON exclusion.
            for width in (390, 1280):
                page.set_viewport_size({"width": width, "height": 900})
                for theme in THEMES:
                    for core in catalog["cores"]:
                        revision = core.get("question_successor")
                        if not revision:
                            continue
                        route = HUB + "cores/" + core["core_id"] + "/index.html"
                        page.goto(base + route, wait_until="networkidle")
                        page.evaluate("t => document.documentElement.dataset.theme = t", theme)
                        notice = page.locator('[data-qcb-question-version]')
                        if notice.get_attribute('data-qcb-question-version') != str(core['question_version']):
                            failures.append('question revision notice missing: ' + route)
                        panel = page.locator('#revision')
                        if panel.get_attribute('open') is not None:
                            failures.append('revision details unfolded by default: ' + route)
                        panel.locator('summary').focus()
                        page.keyboard.press('Enter')
                        settle_math(page)
                        if panel.get_attribute('open') is None or any(value not in panel.inner_text() for value in
                                (revision['predecessor_contract_hash'], core['contract_hash'])):
                            failures.append('question contract lineage disclosure failed: ' + route)
                        convention_revision = 'conventions' in revision['changed_contract_fields']
                        assumption_revision = 'assumptions' in revision['changed_contract_fields']
                        if assumption_revision:
                            active = page.locator('#assumptions [data-qcb-active-assumptions] > li')
                            old = panel.locator('[data-qcb-original_assumptions] > li')
                            current = panel.locator('[data-qcb-current_assumptions] > li')
                            if (not source_list_matches(active, revision['current_assumptions'])
                                    or not source_list_matches(old, revision['original_assumptions'])
                                    or not source_list_matches(current, revision['current_assumptions'])
                                    or page.locator('[data-qcb-assumption-revision="2"]').count() != 1):
                                failures.append('active/historical assumptions not exactly distinguished: ' + route)
                        if convention_revision and (page.locator('[data-qcb-convention-revision="2"]').count() != 1
                                    or not source_list_matches(page.locator('#assumptions [data-qcb-active-conventions] > li'), revision['current_conventions'])
                                    or not source_list_matches(panel.locator('[data-qcb-original_conventions] > li'), revision['original_conventions'])
                                    or not source_list_matches(panel.locator('[data-qcb-current_conventions] > li'), revision['current_conventions'])
                                    or 'Historical conventions (audit only)' not in panel.inner_text()
                                    or 'Current conventions' not in panel.inner_text()):
                            failures.append('active/historical conventions not distinguished: ' + route)
                        if page.locator('#solution').get_attribute('open') is not None:
                            failures.append('revision disclosure exposed solution: ' + route)
                        if page.evaluate('document.documentElement.scrollWidth > innerWidth + 2'):
                            failures.append(f'expanded question revision overflow: {route} {width} {theme}')
                        panel.scroll_into_view_if_needed()
                        page.screenshot(path=str(output / f"revision-{core['core_id']}-{width}-{theme}.png"))
                        revision_rows.append({'core_id': core['core_id'], 'width': width, 'theme': theme,
                                              'old_and_new_contracts_checked': True, 'solution_remained_folded': True,
                                              'conventions_checked': convention_revision,
                                              'assumptions_checked': assumption_revision})
                    for core in catalog["cores"]:
                        formal = core["views"].get("lean")
                        if not formal:
                            continue
                        route = HUB + "cores/" + core["core_id"] + "/index.html#lean"
                        page.goto(base + route, wait_until="networkidle")
                        page.evaluate("t => document.documentElement.dataset.theme = t", theme)
                        panel = page.locator('#lean')
                        if panel.get_attribute("open") is None:
                            failures.append("formal fragment did not open companion: " + route)
                            panel.locator(':scope > summary').click()
                        if formal["formal_context"]["target"] not in panel.inner_text():
                            failures.append("formal target changed: " + route)
                        if page.locator('#solution').get_attribute("open") is not None:
                            failures.append("formal navigation exposed NL solution: " + route)
                        proof = page.locator('#lean-reference')
                        if proof.get_attribute("open") is not None:
                            failures.append("formal reference exposed by default: " + route)
                        proof.locator('summary').focus()
                        page.keyboard.press("Enter")
                        settle_math(page)
                        if proof.get_attribute("open") is None or formal["reference_proof"] not in proof.inner_text():
                            failures.append("formal proof keyboard disclosure failed: " + route)
                        if page.evaluate("document.documentElement.scrollWidth > innerWidth + 2"):
                            failures.append(f"expanded formal overflow: {route} {width} {theme}")
                        contrast = panel.locator('pre').evaluate_all("""blocks => Math.min(...blocks.map(pre => {
                          const rgb = text => text.match(/[\\d.]+/g).slice(0,3).map(Number);
                          const lum = text => rgb(text).map(v => v/255).map(v => v <= .04045 ? v/12.92 : ((v+.055)/1.055)**2.4)
                            .reduce((s,v,i) => s+v*[.2126,.7152,.0722][i],0);
                          const foreground = lum(getComputedStyle(pre.querySelector('code')).color);
                          const background = lum(getComputedStyle(pre).backgroundColor);
                          return (Math.max(foreground,background)+.05)/(Math.min(foreground,background)+.05);
                        }))""")
                        if contrast < 4.5:
                            failures.append(f"formal code contrast below 4.5: {route} {theme}: {contrast}")
                        panel.scroll_into_view_if_needed()
                        page.screenshot(path=str(output / f"formal-{core['core_id']}-{width}-{theme}.png"))
                        formal_rows.append({"core_id": core["core_id"], "width": width, "theme": theme,
                                            "target_and_reference_checked": True, "code_contrast_ratio": contrast})
            page.set_viewport_size({"width": 390, "height": 900})
            page.goto(base + HUB + "non-lean/state-preparation/structured_preparation/index.html", wait_until="networkidle")
            total = page.locator('[data-qcb-card]').count()
            page.locator('[data-qcb-query]').fill('not-a-real-exercise-29815')
            if page.locator('[data-qcb-card]:visible').count():
                failures.append("empty search not respected")
            page.locator('[data-qcb-query]').fill('')
            if page.locator('[data-qcb-card]:visible').count() != total:
                failures.append("search reset lost questions")
            page.goto(base + core_route + '#graph', wait_until="networkidle")
            graph = page.locator('[data-qcb-graph]').first
            if not graph.count():
                failures.append("no actual graph link")
            else:
                graph.click()
                page.wait_for_load_state("networkidle")
                page.wait_for_function("document.body.textContent.includes('Focused exact shared identity:')")
            if manifest.get('sealed_assessment', {}).get('schema_version') == 'qcb.assessment_reader.v3':
                assessment = HUB + 'run/assessment/'
                page.goto(base + assessment, wait_until="networkidle")
                page.get_by_role('link', name='Choose a training profile').click()
                page.wait_for_url(base + assessment + 'training-profiles/index.html')
                for label, hash_key in (
                    ('Download baseline', 'training_download_sha256'),
                    ('Download family profile', 'family_training_download_sha256'),
                ):
                    with page.expect_download() as event:
                        page.get_by_role('link', name=label, exact=True).click()
                    actual = hashlib.sha256(event.value.path().read_bytes()).hexdigest()
                    if actual != manifest['sealed_assessment'][hash_key]:
                        failures.append('assessment training download mismatch: ' + label)
                page.goto(base + assessment + 'coverage/index.html', wait_until="networkidle")
                panel = page.locator('#study-contracts')
                if panel.get_attribute('open') is not None:
                    failures.append('assessment study metadata unfolded by default')
                panel.locator(':scope > summary').focus()
                page.keyboard.press('Enter')
                if panel.get_attribute('open') is None or panel.locator('[id^="study-"]').count() != 4:
                    failures.append('assessment coverage cannot disclose four study contracts')
                if page.evaluate("document.documentElement.scrollWidth > innerWidth + 2"):
                    failures.append('expanded assessment study contract overflow')
                page.screenshot(path=str(output / 'assessment-study-contracts-mobile.png'))
            ecosystem_checks = check_ecosystem(page, base, root, manifest, output)
            workbook_checks = check_workbook(page, base, root, manifest, output, provider=provider)
            hierarchy_checks = check_hierarchy(page, base, root, manifest, output)
            browser.close()
        if not failures:
            checks = {key: True for key in checks}
    except Exception as error:  # noqa: BLE001 -- retain browser failure evidence, then fail the gate.
        failures.append(type(error).__name__ + ": " + str(error))
    finally:
        server.shutdown()
        server.server_close()
    report = {"schema_version": 1, "catalog_hash": manifest["catalog_hash"],
              "reader_source_digest": manifest["reader_source_digest"], "source_commit": manifest["source_commit"],
              "browser_channel": channel or "playwright-chromium", "checks": checks,
              "route_viewport_theme_checks": rows, "all_core_mobile_checks": len(catalog["cores"]),
              "native_formal_panel_checks": formal_rows,
              "withdrawal_notice_checks": withdrawal_rows,
              "question_revision_checks": revision_rows,
              "experimental_course_panel_checks": course_rows,
              "semantic_diagnostic_panel_checks": diagnostic_rows,
              "ecosystem": ecosystem_checks,
              "supplementary_workbook": workbook_checks,
              "hierarchy": hierarchy_checks,
              "presentation_digest": manifest["presentation"]["digest"],
              "runtime_registry_hash": manifest["runtime_registry_hash"],
              "failures": failures, "manual_visual_review": "not asserted by this script",
              "question_only_search": "Exact question summaries checked by check_site; reference answers are not indexed."}
    (output / "browser-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if failures:
        raise SystemExit("Reader browser failures:\n" + "\n".join(failures))
    print(f"QCB browser checks passed: {len(rows)} combinations, {len(catalog['cores'])} core pages")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("_out/qcb-browser"))
    parser.add_argument("--browser-channel", choices=("chrome", "msedge"))
    parser.add_argument("--qa-version", choices=("qcb-current-lean433-v1",))
    args = parser.parse_args()
    from website.scripts.qcb_current_reader import load_provider
    run(args.root, args.output, args.browser_channel, provider=load_provider(args.qa_version))
