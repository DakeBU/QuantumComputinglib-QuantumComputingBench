"""Offline search-cost diagnostics for evaluator-owned proof session records."""

_REPORT = "qcb.proof_session_report.v1"
_INTERFACE_FIELDS = {"name", "type", "module", "source_node_id"}
_CHECK_STATUSES = ("verified", "compile_error", "timeout", "verifier_error", "api_error")
_STATUSES = {
    "search": ("returned",),
    "submit": _CHECK_STATUSES,
    "finish": _CHECK_STATUSES,
    "explain": ("recorded",),
}


def _scope(interfaces, routes):
    if not isinstance(interfaces, list) or not 1 <= len(interfaces) <= 128:
        raise ValueError("Expected a bounded interface corpus")
    corpus = {}
    for entry in interfaces:
        if (not isinstance(entry, dict) or entry.keys() != _INTERFACE_FIELDS
                or any(not isinstance(x, str) or not x.strip() for x in entry.values())
                or entry["name"] in corpus):
            raise ValueError("Invalid or duplicate interface")
        corpus[entry["name"]] = entry

    if not isinstance(routes, list) or not 1 <= len(routes) <= 32:
        raise ValueError("Expected bounded whole-root alternatives")
    alternatives = []
    for route in routes:
        if not isinstance(route, dict) or "obligation_id" in route or "provider_obligations" in route:
            raise ValueError("Expected whole-root routes without local obligation fields")
        names = route.get("required_names")
        if (not isinstance(names, list) or not 1 <= len(names) <= len(corpus)
                or any(not isinstance(n, str) or n not in corpus for n in names)
                or len(set(names)) != len(names)):
            raise ValueError("Invalid or out-of-scope route premises")
        alternatives.append(set(names))
    return corpus, alternatives


def _events(report):
    if (not isinstance(report, dict) or report.get("schema_version") != _REPORT
            or report.get("exposure") not in ("approved_interface", "closed_book")):
        raise ValueError("Unsupported session report or exposure")
    limits, metrics, events = report.get("limits"), report.get("metrics"), report.get("events")
    if (not isinstance(limits, dict) or not isinstance(metrics, dict)
            or any(type(limits.get(k)) is not int or not 1 <= limits[k] <= 100_000
                   for k in ("max_actions", "max_searches"))
            or not isinstance(events, list) or len(events) > limits["max_actions"]
            or type(metrics.get("actions")) is not int or not 0 <= metrics["actions"] <= len(events)
            or type(metrics.get("retrieval_calls")) is not int
            or not 0 <= metrics["retrieval_calls"] <= min(metrics["actions"], limits["max_searches"])):
        raise ValueError("Invalid event or search budget")
    return events


def _event(event, *, charged, finished):
    if (not isinstance(event, dict) or "action" not in event
            or not isinstance(event.get("response"), dict)):
        raise ValueError("Invalid session event")
    action, response = event["action"], event["response"]
    kind = action.get("kind") if isinstance(action, dict) else None
    status = response.get("status")
    # ProofSession checks the deadline, then completion, then the action kind.
    # Even non-object JSON actions and normalized invalid inputs can be logged.
    if not charged:
        expected = ("blocked", "BUDGET_EXHAUSTED")
    elif finished:
        expected = ("blocked", "API_BLOCKED")
    elif not isinstance(kind, str) or kind not in _STATUSES:
        expected = ("rejected", "API_BLOCKED")
    else:
        expected = None
    if expected is not None:
        if (status, response.get("failure_class")) != expected or "entries" in response:
            raise ValueError("Inconsistent rejected or blocked event")
    elif (status not in ("blocked", "rejected", *_STATUSES[kind])
          or ("entries" in response) != (status == "returned")):
        raise ValueError("Inconsistent action and response")
    return kind, status, response


def _returned(response, corpus):
    entries = response["entries"]
    if (response.get("mathematical_credit") is not False
            or not isinstance(entries, list) or len(entries) > 6):
        raise ValueError("Invalid search response")
    names = set()
    for entry in entries:
        name = entry.get("name") if isinstance(entry, dict) else None
        if (not isinstance(name, str) or name in names or name not in corpus
                or entry != corpus[name]):
            raise ValueError("Unknown, changed or duplicate returned interface")
        names.add(name)
    return names


def retrieval_budget(report, interfaces, routes):
    """Summarize observed search prefixes for an already matched session and rubric.

    Pass the evaluator's task interfaces and whole-root routes, never local
    obligation groups. No proof text, query, identifier or route is emitted.
    """
    events = _events(report)
    available = report["exposure"] == "approved_interface"
    corpus, alternatives = _scope(interfaces, routes) if available else ({}, [])
    targets = set().union(*alternatives)

    found = set()
    first_complete = before_submit = None
    submitted = finished = False
    calls = blocked = rejected = 0

    def point():
        if not available:
            return None
        return {"successful_search_calls": calls,
                "curated_target_coverage": len(found) / len(targets),
                "curated_route_complete": first_complete is not None}

    curve = [point()] if available else []
    for index, event in enumerate(events):
        # A wall-time block can be logged before the action counter advances.
        charged = index < report["metrics"]["actions"]
        kind, status, response = _event(event, charged=charged, finished=finished)
        if kind == "finish" and status == "verified":
            finished = True
        if kind == "submit" and not submitted:
            submitted = True
            before_submit = point()
        if kind != "search":
            continue
        if status == "blocked":
            blocked += 1
            continue
        if status == "rejected":
            rejected += 1
            continue
        if not available:
            raise ValueError("Search results conflict with closed-book exposure")

        calls += 1
        new = (_returned(response, corpus) & targets) - found
        if new:
            found.update(new)
            if first_complete is None and any(route <= found for route in alternatives):
                first_complete = calls
        curve.append(point())

    if calls != report["metrics"]["retrieval_calls"]:
        raise ValueError("Observed search count differs from session metrics")
    return {
        "status": "observed_curated_interfaces" if available else "not_available_in_this_exposure",
        "successful_search_calls": calls,
        "blocked_search_calls": blocked,
        "rejected_search_calls": rejected,
        "first_complete_route_call": first_complete,
        "first_submit_observed": submitted,
        "before_first_submit": before_submit,
        "coverage_by_call": curve if available else None,
        "final": point(),
    }
