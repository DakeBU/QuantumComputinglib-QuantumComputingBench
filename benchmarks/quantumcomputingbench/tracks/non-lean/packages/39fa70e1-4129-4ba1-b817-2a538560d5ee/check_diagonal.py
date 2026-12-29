"""Check the signed diagonal candidates and optionally export their questions."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "reconciliation"))
from packet_audit import run

PIN = "dd327fd3ab479efda641c0a95887f1240f05ccddc5e7e83810b20375ac2f7efb"

if __name__ == "__main__":
    run(HERE, PIN, __doc__)
