"""Check phase-gradient candidates and optionally export only the public prompts."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "reconciliation"))
from packet_audit import run

PIN = "87871e15cbf56fe288fb3aff1ca175657d97d0f4b778ded5f502b63a672dc2d9"

if __name__ == "__main__":
    run(HERE, PIN, __doc__)
