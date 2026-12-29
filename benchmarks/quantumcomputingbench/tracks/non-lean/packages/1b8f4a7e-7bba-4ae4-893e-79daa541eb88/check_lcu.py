"""Check the two-sided LCU candidates and optionally export just the prompts."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "reconciliation"))
from packet_audit import run

PIN = "9ad733f2ccca0f59162017a8bcbdcf22be177ed1acc0b9cf5c58dec1707dacf7"

if __name__ == "__main__":
    run(HERE, PIN, __doc__)
