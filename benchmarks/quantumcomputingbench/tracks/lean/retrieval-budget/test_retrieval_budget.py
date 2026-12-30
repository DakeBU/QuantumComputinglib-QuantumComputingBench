"""Synthetic report fragments only. No task loader, verifier or model."""

import unittest
from copy import deepcopy
from itertools import product

from retrieval_budget import retrieval_budget


def interface(name):
    return {"name": name, "type": "Synthetic", "module": "Toy", "source_node_id": "Synthetic"}


CORPUS = [interface(name) for name in "ABCDEFG"]
ROUTES = [{"required_names": list("ABC")}, {"required_names": list("BD")}]


def event(kind, status, **details):
    return {"action": {"kind": kind}, "response": {"status": status, **details}}


def returned(names=""):
    return event("search", "returned", entries=[interface(n) for n in names], mathematical_credit=False)


def session(*events, exposure="approved_interface"):
    return {"schema_version": "qcb.proof_session_report.v1", "exposure": exposure,
            "limits": {"max_actions": 32, "max_searches": 8}, "events": list(events),
            "metrics": {"actions": len(events),
                        "retrieval_calls": sum(e["response"]["status"] == "returned" for e in events)}}


class RetrievalBudgetTests(unittest.TestCase):
    def test_same_final_coverage_different_cost_and_pre_submission_evidence(self):
        submit = event("submit", "rejected")
        early = retrieval_budget(session(returned("BD"), submit, returned("B"), returned()), CORPUS, ROUTES)
        late = retrieval_budget(session(returned("B"), submit, returned(), returned("BD"),
                                        event("submit", "verified")), CORPUS, ROUTES)
        self.assertEqual(early["final"], late["final"])
        self.assertEqual(early["first_complete_route_call"], 1)
        self.assertEqual(late["first_complete_route_call"], 3)
        self.assertTrue(early["before_first_submit"]["curated_route_complete"])
        self.assertEqual(late["before_first_submit"], {
            "successful_search_calls": 1, "curated_target_coverage": 0.25,
            "curated_route_complete": False})

    def test_empty_repeated_and_unrelated_results_cost_one_call_each(self):
        report = session(event("search", "blocked"), returned(), returned("E"),
                         event("explain", "recorded"), returned("A"), returned("A"),
                         event("search", "rejected"), returned("CD"))
        result = retrieval_budget(report, CORPUS, ROUTES)
        self.assertEqual(result["successful_search_calls"], 5)
        self.assertEqual((result["blocked_search_calls"], result["rejected_search_calls"]), (1, 1))
        self.assertFalse(result["first_submit_observed"])
        self.assertIsNone(result["before_first_submit"])
        self.assertIsNone(result["first_complete_route_call"])
        self.assertEqual([p["curated_target_coverage"] for p in result["coverage_by_call"]],
                         [0, 0, 0, 0.25, 0.25, 0.75])
        self.assertFalse(result["final"]["curated_route_complete"])

    def test_all_two_call_prefixes_of_overlapping_alternatives(self):
        subsets = ["".join(n for n, keep in zip("ABCD", mask) if keep)
                   for mask in product((False, True), repeat=4)]
        for first, second in product(subsets, repeat=2):
            result = retrieval_budget(session(returned(first), returned(second)), CORPUS, ROUTES)
            earliest = None
            for cost, prefix in enumerate(("", first, first + second)):
                complete = "B" in prefix and ("D" in prefix or ("A" in prefix and "C" in prefix))
                if complete and earliest is None:
                    earliest = cost
                self.assertEqual(result["coverage_by_call"][cost], {
                    "successful_search_calls": cost, "curated_target_coverage": len(set(prefix)) / 4,
                    "curated_route_complete": complete})
            self.assertEqual(result["first_complete_route_call"], earliest)

    def test_no_search_and_no_submit_are_distinct(self):
        empty = retrieval_budget(session(), CORPUS, ROUTES)
        attempt = retrieval_budget(session(event("submit", "blocked")), CORPUS, ROUTES)
        self.assertIsNone(empty["before_first_submit"])
        self.assertEqual(attempt["before_first_submit"], empty["final"])
        self.assertEqual(empty["coverage_by_call"], [empty["final"]])
        self.assertEqual(empty["final"]["curated_target_coverage"], 0)

    def test_wall_time_block_can_be_logged_without_charging_an_action(self):
        report = session(returned("B"), event("search", "blocked", failure_class="BUDGET_EXHAUSTED"))
        report["metrics"]["actions"] = 1
        result = retrieval_budget(report, CORPUS, ROUTES)
        self.assertEqual((result["successful_search_calls"], result["blocked_search_calls"]), (1, 1))
        report["events"].reverse()
        with self.assertRaises(ValueError):
            retrieval_budget(report, CORPUS, ROUTES)

    def test_rejected_invalid_inputs_are_inert_but_charged_as_actions(self):
        baseline = retrieval_budget(session(returned("B"), returned("D")), CORPUS, ROUTES)
        for action in (None, False, 1, 2.5, "submit", ["search"], {}, {"kind": "unknown"},
                       {"kind": ["submit"]}, {"kind": {}}, {"invalid_action_hash": "0" * 64},
                       {"invalid_action": "not_json"}):
            invalid = {"action": action, "response": {"status": "rejected", "failure_class": "API_BLOCKED"}}
            report = session(returned("B"), invalid, returned("D"))
            self.assertEqual(retrieval_budget(report, CORPUS, ROUTES), baseline)
            report["metrics"]["retrieval_calls"] = 3
            with self.assertRaises(ValueError):
                retrieval_budget(report, CORPUS, ROUTES)

    def test_invalid_actions_after_completion_or_timeout_need_the_matching_block(self):
        done = event("finish", "verified")
        blocked = event("unknown", "blocked", failure_class="API_BLOCKED")
        expired = event(None, "blocked", failure_class="BUDGET_EXHAUSTED")
        baseline = retrieval_budget(session(returned("BD")), CORPUS, ROUTES)
        for prefix in ([], [done, blocked]):
            report = session(returned("BD"), *prefix, expired)
            report["metrics"]["actions"] -= 1
            self.assertEqual(retrieval_budget(report, CORPUS, ROUTES), baseline)
        for report in (session(blocked), session(event("finish", "compile_error"), blocked),
                       session(expired), session(done, returned()),
                       session(done, event("unknown", "rejected", failure_class="API_BLOCKED"))):
            with self.assertRaises(ValueError):
                retrieval_budget(report, CORPUS, ROUTES)

    def test_invalid_actions_cannot_supply_results_or_hide_malformed_events(self):
        for record in (event("unknown", "rejected"), event(None, "recorded"),
                       event([], "rejected", failure_class="BUDGET_EXHAUSTED"),
                       event({}, "rejected", failure_class="API_BLOCKED", entries=[]),
                       {"response": {"status": "rejected", "failure_class": "API_BLOCKED"}},
                       {"action": [], "response": returned("BD")["response"]}):
            with self.assertRaises(ValueError):
                retrieval_budget(session(record), CORPUS, ROUTES)

    def test_closed_book_has_no_coverage_even_at_zero_cost(self):
        report = session(event("search", "blocked"), event("submit", "compile_error"), exposure="closed_book")
        result = retrieval_budget(report, [], [])
        self.assertEqual(result["status"], "not_available_in_this_exposure")
        self.assertTrue(result["first_submit_observed"])
        for key in ("coverage_by_call", "before_first_submit", "first_complete_route_call", "final"):
            self.assertIsNone(result[key])
        with self.assertRaises(ValueError):
            retrieval_budget(session(returned(), exposure="closed_book"), CORPUS, ROUTES)

    def test_invalid_scope(self):
        for names in ([], ["A", "A"], ["Z"], [None], "A"):
            with self.assertRaises(ValueError):
                retrieval_budget(session(), CORPUS, [{"required_names": names}])
        for corpus, routes in ((CORPUS, []), (CORPUS * 2, ROUTES), ([], ROUTES)):
            with self.assertRaises(ValueError):
                retrieval_budget(session(), corpus, routes)

    def test_nonempty_local_obligation_groups_cannot_complete_a_root_route(self):
        for fields in ({"obligation_id": "local"}, {"provider_obligations": []},
                       {"obligation_id": "local", "provider_obligations": ["other"]}):
            local = {"required_names": ["B"], **fields}
            with self.assertRaises(ValueError):
                retrieval_budget(session(returned("B")), CORPUS, [*ROUTES, local])

    def test_bad_report_cannot_silently_become_zero_or_success(self):
        for change in (
            lambda r: r.update(schema_version="unknown"),
            lambda r: r.update(exposure="unknown"),
            lambda r: r["limits"].update(max_actions=1),
            lambda r: r["limits"].update(max_searches=1),
            lambda r: r["metrics"].update(actions=3),
            lambda r: r["metrics"].update(retrieval_calls=1),
            lambda r: r["metrics"].update(retrieval_calls=True),
            lambda r: r["events"].__setitem__(0, None),
            lambda r: r["events"][0]["action"].update(kind="submit"),
            lambda r: r["events"][0]["response"].update(status="blocked"),
            lambda r: r["events"][0]["response"].update(mathematical_credit=True),
            lambda r: r["events"][0]["response"].pop("entries"),
            lambda r: r["events"][0]["response"]["entries"][0].update(type="Changed"),
        ):
            report = session(returned("B"), returned("D"))
            change(report)
            with self.assertRaises(ValueError):
                retrieval_budget(report, CORPUS, ROUTES)
        for names in ("AA", "Z", "ABCDEFG"):
            with self.assertRaises(ValueError):
                retrieval_budget(session(returned(names)), CORPUS, ROUTES)

    def test_no_input_echo_in_results_or_errors(self):
        marker = "PrivateMarker"
        report = session(returned("A"))
        report["events"][0]["action"]["query"] = marker
        corpus = deepcopy(CORPUS)
        corpus[0]["name"] = report["events"][0]["response"]["entries"][0]["name"] = marker
        routes = [{"required_names": [marker]}]
        original = deepcopy((report, corpus, routes))
        self.assertNotIn(marker, repr(retrieval_budget(report, corpus, routes)))
        self.assertEqual((report, corpus, routes), original)
        with self.assertRaises(ValueError) as error:
            retrieval_budget(report, CORPUS, ROUTES)
        self.assertNotIn(marker, str(error.exception))


if __name__ == "__main__":
    unittest.main()
