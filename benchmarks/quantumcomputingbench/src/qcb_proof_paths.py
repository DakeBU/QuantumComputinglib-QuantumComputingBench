"""Public worked examples. The mathematical cards are shared with a small offline diagnostic."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


@dataclass(frozen=True)
class Card:
    name: str
    title: str
    fact: str
    check: str


@dataclass(frozen=True)
class Route:
    slug: str
    core: str
    module: str
    theorem: str
    edge: str
    title: str
    tags: str
    setup: str
    cards: tuple[Card, ...]
    joins: tuple[tuple[str, str], ...]
    conclusion: str
    proof: str
    limit: str
    witness: str
    probes: tuple[tuple[str, str], ...]


ROUTES = (
    Route("norm", "sp-005", "RealAmplitudePreparation", "normSq_marginal", "conditional-mass-state",
          "Does merging sibling amplitudes preserve the norm?",
          "marginal pair normalization mass probability real state preparation square sum last bit length",
          r"Let \(f\) assign a real amplitude to each word of \(n+1\) bits. Write \(bi\) for prefix \(b\) followed by bit \(i\). Each sibling pair is replaced by its Euclidean length. No normalization or positivity is needed.",
          (Card("marginal", "Group the siblings", r"Set \(m(b)=\sqrt{f(b0)^2+f(b1)^2}\).", "Use the length of the pair, even for negative entries."),
           Card("pairNorm_sq", "Remove the square root", r"For real \(a,c\), \((\sqrt{a^2+c^2})^2=a^2+c^2\).", "The radicand is nonnegative."),
           Card("lastBasisEquiv", "Count each word once", r"Splitting off the last bit bijects words with pairs \((b,i)\).", "Both bit values occur for every prefix.")),
          (("marginal", "pairNorm_sq"), ("pairNorm_sq", "lastBasisEquiv")),
          r"\(\sum_b m(b)^2=\sum_w f(w)^2\)",
          r"Expand the left sum. The square identity gives \(\sum_b (f(b0)^2+f(b1)^2)\). The bijection reindexes that sum over all words. This also preserves the Euclidean norm by taking nonnegative square roots.",
          "Does this make the marginal a linear quantum operation?",
          r"No. With one bit, \(f=(1,0)\) and \(-f\) both give marginal \(1\), while their sum gives \(0\). The norm identity alone loses the sign information.",
          (("supported", "For every such table, replacing the last-bit siblings by their pair lengths preserves the total sum of squares."),
           ("refuted", "For every such table, replacing the last-bit siblings by their pair lengths commutes with multiplying the table by minus one."))),
    Route("transfer", "sp-007", "SequentialBondPreparation", "run_eq_transfer", "tt-to-sp",
          "Which transfer matrix acts first?",
          "tensor network train MPS sequential bond contraction order clean columns fresh bit boundary amplitude induction",
          r"Use a finite bond set \(B\), initial vector \(v\in\mathbb C^B\) and a fresh zero bit at each stage. The stage acts on the fresh bit and the bond, leaving earlier bits unchanged. Read the unnormalized bond amplitudes for a fixed output word in chronological order. For every stage \(t\), assume \(U_t[(i,b),(0,a)]=K_t(i)_{ba}\) for all bits \(i\) and bonds \(a,b\).",
          (Card("run", "Start from the boundary", r"The empty run returns \(v\). Each later run applies one stage to the previous state.", "Fix the same initial vector throughout."),
           Card("step_apply", "Read the clean columns", r"Appending \(i\) to prefix \(x\) gives amplitude \(\sum_a U_t[(i,b),(0,a)]\,v_x(a)\), where \(v_x\) is the previous bond vector.", "Only the fresh input bit is fixed. Keep the sum over all incoming bonds."),
           Card("transfer", "Track matrix order", r"The empty transfer is \(I_B\). For \(t=|x|\), set \(T_{xi}=K_t(i)T_x\) with square matrices on \(B\).", "Use column vectors and multiply the newest slice on the left.")),
          (("run", "step_apply"), ("step_apply", "transfer")),
          r"\(v_x(b)=(T_xv)_b\)",
          r"The empty word gives \(I_Bv=v\). Assume the formula at every incoming bond for \(x\). Substitute the clean columns and the induction hypothesis into the stage sum to get \((K_t(i)T_xv)_b\). This identity needs no general unitarity assumption.",
          "Can we reverse the product for two stages?",
          r"No. Take bond dimension two, \(v=|0\rangle\) and word \(00\). Let the stages leave the fresh bit alone and act by the bit flip \(X\), then the Hadamard \(H\) on the bond. Then \(HXv=(1,-1)^T/\sqrt2\), whereas \(XHv=(1,1)^T/\sqrt2\).",
          (("refuted", r"For every such run emitting \(ij\), the final bond vector at that word is \(K_0(i)K_1(j)v\)."),
           ("supported", r"For every such run emitting \(ij\), the final bond vector at that word is \(K_1(j)K_0(i)v\)."))),
    Route("lcu", "be-112", "Robin.ComplexLCU", "prepareAmplitudeSelectUnprepare_unitary", "sp-select-be",
          "When is the LCU circuit unitary?",
          "block encoding linear combination unitaries adjoint prepare select unprepare unitary product selector ancilla cleanup rotation",
          r"Use finite complex registers for coefficient, selector and system, in that order. Assume \(P\) applies a unitary on the selector, \(A\) applies a unitary on the coefficient register for each selector and system value, and \(S\) permutes the system basis for each selector. On computational basis inputs each operation preserves the labels of the registers it does not target. Apply \(W=P^\dagger S A P\) to column states.",
          (Card("selectorLift_unitary", "Check PREPARE", r"A unitary selector preparation, tensored with identities on the other registers, gives a unitary \(P\).", "Check the whole selector matrix, beyond its first column."),
           Card("amplitudeLift_unitary", "Check every amplitude block", r"At each selector and system value, a unitary coefficient matrix acts on its own block. Their direct sum gives unitary \(A\).", "Cover every control value."),
           Card("selectLift_unitary", "Check SELECT", r"A permutation of the system basis for each selector gives a unitary controlled permutation \(S\).", "Each basis map must be bijective.")),
          (("selectorLift_unitary", "amplitudeLift_unitary", "selectLift_unitary"),),
          r"\(W^\dagger W=WW^\dagger=I\)",
          r"Start with \(P\), apply \(A\), then \(S\), then \(P^\dagger\). The adjoint of a unitary is unitary. Closure under multiplication gives the result, with no commutation of factors.",
          "Does unpreparing always reset the selector?",
          r"No. Take a trivial coefficient register, \(A=I\), a selector qubit with \(P=H\otimes I\) and a system qubit. Let \(S\) flip the system iff the selector is one. From \(|00\rangle\), the state just before unpreparing is \((|00\rangle+|11\rangle)/\sqrt2\). The selector-one component after unpreparing is \((|0\rangle-|1\rangle)/2\), of squared norm \(1/2\). A projected block also needs its own calculation.",
          (("supported", r"With all three local certificates, \(W\) preserves the norm of every joint register state."),
           ("refuted", r"With all three local certificates, \(W\) always returns an initially zero selector to zero for every system input."))),
)

# Reviewed slices include each signature and the complete body, normalized to LF.
SLICES = {
    "normSq_marginal": (220, 225, "66bd63e440c38bb6"),
    "pairNorm_sq": (147, 148, "b8366390eab303aa"),
    "lastBasisEquiv": (20, 21, "2c5a2e1a4c9e0664"),
    "marginal": (208, 209, "5a4194a2527e488b"),
    "run_eq_transfer": (100, 110, "a04d96ad9b6aa45d"),
    "step_apply": (64, 68, "19fd644ac91c575a"),
    "transfer": (86, 89, "d015c1ca342ccc05"),
    "run": (93, 96, "8c9d48d611d9d5bb"),
    "prepareAmplitudeSelectUnprepare_unitary": (370, 399, "f954bee97e82f425"),
    "amplitudeLift_unitary": (297, 312, "e3c2a8df3de85e85"),
    "selectorLift_unitary": (267, 281, "c90c03e150129386"),
    "selectLift_unitary": (340, 349, "354394d035270a00"),
}


def declaration(route, name, root=ROOT):
    module = "QuantumBlockEncoding." + route.module
    path = module.replace(".", "/") + ".lean"
    start, end, expected = SLICES[name]
    text = "\n".join((root / path).read_text(encoding="utf-8").splitlines()[start - 1:end])
    if sha256(text.encode()).hexdigest()[:16] != expected or name not in text.splitlines()[0].split():
        raise ValueError("Review proof guide against changed Lean source: " + name)
    return module + "." + name, path, start, end, text
