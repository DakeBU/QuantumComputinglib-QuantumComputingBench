"""Exact promises and directed rational bounds for postselected ground filtering."""
from dataclasses import dataclass
from fractions import Fraction as F
from math import ceil, isqrt

from selector import Chain


@dataclass(frozen=True)
class Promise:
    """All energies in this record refer to H - shift * I."""
    shift: F
    alpha: F
    lower: F
    mean: F
    first: F
    variance: F
    population: F

    @property
    def gap(self):
        return self.first-self.mean

    @property
    def threshold(self):
        return (self.first+self.mean)/2

    @property
    def gamma(self):
        """A positive dyadic lower bound on the trial amplitude overlap."""
        return _root(self.population, 1 << max(64, self.population.denominator.bit_length()))


def promises(chain: Chain, tilted=False):
    """Choose the physical block and trial together. No eigensolver is used."""
    if not isinstance(chain, Chain) or type(tilted) is not bool:
        raise TypeError("expected a Chain and boolean mode")
    w, g, lam = chain.weights, chain.fields, chain.pairs
    if tilted:
        r = chain.radii
        alpha = chain.shifted_total
        shift = (sum(w)+sum(g)-sum(r))/2
        low, first = F(0), min(r)
        p = [(1-x/y)/2 for x, y in zip(w, r)]
        q = [(1+x/y)/2 for x, y in zip(g, r)]
        masses = [p[i]*q[i+1] for i in range(chain.n-1)]
        mean = sum((c*a for c, a in zip(lam, masses)), F(0))
        variance = sum((c*c*a*(1-a) for c, a in zip(lam, masses)), F(0))
        for j in range(1, chain.n-1):
            # Only neighboring pair projectors have a connected second moment.
            variance += lam[j-1]*lam[j]*p[j-1]*q[j+1]*w[j]*g[j]/(2*r[j]**2)
    else:
        shift, alpha = F(0), chain.total
        mean = sum(g)/2
        low = max(F(0), mean-sum(y*y/(4*x) for x, y in zip(w, g)))
        first = low+min(w)
        variance = sum(x*x for x in g)/4

    gap = first-mean
    if gap <= 0:
        raise ValueError("trial mean does not separate the first excitation")
    population = max(gap/(first-low), gap**2/(gap**2+variance))
    return Promise(shift, alpha, low, mean, first, variance, population)


def _root(x, scale, up=False):
    y = x*scale**2
    floor = isqrt(y.numerator//y.denominator)
    return F(floor + int(up and floor**2 != y), scale)


def _budget(x):
    if type(x) not in (int, F):
        raise ValueError("expected exact rational input")
    return F(int(x.numerator), int(x.denominator))


def _retries(success, miss):
    """Bound fresh attempts by dyadic failure decay without large powers."""
    if 1-success <= miss:
        return 1
    bits = (ceil(1/miss)-1).bit_length()
    if success >= F(1, 2):
        per_attempt = int(1/(1-success)).bit_length()-1
        return ceil(F(bits, per_attempt))
    return ceil(bits/success)


@dataclass(frozen=True)
class Plan:
    promise: Promise
    tilted: bool
    steps: int
    perturbation: F
    success: F
    infidelity: F
    attempts: int
    qubits: int
    gates: tuple
    measured_bits: int

    @property
    def gate_cap(self):
        return sum(value for _, value in self.gates)

    @property
    def expected_gate_cap(self):
        return F(self.gate_cap, self.attempts)/self.success


def plan(chain, epsilon, miss, *, tilted=False, trial_error=0, block_error=0,
         max_steps=4096, bits=80):
    """First certified step count in [0,max_steps] for squared trace distance <= epsilon.

    trial_error is a vector distance, block_error an accepted operator norm.
    Counts bound the entire capped schedule, including unsuccessful attempts.
    """
    epsilon, miss, trial_error, block_error = map(_budget, (epsilon, miss, trial_error, block_error))
    if not (0 < epsilon < 1 and 0 < miss < 1 and trial_error >= 0 and block_error >= 0):
        raise ValueError("invalid tolerances")
    if type(max_steps) is not int or max_steps < 0 or type(bits) is not int or bits < 1:
        raise ValueError("invalid search limit or precision")
    p = promises(chain, tilted)
    scale = 1 << bits
    accepted_floor = F(1)  # lower bound on the total ideal accepted norm
    bad = _root(1-p.population, scale, up=True)
    keep, shrink = 1-p.mean/p.alpha, 1-p.first/p.alpha
    for steps in range(max_steps+1):
        error = trial_error + steps*block_error
        if steps == 0:
            accepted = F(1)  # the implemented trial must be normalized
        elif accepted_floor <= error:
            break
        else:
            accepted = accepted_floor-error
        ratio = (bad+error)/accepted
        if ratio**2 <= epsilon:
            success = accepted**2
            attempts = _retries(success, miss)
            counts = chain.resources(tilted=tilted)
            gates = tuple((gate, attempts*(number+steps*counts["block"][gate]))
                          for gate, number in counts["trial"].items())
            return Plan(p, tilted, steps, error, success, ratio**2, attempts,
                        counts["width"] if steps else chain.n, gates,
                        attempts*steps*counts["ancillas"])
        accepted_floor = F((scale*accepted_floor*keep)//1, scale)
        bad = F(ceil(scale*bad*shrink), scale)
    raise ValueError("no certificate within the step, precision and error budgets")


@dataclass(frozen=True)
class ProjectorInputs:
    """Arguments to the external spectral projector, before amplification."""
    projector_ancillas: int
    alpha: F
    threshold: F
    half_window_scaled: F
    sign_error: F
    amplitude_overlap: F
    branch_probability: F
    fidelity_amplitude: F


def projector_inputs(chain, epsilon, *, tilted=False):
    """Instantiate Lin and Tong, Lemma 5 and Section 3, for the selected block."""
    epsilon = _budget(epsilon)
    if not 0 < epsilon < 1:
        raise ValueError("expected an infidelity tolerance strictly between zero and one")
    p = promises(chain, tilted)
    gamma = p.gamma
    loss = epsilon/2
    count = chain.resources(hamiltonian=True, tilted=tilted)
    return ProjectorInputs(count["ancillas"]+3, p.alpha, p.threshold,
                           p.gap/(4*p.alpha), gamma*loss,
                           gamma, gamma**2*(1-loss/2)**2, 1-loss)
