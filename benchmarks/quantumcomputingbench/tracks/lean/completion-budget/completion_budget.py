"""Count the provider turns, actions and checks needed in a fresh formal session."""

from qcb_lean_course import validate_course
from qcb_proof_session import validate_task


_EXTRAS = {
    "minimum": (),
    "one_search": ("search",),
    "one_explanation": ("explain",),
    "one_failed_check": ("failure",),
    "explanation_and_failed_check": ("explain", "failure"),
    "all_three": ("search", "explain", "failure"),
}


def _settings(profile):
    """Read only the count ceilings and formal condition, even from a blank template."""
    try:
        condition = profile["condition"]
        mode, exposure = condition["mode"], condition["exposure"]
        limits = profile["session_limits"]
        caps = dict(provider_calls=profile["limits"]["max_calls"], actions=limits["max_actions"],
                    verifier_calls=limits["max_verifier_calls"], searches=limits["max_searches"])
        if (profile["schema_version"] == "qcb.agentic_run_config.v1"
                and condition["purpose"] == "formal_proof"
                and mode in ("root_only", "proof_dag")
                and exposure in ("approved_interface", "closed_book")
                and all(type(n) is int and 1 <= n <= 100000 for n in caps.values())
                and caps["provider_calls"] <= 32):
            return dict(mode=mode, exposure=exposure, ceilings=caps,
                        model_performance_measured=False, execution_performed=False)
    except (KeyError, TypeError):
        pass
    raise ValueError("Invalid formal condition or count ceilings")


def _scenarios(nodes, settings):
    # The final replay needs its own finish turn even when the root passed.
    base = (nodes if settings["mode"] == "proof_dag" else 1) + 1
    for name, extras in _EXTRAS.items():
        if "search" in extras and settings["exposure"] == "closed_book":
            yield name, None
            continue
        actions = base + len(extras)
        required = dict(provider_calls=actions, actions=actions,
                        verifier_calls=base + extras.count("failure"), searches=extras.count("search"))
        exceeded = [key for key, value in required.items() if value > settings["ceilings"][key]]
        yield name, dict(required=required, exceeds=exceeded, fits_counts=not exceeded)


def completion_budget(task, profile):
    """Check a trusted evaluator task. The session validator requires a connected AND DAG."""
    settings = _settings(profile)
    try:
        nodes = len(validate_task(task)["nodes"])
    except (KeyError, TypeError, ValueError, OverflowError):
        pass
    else:
        return {**settings, "scenarios": dict(_scenarios(nodes, settings))}
    raise ValueError("Invalid evaluator task")


def _course_sizes(plan):
    """Use recorded counts only. The caller supplies a previously validated course."""
    try:
        entries = plan["entries"]
        if (plan["schema_version"] != "qcb.lean_course.v1"
                or type(entries) is not list or not entries):
            raise ValueError
        for field in ("core_id", "view_id"):
            keys = [entry[field] for entry in entries]
            if any(type(key) is not str or not key.strip() for key in keys) or len(set(keys)) != len(keys):
                raise ValueError
        sizes = []
        for entry in entries:
            graph = entry["topology"]
            n = graph["obligation_nodes"]
            if (graph["evidence_class"] != "evaluator_supplied_AND_obligation_graph"
                    or type(n) is not int or not 1 <= n <= 32):
                raise ValueError
            sizes.append(n)
        return sizes
    except (KeyError, TypeError, ValueError):
        pass
    raise ValueError("Invalid course count metadata")


def course_budget(plan, profile):
    """Return aggregate counts only, with the same fresh budget for each entry."""
    settings = _settings(profile)
    sizes = _course_sizes(plan)
    totals, peak = {}, {}
    for size in sizes:
        for name, row in _scenarios(size, settings):
            if row is None:
                totals[name] = peak[name] = None
                continue
            if name not in totals:
                peak[name] = dict.fromkeys(settings["ceilings"], 0)
                totals[name] = dict(fits_counts=0, short=0, exceeds=dict.fromkeys(settings["ceilings"], 0))
            for key, amount in row["required"].items():
                peak[name][key] = max(peak[name][key], amount)
            counts = totals[name]
            counts["fits_counts" if row["fits_counts"] else "short"] += 1
            for key in row["exceeds"]:
                counts["exceeds"][key] += 1
    return {**settings, "entries": len(sizes), "scenarios": totals, "peak_required": peak,
            "topology_rechecked": False}


def validated_budget(provider, profile):
    """Recompute the current course topology from its trusted evaluator tasks."""
    settings = _settings(profile)
    try:
        plan, views, _ = provider.course_reader()
        catalog, _, graph = provider.catalog()
        plan = validate_course(plan, views, catalog, graph)
        for entry in plan["entries"]:
            # Reader entries may omit the execution registry's restrictions.
            view = views[entry["view_id"]]
            for metadata in (entry, view.get("entry", {})):
                if not isinstance(metadata, dict):
                    raise ValueError
                for key, field in (("allowed_modes", "mode"), ("allowed_exposures", "exposure")):
                    if key in metadata and (type(metadata[key]) is not list or settings[field] not in metadata[key]):
                        raise ValueError
        result = course_budget(plan, profile)
    except (AttributeError, KeyError, TypeError, ValueError, OverflowError):
        pass
    else:
        return {**result, "topology_rechecked": True}
    raise ValueError("Course or evaluation condition mismatch")
