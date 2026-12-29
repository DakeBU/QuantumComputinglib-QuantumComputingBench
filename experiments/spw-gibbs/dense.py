"""Exponential small-system checks. No use in compilation or the error budget."""
import numpy as np

from normal_modes import apply


def conjugate(trace, rho):
    if not trace:
        return rho.copy()
    u = np.column_stack([apply(trace, ket) for ket in np.eye(len(rho))])
    return u @ rho @ u.conj().T


def replace(rho, j, p):
    """Trace out system wire j and insert diag(1-p,p) on that wire."""
    rho = np.asarray(rho, dtype=complex)
    zeros = np.arange(len(rho))
    zeros = zeros[(zeros & (1 << j)) == 0]
    ones = zeros + (1 << j)
    i, k = np.ix_(zeros, zeros), np.ix_(ones, ones)
    reduced = rho[i]+rho[k]
    out = np.zeros_like(rho)
    out[i], out[k] = (1-p)*reduced, p*reduced
    return out


def replay(program, rho):
    """Average over coins. Higher wires may be a reference, left untouched."""
    state = np.array(rho, dtype=complex)
    d = len(state)
    if (state.shape != (d, d) or d < 1 << program.chain.n or d & (d-1)
            or not np.isfinite(state).all()):
        raise ValueError("incompatible square input")
    state = conjugate(program.decode, state)
    keep = float(program.keep)
    for j, threshold in enumerate(program.thresholds):
        reset = replace(state, j, threshold / (1 << program.bits))
        state = keep*state + (1-keep)*reset
    return conjugate(program.encode, state)
