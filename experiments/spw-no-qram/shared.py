"""Use the same gate alphabet, controls and costs as the other experiments."""
import sys
from pathlib import Path

_root = Path(__file__).resolve().parents[1]
for _name in ("lcu-workspace", "phase-gradient"):
    _folder = str(_root / _name)
    if _folder not in sys.path:
        sys.path.insert(0, _folder)

from gates import inverse, line, lower, mcx, tally
from gradient import adder
from lcu import _match


def emit(trace, topology):
    if topology == "logical":
        return iter(trace)
    if topology == "all":
        return lower(trace)
    if topology == "line":
        return line(lower(trace))
    raise ValueError("expected logical, all or line")
