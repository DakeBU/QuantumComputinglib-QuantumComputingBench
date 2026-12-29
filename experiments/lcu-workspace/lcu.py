"""Literal one-system-qubit LCU circuits, including address alignment and rejection."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location

from alias_table import Table, make_table, suffix_cubes

# Use the shared lowering without shadowing this experiment's sibling modules.
_gate_file = Path(__file__).resolve().parents[1] / "phase-gradient" / "gates.py"
_spec = spec_from_file_location("phase_gradient_gates", _gate_file)
_gates = module_from_spec(_spec)
_spec.loader.exec_module(_gates)
inverse, line, lower, mcx, tally = _gates.inverse, _gates.line, _gates.lower, _gates.mcx, _gates.tally


def _match(wires, value, target, scratch):
    negative = tuple(("x", w) for i, w in enumerate(wires) if not (value >> i) & 1)
    return negative + mcx(wires, target, scratch) + negative


def _lookup(table, mode, address, label, scratch):
    """XOR the classical sample into the label. Both variants are involutions."""
    b = len(label)
    if mode == "table":
        for a in range(table.size):
            y = table.sample(a)
            for i, w in enumerate(label):
                if (y >> i) & 1:
                    yield from _match(address, a, w, scratch)
    elif mode == "alias":
        row, coin = address[:b], address[b:]
        for u, v in zip(row, label, strict=True):
            yield "cx", u, v
        for j, limit in enumerate(table.keep):
            change = j ^ table.alias[j]
            for base, free in suffix_cubes(limit, table.coin_bits):
                controls = row + coin[free:]
                value = j + ((base >> free) << b)
                for i, w in enumerate(label):
                    if (change >> i) & 1:
                        yield from _match(controls, value, w, scratch)


def _select(controls, value, term, flag, data, scratch):
    x, z, t = term
    if not (x or z or t):
        return
    compute = _match(controls, value, flag, scratch)
    yield from compute
    if t:
        yield ("", "s", "z", "sdg")[t], flag
    if z:
        yield "h", data
        yield "cx", flag, data
        yield "h", data
    if x:
        yield "cx", flag, data
    yield from inverse(compute)


def _compile(trace, topology):
    if topology == "logical":
        return trace
    if topology == "all":
        return lower(trace)
    if topology == "line":
        return line(lower(trace))
    raise ValueError("choose logical, all or line")


@dataclass(frozen=True)
class Plan:
    table: Table
    terms: tuple[tuple[int, int, int], ...]
    mode: str
    placement: str
    flip_address: int | None
    data: int
    right: tuple[int, ...]
    left: tuple[int, ...]
    label: tuple[int, ...]
    flag: int
    scratch: tuple[int, ...]

    @property
    def width(self):
        return self.flag + 1 + len(self.scratch)

    def _prepare(self):
        for w in self.right:
            yield "h", w
        yield from _lookup(self.table, self.mode, self.right, self.label, self.scratch)

    def _apply(self):
        if self.mode == "direct":
            for a in range(self.table.size):
                term = self.terms[self.table.sample(a)]
                yield from _select(self.right, a, term, self.flag, self.data, self.scratch)
        else:
            for j, term in enumerate(self.terms):
                yield from _select(self.label, j, term, self.flag, self.data, self.scratch)

    def _align(self):
        if self.flip_address is not None:
            compute = _match(self.right, self.flip_address, self.flag, self.scratch)
            yield from compute
            yield "z", self.flag
            yield from inverse(compute)
        if self.placement == "swap":
            for u, v in zip(self.right, self.left, strict=True):
                yield "cx", u, v
                yield "cx", v, u
                yield "cx", u, v

    def _unprepare(self):
        # The entire lookup evaluates XOR, so it is its own inverse on clean scratch.
        yield from _lookup(self.table, self.mode, self.left, self.label, self.scratch)
        for w in reversed(self.left):
            yield "h", w

    def _stages(self):
        return (("prepare", self._prepare()), ("select", self._apply()),
                ("align", self._align()), ("unprepare", self._unprepare()))

    def circuit(self, topology="all"):
        """Emit gates in chronological order, with the system on wire zero."""
        for _, trace in self._stages():
            yield from _compile(trace, topology)

    def costs(self, topology="all"):
        """Count the actual list. Stage barriers give an upper bound on depth."""
        counts, parts = Counter(), {}
        for name, trace in self._stages():
            parts[name] = tally(self.width, _compile(trace, topology))
            counts.update(parts[name]["counts"])
        return dict(topology=topology, width=self.width, address=len(set(self.left+self.right)),
                    label=len(self.label), flag=1, scratch=len(self.scratch), parts=parts,
                    counts=dict(counts), t_count=counts["t"]+counts["tdg"],
                    gates=sum(counts.values()), depth_upper=sum(c["depth"] for c in parts.values()))

    def coefficients(self):
        """Signed clean-block weights, with the phases included in the SELECT terms."""
        if self.placement == "disjoint":
            counts = [0]*len(self.terms)
            counts[self.table.sample(0)] = -1 if self.flip_address == 0 else 1
        else:
            counts = list(self.table.counts)
            if self.flip_address is not None:
                counts[self.table.sample(self.flip_address)] -= 2
        return tuple(Fraction(c, self.table.size) for c in counts)

    def errors(self):
        """Compare to the ideal distribution, including the actual unprepare row."""
        size = self.table.size
        alpha = sum(self.table.weights)
        if self.placement == "disjoint":
            overlap = Fraction(-1 if self.flip_address == 0 else 1, size)
        else:
            overlap = 1 - Fraction(2*int(self.flip_address is not None), size)
        defect = sum(abs(q-Fraction(w, alpha))
                     for q, w in zip(self.coefficients(), self.table.weights, strict=True))
        return dict(alpha=alpha, rounding_l1=self.table.error_l1, return_squared=2-2*overlap,
                    normalized_upper=defect, scaled_upper=alpha*defect)


def build(weights, terms, coin_bits, *, mode="alias", placement="shared", flip_address=None):
    """Compile a weighted sum of i^t X^x Z^z terms with a uniform address sampler."""
    table = make_table(weights, coin_bits)
    if mode not in ("alias", "table", "direct") or placement not in ("shared", "disjoint", "swap"):
        raise ValueError("unknown lookup or address placement")
    if mode == "direct" and placement != "shared":
        raise ValueError("direct selection uses one common address")
    if flip_address is not None:
        table.sample(flip_address)
    if not isinstance(terms, (list, tuple)) or len(terms) != len(table.weights):
        raise ValueError("expected one term per weight")
    for term in terms:
        if (not isinstance(term, (list, tuple)) or len(term) != 3
                or any(type(x) is not int for x in term)
                or term[0] not in (0, 1) or term[1] not in (0, 1) or not 0 <= term[2] < 4):
            raise ValueError("expected binary x, z and quarter-turn phase 0 through 3")
    k = table.label_bits + coin_bits
    right = tuple(range(1, 1+k))
    left = right if placement == "shared" else tuple(range(1+k, 1+2*k))
    first = 1 + k*(1 if placement == "shared" else 2)
    label = () if mode == "direct" else tuple(range(first, first+table.label_bits))
    flag = first + len(label)
    scratch = tuple(range(flag+1, flag+1+max(0, k-2)))
    return Plan(table, tuple(map(tuple, terms)), mode, placement, flip_address,
                0, right, left, label, flag, scratch)
