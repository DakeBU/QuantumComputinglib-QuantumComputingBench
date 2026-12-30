"""Replay only graph shapes with synthetic tasks and compare counts across modes."""

import asyncio
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2] / "src"), str(HERE.parent / "completion-budget")]
try:
    from completion_budget import completion_budget, validated_budget
    from paired_limits import fixture_pair
    from qcb_core import digest
    from qcb_current_admission import load_current_admission
    from test_paired_limits import profiles, run, view
finally:
    del sys.path[:2]


def _shape(source):
    """Retain only node order, parent edges and choice of root."""
    names = {node["id"]: f"n{i}" for i, node in enumerate(source["nodes"])}
    item = view()
    item["task"].update(
        root_id=names[source["root_id"]],
        nodes=[dict(id=names[node["id"]], target="True", depends_on=[names[k] for k in node["depends_on"]])
               for node in source["nodes"]])
    item["entry"]["task_hash"] = digest(item["task"])
    return item


async def _cell(provider, shapes, exposure, calls):
    pair = profiles(exposure, max_calls=calls)
    scenario = "all_three" if exposure == "approved_interface" else "explanation_and_failed_check"
    predictions = [validated_budget(provider, config) for config in pair]
    counts = dict(root_only=0, proof_dag=0)
    for item in shapes:
        episodes, sent = await run(item, pair)
        result = fixture_pair(item, *pair, *episodes)
        for mode, config, sizes in zip(counts, pair, sent, strict=True):
            row = result[mode]
            planned = completion_budget(item["task"], config)["scenarios"][scenario]
            if (row["request_byte_stop_reported"]
                    or row["fixture_protocol_complete"] != planned["fits_counts"]
                    or row["final_replay_sent"] != row["fixture_protocol_complete"]
                    or row["provider_calls"] != min(calls, planned["required"]["provider_calls"])
                    or row["peak_request_bytes"] != max(sizes) or row["total_request_bytes"] != sum(sizes)):
                raise ValueError("Recorded fixture requests disagree with the planned schedule")
            counts[mode] += int(row["fixture_protocol_complete"])
    for mode, summary in zip(counts, predictions, strict=True):
        if summary["entries"] != len(shapes) or counts[mode] != summary["scenarios"][scenario]["fits_counts"]:
            raise ValueError("Fixture completions disagree with course planning")
    return dict(exposure=exposure, cap=calls, pairs=len(shapes), fixture_completions=counts)


async def compare_shapes():
    provider = load_current_admission("qcb-current-lean433-v1")
    _, views, _ = provider.course_reader()
    shapes = [_shape(spec["task"]) for spec in views.values()]
    return [await _cell(provider, shapes, exposure, cap)
            for exposure in ("approved_interface", "closed_book") for cap in (8, 13)]


if __name__ == "__main__":
    print(json.dumps(asyncio.run(compare_shapes()), indent=2, sort_keys=True))
