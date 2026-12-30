"""Compile the experimental instrument from source and check its public proof roots."""
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
INPUTS = {
    "qit-first-slice/FirstSlice.lean": "ac2f4f74e1ff523067adfc09ff5711a64d70330b669119ee61f67a133af91eb5",
    "qasc-ch9/ExactConsumer.lean": "cc07aed9366c36ff665e5d52d9d0b97baab399a90fcc7e681884d4a9d984e412",
}
MODULES = ("MixedInstrument", "ExtendedInstrument", "SignalOperators", "SignalInstrument",
           "InstrumentChecks")
ROOTS = """
effect_positive branch_positive trace_effect trace_weight weight_nonneg zero_iff
conditioned_density discard_trace discard_density weight_sum probabilities
extended_product extended_effect extended_complete extended_instrument
signal_complete signal_action recorded_complete recorded_density
clean_branch clean_weight clean_distribution clean_conditioned
""".split()
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}


def main():
    if not os.environ.get("LEAN_PATH"):
        raise SystemExit("Run under lake env with the pinned dependencies.")
    with TemporaryDirectory(prefix="instrument-") as tmp:
        paths = [os.path.abspath(p) for p in os.environ["LEAN_PATH"].split(os.pathsep) if p]
        env = dict(os.environ, LEAN_PATH=os.pathsep.join([tmp, *paths]))
        for name, expected in INPUTS.items():
            if sha256((EXPERIMENTS / name).read_bytes()).hexdigest() != expected:
                raise SystemExit(f"Check the upstream contract again for {name}.")
        sources = [EXPERIMENTS / name for name in INPUTS] + [HERE / f"{m}.lean" for m in MODULES]
        for src in sources:
            output = Path(tmp) / f"{src.stem}.olean"
            subprocess.run(["lean", "-DwarningAsError=true", "-o", str(output), src.name],
                           cwd=src.parent, env=env, check=True)
            print("Checked", src.name, flush=True)
        audit = Path(tmp) / "Audit.lean"
        audit.write_text("import InstrumentChecks\n" + "".join(
            f"#print axioms QITInstrument.{name}\n" for name in ROOTS), encoding="utf-8")
        result = subprocess.run(["lean", "-DwarningAsError=true", audit.name], env=env,
                                cwd=tmp, check=True, stdout=subprocess.PIPE, encoding="utf-8")
        seen = []
        for name, deps in re.findall(
                r"'QITInstrument\.(\w+)' depends on axioms:\s*\[([^\]]*)\]", result.stdout):
            if {a.strip() for a in deps.split(",")} - ALLOWED:
                raise SystemExit(f"Unexpected axioms for {name}: {deps}")
            seen.append(name)
        if sorted(seen) != sorted(ROOTS):
            raise SystemExit(f"Check axiom report for unexpected or missing declarations: {seen}")
        print(f"Checked axiom dependencies of {len(ROOTS)} roots.")


if __name__ == "__main__":
    main()
