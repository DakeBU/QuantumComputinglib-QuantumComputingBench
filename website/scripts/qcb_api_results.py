"""Render steward-reviewed public metrics, with task-level links to the library."""
from html import escape
from statistics import median


def approved_runs(registry, directory=None):
    from qcb_api_eval import RESULTS, bounded_json, public_result

    directory = RESULTS if directory is None else directory
    runs = []
    for path in sorted(directory.glob("*.json")):
        item = public_result(registry, bounded_json(path, 128_000))
        if path.stem != item["run_id"]:
            raise ValueError("API result file name must match its run ID")
        runs.append(item)
    return sorted(runs, key=lambda item: (item["date_utc"], item["run_id"]), reverse=True)


def render_results(runs):
    if not runs:
        return '<p class="qcb-status-line" data-qcb-results-status="no_model_results">No measured model leaderboard has been published. Community API pilot reports will appear here after review.</p>'
    headings = ("Model and provider", "Answered", "Decision", "Contrast pairs", "Rubric coverage", "Mean rubric")
    rendered = ['<p class="qcb-status-line" data-qcb-results-status="community_api_results">Community-reported API runs on a fixed public pilot. Maintainers recompute scores from submitted records. Model identity and endpoint claims are operator-reported.</p>']
    for track, heading in (("nonlean", "Mathematical answers"), ("semantic", "Semantic contrasts")):
        rows = [row for row in runs if row["track"] == track]
        if not rows:
            continue
        rendered.append(f'<section class="qcb-section"><h2>{heading}</h2><div class="qcb-table-scroll" tabindex="0" role="region" aria-label="{heading}"><table>')
        rendered.append("<thead><tr>" + "".join(f'<th scope="col">{name}</th>' for name in headings) + "</tr></thead><tbody>")
        for row in rows:
            size = row["planned"]
            values = (
                f'{row["answered"]}/{size}',
                f'{row["decision_correct"]}/{size}' if row["decision_correct"] is not None else "—",
                f'{row["pairs_correct"]}/{row["pairs_planned"]}' if row["pairs_correct"] is not None else "—",
                f'{row["reviewed"]}/{size}',
                f'{row["rubric_mean"]:.1%}' if row["rubric_mean"] is not None else "Ungraded",
            )
            rendered.append(f'<tr><th scope="row"><a href="#run-{row["run_id"]}">{escape(row["model"])}</a><br><small>{escape(row["provider"])}</small></th>'
                            + "".join(f"<td>{value}</td>" for value in values) + "</tr>")
        rendered.append("</tbody></table></div></section>")
    rendered.append('<section class="qcb-section"><h2>Run details</h2>')
    for row in runs:
        profile = row["profile"]
        model_names = ", ".join(row["reported_models"]) or "Unavailable"
        durations = [task["elapsed_ms"] for task in row["tasks"] if task["elapsed_ms"] is not None]
        elapsed = f"{median(durations) / 1000:.2f} s per recorded request (median)" if durations else "Unavailable"
        label = escape(row["model"] + " · " + row["provider"] + " · " + row["track"] + " · " + row["date_utc"])
        rendered.append(f'<details class="qcb-disclosure" id="run-{row["run_id"]}"><summary>{label}</summary>')
        rendered.append(f'<p>API-reported model {escape(model_names)}. Output cap {profile["max_output_tokens"]:,} '
                        f'using <code>{escape(profile["token_field"])}</code>. Reasoning setting {escape(profile["reasoning_effort"] or "provider default")}. '
                        f'Timeout {profile["timeout_seconds"]} s. Endpoint protocol <code>{escape(profile["adapter"])}</code>. Scientific inputs <code>{row["source_commit"]}</code>. Collector <code>{row["collector_commit"]}</code>.</p>')
        exposure = profile["known_exposure"].replace("_", " ")
        rendered.append(f"<p>Prior public-material access {exposure} (operator declaration).</p>")
        rendered.append("<p>" + escape(elapsed) + ". " + " · ".join(
            f'{label}: {data["sum"]:,} ({data["observed"]}/{row["planned"]} reported)' if data["sum"] is not None else f"{label}: unavailable"
            for label, data in (("Input tokens", row["usage"]["input_tokens"]), ("Output tokens", row["usage"]["output_tokens"]))) + ".</p>")
        rendered.append("<ul>")
        for task in row["tasks"]:
            links = ", ".join(f'<a href="../../cores/{escape(core)}/index.html">{escape(core)}</a>' for core in task["core_ids"])
            note = str(task["outcome"]).replace("_", " ")
            if task["decision_correct"] is not None:
                note += ", correct decision" if task["decision_correct"] else ", incorrect decision"
            if task["rubric_score"] is not None:
                note += f', {task["review_kind"]} rubric {task["rubric_score"]:.1%}'
            source = f'<a href="../evaluation/graph-evidence/index.html#{escape(task["id"])}">Graph evidence</a>'
            rendered.append(f"<li>{links} · {escape(note)} · {source}</li>")
        rendered.append("</ul></details>")
    return "".join(rendered) + "</section>"
