"""Nearest-neighbor graph phases and their signed local Pauli measurements."""
from dataclasses import dataclass
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

_gate_file = Path(__file__).resolve().parents[1] / "phase-gradient" / "gates.py"
_spec = spec_from_file_location("phase_gradient_gates", _gate_file)
_gates = module_from_spec(_spec)
_spec.loader.exec_module(_gates)
tally, inverse = _gates.tally, _gates.inverse


def _word(x, n):
    if type(x) is not int or x < 0 or x.bit_length() > n:
        raise ValueError("expected a nonnegative integer fitting the register")


@dataclass(frozen=True)
class Setting:
    """Physical X, Y or Z on each active wire. An I wire is left unread."""
    word: int
    axes: str
    sign: int

    def basis(self):
        for i, axis in enumerate(self.axes):
            if axis == "Y":
                yield "sdg", i
            if axis in "XY":
                yield "h", i

    @property
    def mask(self):
        return sum(1 << i for i, v in enumerate(self.axes) if v != "I")

    def outcome(self, bits):
        """Return the signed parity. Pack results at their original wire positions."""
        _word(bits, len(self.axes))
        if bits & ~self.mask:
            raise ValueError("unread positions must be zero")
        return -self.sign if bits.bit_count() & 1 else self.sign


@dataclass(frozen=True)
class PathState:
    """A nonempty S-exponent list, with bit i of edges enabling CZ(i,i+1)."""
    powers: tuple
    edges: int

    def __post_init__(self):
        if not isinstance(self.powers, (tuple, list)) or not self.powers:
            raise ValueError("expected one local phase exponent per wire")
        object.__setattr__(self, "powers", tuple(self.powers))
        for value in self.powers:
            _word(value, 2)
        _word(self.edges, self.n-1)

    @property
    def n(self):
        return len(self.powers)

    def preparation(self):
        gates = [("h", i) for i in range(self.n)]
        for parity in (0, 1):
            for i in range(parity, self.n-1, 2):
                if self.edges >> i & 1:
                    gates.extend((("h", i+1), ("cx", i, i+1), ("h", i+1)))
        for i, p in enumerate(self.powers):
            if p:
                gates.append((("", "s", "z", "sdg")[p], i))
        return tuple(gates)

    def cores(self):
        """Unnormalized Gaussian-integer MPS read low wire first. Scale by 2^(-n/2)."""
        for i, p in enumerate(self.powers):
            active = i > 0 and self.edges >> (i-1) & 1
            height = 2 if i else 1
            width = 2 if i+1 < self.n else 1
            yield tuple(
                tuple(tuple((1j ** (p*x + 2*active*prev*x) if width == 1 or nxt == x else 0)
                            for nxt in range(width)) for prev in range(height))
                for x in (0, 1))

    def axis(self, i, triple):
        """Unsigned local axis on site i given 4*left + 2*center + right."""
        if type(i) is not int or not 0 <= i < self.n:
            raise ValueError("wire outside path")
        _word(triple, 3)
        x = (triple >> 1) & 1
        z = ((triple >> 2) & (self.edges >> (i-1)) if i else 0)
        z ^= triple & (self.edges >> i) & 1
        z ^= x & self.powers[i]
        return "IZXY"[2*x+z]

    def setting(self, s):
        """Conjugate Z^s by the preparation and retain its real sign."""
        _word(s, self.n)
        axes = []
        parity = (s & (s >> 1) & self.edges).bit_count()
        ny = 0
        for i, p in enumerate(self.powers):
            left = (s >> (i-1)) & 1 if i else 0
            x = (s >> i) & 1
            right = (s >> (i+1)) & 1
            axis = self.axis(i, 4*left+2*x+right)
            axes.append(axis)
            if x:
                original_y = (axis == "Y") ^ (p & 1)
                ny += original_y
                parity += (p+original_y)//2
        assert not ny % 2
        return Setting(s, "".join(axes), (-1)**(parity + ny//2))
