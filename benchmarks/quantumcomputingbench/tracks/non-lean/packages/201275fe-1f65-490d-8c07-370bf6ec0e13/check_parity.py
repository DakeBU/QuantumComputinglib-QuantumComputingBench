"""Check the parity and fidelity candidates and optionally export their questions."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "reconciliation"))
from packet_audit import run

PIN = "18e04fe5985f682b2d0a092b8bad2751505c1f136e077becd9347271c4a6c1df"

if __name__ == "__main__":
    run(HERE, PIN, __doc__)
