"""One-sided masked-neighbor detection with physical queries and fresh readout."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import product

from access import Access, integer
from shared import _match, emit, inverse, tally


@dataclass(frozen=True)
class Detector:
    access: Access
    row: int
    mask: int
    pattern: int

    def __post_init__(self):
        limit = (1 << self.access.n)-1
        for value in (self.row, self.mask, self.pattern):
            integer(value, 0, limit)
        if self.pattern & ~self.mask:
            raise ValueError("pattern sets unmasked bits")

    def check(self, slot):
        return (self.access.column(slot, self.row) & self.mask) == self.pattern

    def exact_classical(self):
        """An additional deterministic shortcut for a narrow affine output set."""
        a = self.access
        length = a.n-self.mask.bit_count()
        if a.kind == "array" or length >= a.k:
            return any(self.check(i) for i in range(1 << a.k))
        m, b = a.data
        N = 1 << a.n
        inv = pow(m, -1, N)
        free = tuple(j for j in range(a.n) if not (self.mask >> j) & 1)
        for values in product((0, 1), repeat=length):
            y = self.pattern + sum(v << j for v, j in zip(values, free, strict=True))
            if ((y-self.row-b)*inv) % N < 1 << a.k:
                return True
        return False

    def blocks(self):
        """All blocks are chronological. Only the selector and flag may finish live."""
        plan = self.access
        f = plan.flag
        wires = tuple(j for j in range(plan.n) if (self.mask >> j) & 1)
        value = sum(((self.pattern >> j) & 1) << i for i, j in enumerate(wires))
        row = tuple(("x", plan.n+j) for j in range(plan.n) if (self.row >> j) & 1)
        slots = tuple(range(plan.k))
        uniform = tuple(("h", i) for i in slots)
        minus = (("x", f), ("h", f))
        return {
            "start": row + uniform + minus,
            "query": plan.logical(),
            "test": _match(wires, value, f, plan.scratch),
            "undo": plan.logical(adjoint=True),
            "reflect": uniform + _match(slots, 0, f, plan.scratch) + uniform,
            "reset_flag": inverse(minus),
            "finish": row,
        }

    def trial(self, j, topology="all"):
        """Emit j iterations then verify coherently. Measure the flag once."""
        integer(j)
        blocks = self.blocks()
        check = ("query", "test", "undo")

        def program():
            yield from blocks["start"]
            for _ in range(j):
                for part in (*check, "reflect"):
                    yield from blocks[part]
            yield from blocks["reset_flag"]
            for part in check:
                yield from blocks[part]
            yield from blocks["finish"]

        return emit(program(), topology)

    def budget(self, g, bits, topology="all"):
        """Promise p=0 or p>=2^-g. False-negative probability <= 2^-bits."""
        a = self.access
        integer(g, 0, a.k)
        integer(bits, 1)
        count = 3*bits
        random_bits = (g+1)//2
        size = 1 << random_bits
        parts = {name: tally(a.width, emit(trace, topology))
                 for name, trace in self.blocks().items()}

        def total(iterations):
            shots = 2*count
            repeats = {"reflect": iterations}
            for key in ("query", "test", "undo"):
                repeats[key] = shots + iterations
            totals = Counter()
            depth = 0
            for name, part in parts.items():
                uses = repeats.get(name, shots)
                totals.update({k: v*uses for k, v in part["counts"].items()})
                depth += uses*part["depth"]
            return dict(gates=sum(totals.values()), counts=dict(totals),
                        t_count=totals["t"]+totals["tdg"], depth_upper=depth,
                        forward=shots+iterations, inverse=shots+iterations, controlled=0)

        checks = min(1 << a.k, bits << g)
        sampled = checks < (1 << a.k)
        # Each addition uses n full adders. Two XOR, two AND and one OR per cell.
        adds = 1 if a.kind == "array" else a.data[0].bit_count()+2
        inverse_check = a.kind == "affine" and a.n-self.mask.bit_count() < a.k
        return {
            "exact_classical": dict(mode="invert" if inverse_check else "scan",
                                    checks_upper=1 << (a.n-self.mask.bit_count() if inverse_check else a.k)),
            "topology": topology, "width": a.width, "blocks": parts,
            "pairs": count, "range_size": size, "measurements": 2*count,
            "zero_inputs": 2*count*a.width, "or_gates": 2*count-1,
            "coin_bits": count*random_bits,
            "worst": total(count*(size-1)),
            "mean": total(Fraction(count*(size-1), 2)),
            "classical": dict(checks=checks, sampled=sampled,
                              coin_bits=checks*a.k if sampled else 0,
                              array_bits_read=checks*a.n if a.kind == "array" else 0,
                              full_adder_cells=checks*a.n*adds,
                              boolean_gates=checks*(5*a.n*adds+3*a.n-1)+checks-1),
        }


def workload(epochs, g, bits, topology="all"):
    """One detector and positive reuse count per complete input replacement."""
    results = []
    totals = Counter()
    for det, uses in epochs:
        integer(uses, 1)
        a = det.access
        ledger = det.budget(g, bits, topology)
        # Store all seven blocks once. Fixed-width op plus three wire fields.
        input_bits = (len(a.data)+3)*a.n
        program = sum(b["gates"] for b in ledger["blocks"].values())
        length_width = program.bit_length()
        header_bits = length_width+1+len(ledger["blocks"])*length_width
        program_bits = header_bits+program*(4+3*(a.width-1).bit_length())
        results.append(dict(uses=uses, data_bits=input_bits, program_bits=program_bits,
                            instructions=program, header_bits=header_bits, ledger=ledger))
        totals.update({
            "input_bits_written": input_bits,
            "instructions_emitted": program,
            "program_bits_written": program_bits,
            "decisions": uses,
            "worst_gates": uses*ledger["worst"]["gates"],
            "mean_gates": uses*ledger["mean"]["gates"],
            "worst_t_count": uses*ledger["worst"]["t_count"],
            "measurements": uses*ledger["measurements"],
            "zero_inputs": uses*ledger["zero_inputs"],
            "coin_bits": uses*ledger["coin_bits"],
            "or_gates": uses*ledger["or_gates"],
            "cached_exact_checks_upper": ledger["exact_classical"]["checks_upper"],
            "cached_decision_reads": uses-1,
        })
        totals.update({"classical_"+key: uses*value
                       for key, value in ledger["classical"].items() if key != "sampled"})
        totals.update({"cached_classical_"+key: value
                       for key, value in ledger["classical"].items() if key != "sampled"})
    if not results:
        raise ValueError("workload needs an initial epoch")
    return dict(epochs=results, total=dict(totals), updates=len(results)-1,
                peak_program_bits=max(r["program_bits"] for r in results),
                peak_input_bits=max(r["data_bits"] for r in results),
                peak_qubits=max(r["ledger"]["width"] for r in results))
