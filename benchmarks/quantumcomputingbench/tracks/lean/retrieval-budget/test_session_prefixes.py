"""Exercise real session records with toy interfaces and no verification calls."""
import asyncio
import itertools
from pathlib import Path
import sys
import unittest

from retrieval_budget import retrieval_budget

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))
try:
    from qcb_capabilities import retrieval_metrics
    from qcb_proof_session import ProofSession, SessionLimits, TASK_SCHEMA
finally:
    sys.path.pop(0)


def synthetic_task():
    task = dict.fromkeys(("core_id", "family", "question", "snapshot_id", "contract_hash",
                          "library_revision", "alignment_status"), "synthetic")
    task.update(schema_version=TASK_SCHEMA, split="train", assumptions=[], conventions=[],
                imports=["Init"], root_id="Root",
                nodes=[dict(id="Root", depends_on=[], target="True")],
                interfaces=[dict(name=name, module="Toy", type="True", source_node_id="synthetic")
                            for name in ("Alpha", "Beta", "Gamma", "Delta")])
    return task


class SessionPrefixes(unittest.TestCase):
    def test_compare_recorded_prefixes(self):
        asyncio.run(self.compare_prefixes())

    async def compare_prefixes(self):
        task = synthetic_task()
        # Only the route fields consumed by the metrics are needed here.
        routes = [dict(id="A", required_names=["Alpha", "Beta"], unscored_dependencies=[]),
                  dict(id="B", required_names=["Gamma", "Beta"], unscored_dependencies=[])]
        rubric = dict(routes=routes, obligation_groups=[])
        actions = ("Alpha", "Beta", "Gamma", "none", "submit", "finish", "Alpha Beta", "")
        for mode, exposure, seq in itertools.product(("root_only", "proof_dag"),
                                                    ("closed_book", "approved_interface"),
                                                    itertools.product(actions, repeat=3)):
            with self.subTest(mode=mode, exposure=exposure, seq=seq):
                session = ProofSession(task, mode=mode, exposure=exposure,
                                       limits=SessionLimits(max_searches=2))
                await session.act({"kind": "unknown"})
                for token in seq:
                    if token in ("submit", "finish"):
                        # Deliberately incomplete. No proof reaches the verifier.
                        await session.act(dict(kind=token, state_id=session.state_id))
                    else:
                        await session.act(dict(kind="search", query=token, state_id=session.state_id))
                report = session.report()
                self.assertEqual(report["metrics"]["verifier_calls"], 0)
                observed = retrieval_budget(report, task["interfaces"], routes)
                final = retrieval_metrics(task, report, rubric)
                self.assertEqual(observed["status"], final["status"])
                self.assertEqual(observed["successful_search_calls"], final["successful_search_calls"])
                if exposure == "closed_book":
                    self.assertIsNone(observed["final"])
                    continue
                fields = ("successful_search_calls", "curated_target_coverage", "curated_route_complete")
                self.assertEqual(observed["final"], {k: final[k] for k in fields})
                if "submit" in seq:
                    prefix = dict(report, events=report["events"][:1 + seq.index("submit")])
                    prior = retrieval_metrics(task, prefix, rubric)
                    self.assertEqual(observed["before_first_submit"], {k: prior[k] for k in fields})
                else:
                    self.assertIsNone(observed["before_first_submit"])
