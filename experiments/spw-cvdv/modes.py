"""Local mode simulation for the finite-energy grid conversion.

Row j+1 describes cell [x_j, x_{j+1}] for j=-1,...,N-1. Each row stores
complex coefficients in the order b(t), b(1-t), phi(t), phi(1-t). These
four real functions span the simulation space and are not orthogonal.
The physical wavefunction is evaluate(rows, t)/sqrt(h) at x_j+h*t.
This dense floating-point diagnostic checks the ideal simultaneous
pulse. Finite precision alone cannot establish endpoint continuity.
"""
import math

import numpy as np


def _basis(t):
    def b(x):
        return math.sqrt(6)*np.maximum(1-4*x, 0)

    phi = 1-t + (3*math.sqrt(21)-7)/2*t*(1-t)*(1-2*t)
    return np.stack((b(t), b(1-t), phi, 1-phi), axis=0)


def _projector():
    # Four Gauss points integrate all products of cubics on each piece.
    z, weights = np.polynomial.legendre.leggauss(4)
    midpoint = np.array([1/8, 1/2, 7/8])[:, None]
    radius = np.array([1/8, 1/4, 1/8])[:, None]
    samples = _basis((midpoint + radius*z).ravel())
    gram = (samples * (radius*weights).ravel()) @ samples.T

    # Even and odd differences of the two pairs. Their common factor
    # sqrt(2) cancels when dividing by the squared L² norms.
    normals = np.array([[1, 1, -1, -1], [1, -1, -1, 1]])
    duals = gram @ normals.T
    squared = np.diag(normals @ duals)
    return (duals / squared) @ normals


_PROJECTOR = _projector()


def chips(v):
    """Embed a qubit vector into disjoint unit-scale chips, padding both ends."""
    v = np.asarray(v, dtype=complex)
    n = v.size
    if v.ndim != 1 or n < 2 or n & (n-1) or not np.isfinite(v).all():
        raise ValueError("expected a finite vector of length 2**m, m >= 1")
    cells = np.zeros((n+1, 4), dtype=complex)
    cells[1:, 0] = cells[:-1, 1] = v
    return cells


def _rows(cells):
    rows = np.asarray(cells, dtype=complex)
    if rows.ndim != 2 or rows.shape[1] != 4 or not np.isfinite(rows).all():
        raise ValueError("expected four finite coefficients per cell")
    return rows


def pulse(cells, angle=math.pi):
    """Apply the same exp(i*angle) phase to both normal modes in every row."""
    if np.ndim(angle) or not np.isrealobj(angle) or not math.isfinite(angle):
        raise ValueError("expected a finite real angle")
    rows = _rows(cells)
    return rows + np.expm1(1j*float(angle)) * (rows @ _PROJECTOR)


def evaluate(cells, t):
    """Sample every row at a common scalar or 1-D array of local coordinates."""
    t = np.asarray(t)
    if (t.ndim > 1 or t.dtype.kind not in "fiu" or not np.isfinite(t).all()
            or np.any(t < 0) or np.any(t > 1)):
        raise ValueError("expected real coordinates in [0,1]")
    return _rows(cells) @ _basis(t.astype(float))
