"""Sufficient rational error and cost bounds for the Walsh interference loader."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from math import ceil, isqrt

from walsh import Series, inverse, natural, rational, tally, zero_reflection


def _root(x, up):
    """Round sqrt(x) outwards on a relative dyadic grid using integer arithmetic."""
    if x == 0:
        return F(0)
    step = F(2)**((x.numerator.bit_length()-x.denominator.bit_length())//2-64)
    y = x/step**2
    z = isqrt(y.numerator // y.denominator)
    return step*(z + (up and z*z < y))


def _nonnegative(x):
    if rational(x) < 0:
        raise ValueError("negative error allowance")
    return F(x)


def _target(series, reference, extra_rms):
    """Upper bound for the target-to-retained RMS distance relative to retained RMS."""
    if not series.energy:
        raise ValueError("zero retained profile")
    extra_rms = _nonnegative(extra_rms)
    omitted = F(0) if reference is None else series.discrepancy2(reference)
    return _root(omitted/series.energy, True) + _root(extra_rms**2/series.energy, True)


@dataclass(frozen=True)
class Guarantee:
    series: Series
    tau: F
    angle_bits: int | None
    gate_error: F
    target_relative: F
    nonlinear_relative: F
    round_operator: F
    synthesis_operator: F
    implementation_relative: F
    infidelity: F
    success_low: F
    success_high: F

    def circuit(self):
        return self.series.circuit(self.tau, self.angle_bits)

    def costs(self, failure=F(1, 100)):
        """RUS and a safe odd-length amplification schedule, each with fresh attempts."""
        failure = rational(failure)
        if not 0 < failure < 1:
            raise ValueError("failure must lie strictly between zero and one")
        n = self.series.n
        trace = self.circuit()
        forward, backward = tally(trace), tally(inverse(trace))
        reflection = tally(zero_reflection(n))
        # ceil(log2(1/failure)), without logs or floating-point probability rounding.
        power = (ceil(1/failure)-1).bit_length()

        def schedule(rounds, probability):
            per = Counter()
            for circuit, repeats in ((forward, rounds+1), (backward, rounds), (reflection, rounds)):
                for g, count in circuit["counts"].items():
                    if repeats:
                        per[g] += repeats*count
            if rounds:
                per["z"] += rounds
            gates = sum(per.values())
            depth = forward["depth"] + rounds*(
                forward["depth"]+backward["depth"]+reflection["depth"]+1)
            trials = 1 if probability == 1 else ceil(power/probability)
            return dict(rounds=rounds, forward=rounds+1, inverse=rounds,
                        zero_reflections=rounds, good_reflections=rounds,
                        data=n, flags=1, extra_clean=max(0, n-1) if rounds else 0,
                        counts=dict(per), gates=gates, depth_upper=depth,
                        success_lower=probability, expected_trials_upper=1/probability,
                        expected_gates_upper=gates/probability, expected_depth_upper=depth/probability,
                        failure_target=failure, capped_trials=trials,
                        capped_gates=trials*gates, capped_depth=trials*depth)

        # Largest positive odd number L with L^2 * success_high <= 1.
        limit = isqrt(self.success_high.denominator // self.success_high.numerator)
        rounds = (limit-1)//2
        improved = self.success_low*(2*rounds+1)**2*F(2, 5)
        # The conservative amplification lower bound can be weaker at L=1.
        return dict(restart=schedule(0, self.success_low),
                    amplified=schedule(rounds, max(self.success_low, improved)))


def certify(series, tau, angle_bits=None, *, reference=None, extra_rms=0, gate_error=0):
    """Certify a retained series against an optional same-grid target and external RMS bound.

    Each gate of the rounded forward circuit may have unitary operator error
    at most gate_error. Amplification requires its actual adjoint and exact reflections.
    """
    tau = rational(tau)
    gate_error = _nonnegative(gate_error)
    if tau <= 0:
        raise ValueError("positive tau required")
    if angle_bits is not None:
        natural(angle_bits)
    d = _target(series, reference, extra_rms)
    rounding = series.rounding_error(tau, angle_bits)
    synthesis = gate_error*len(series.circuit(tau, angle_bits))
    implemented = _root((2*(rounding+synthesis)/tau)**2/series.energy, True)
    nonlinearity = tau*series.peak_bound/2
    u = nonlinearity + implemented
    if d >= 1 or u >= 1:
        raise ValueError("inconclusive nonzero bound for target or accepted state")
    scale = tau**2 * series.energy / 4
    return Guarantee(series, tau, angle_bits, gate_error, d, nonlinearity, rounding,
                     synthesis, implemented, min(F(1), (d+u)**2),
                     scale*(1-u)**2, min(F(1), scale*(1+implemented)**2))


def design(series, infidelity, *, reference=None, extra_rms=0, gate_error=0):
    """Select a scale-aware rational interference time and sufficient precision."""
    eps = rational(infidelity)
    if not 0 < eps < 1:
        raise ValueError("infidelity must lie strictly between zero and one")
    gate_error = _nonnegative(gate_error)
    margin = _root(eps, False) - _target(series, reference, extra_rms)
    if margin <= 0:
        raise ValueError("retain more terms or improve the target approximation")
    tau = margin/series.peak_bound
    # Reserve half the margin for implementation. Rounding a constant
    # angle to zero can only reduce the exact-angle circuit's gate count.
    available = margin*tau*_root(series.energy, False)/4
    available -= gate_error*len(series.circuit(tau))
    if available <= 0:
        raise ValueError("gate error exhausts the design allowance")
    ratio = F(len(series.terms), 2)/available
    bits = (ceil(ratio)-1).bit_length()
    # A final comparison accounts for outward rounding of the square roots.
    for b in (bits, bits+1, bits+2):
        result = certify(series, tau, b, reference=reference,
                         extra_rms=extra_rms, gate_error=gate_error)
        if result.infidelity <= eps:
            return result
    raise ValueError("unable to certify this allocation with the supplied gate error")
