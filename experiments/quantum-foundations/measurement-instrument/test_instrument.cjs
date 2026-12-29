"use strict";

const analyze = require("./instrument.cjs");
const diag = (...values) => values.map((x, i) => values.map((_, j) => i === j ? x : 0n));
const I = diag(1n, 1n);
const P = diag(1n, 0n);
const Q = diag(0n, 1n);
const X = [[0n, 1n], [1n, 0n]];
const Z = diag(1n, -1n);
const Y = [[0n, [0n, -1n]], [[0n, 1n], 0n]];
const plusY = [[1n, [0n, -1n]], [[0n, 1n], 1n]];
const minusY = [[1n, [0n, 1n]], [[0n, -1n], 1n]];

function assert(ok, what) {
    if (!ok) throw new Error(what);
}
function throws(f) {
    try {
        f();
    } catch {
        return;
    }
    throw new Error("invalid input accepted");
}
function metrics(result, expected) {
    const actual = [result.fidelity, result.minimumFidelity, result.halfDiamond,
        result.optimalFidelity];
    assert(JSON.stringify(actual) === JSON.stringify(expected), "unexpected metric");
}
function sameMatrix(A, B) {
    const a = A.numerator, b = B.numerator;
    return a.length === b.length && a.every((row, i) => row.every((z, j) =>
        z.every((v, k) => v * B.denominator === b[i][j][k] * A.denominator)));
}

// A zero effect, an unreachable nonzero effect and a reachable effect.
const yTest = [[], [[1n, minusY]], [[1n, plusY]]];
const known = analyze(yTest, 4n, plusY);
assert(known.branches.map(b => b.probability).join() === "0/1,0/1,1/1", "Y sign");
assert(known.branches[0].conditional === null && known.branches[1].conditional === null,
    "zero mass");
assert(sameMatrix(known.branches[2].conditional, known.forgotten), "conditioning");
assert(known.forgotten.numerator[0][1][1] === -4n, "preserve imaginary entry");
metrics(known, ["1/1", null, null, null]);
const mixedY = analyze(yTest, 4n, I);
assert(mixedY.branches[2].probability === "1/2", "mixed input probability");
assert(sameMatrix(mixedY.branches[2].conditional, known.forgotten), "conditional trace");
assert(sameMatrix(mixedY.branches[2].effect, known.forgotten), "effect scaling");
metrics(mixedY, ["1/2", "1/2", "1/2", "1/2"]);

// The same channel after forgetting the label, a different POVM before.
const read = analyze([[[1n, P]], [[1n, Q]]], 1n, I);
const hide = analyze([[[1n, P], [1n, Q]]], 1n, I);
assert(sameMatrix(read.forgotten, hide.forgotten), "coarse graining");
metrics(read, ["1/2", "1/2", "1/2", "1/2"]);
metrics(hide, ["1/2", "1/2", "1/2", null]);
assert(hide.branches[0].probability === "1/1" && read.branches[0].probability === "1/2",
    "outcome record");

// One loose outcome precludes saturation even if the final one is tight.
// Both effects here are I/2 and allow identity transmission.
const loose = [[1n, P], [1n, Q]];
const tight = [[1n, I]];
for (const order of [[loose, tight], [tight, loose]]) {
    metrics(analyze(order, 2n, I), ["3/4", "3/4", "1/4", null]);
}

// Purely imaginary phases cancel in the channel and in the tightness test.
const iP = diag([0n, 1n], 0n);
metrics(analyze([[[1n, P], [3n, iP]], [[4n, Q]]], 4n, I),
    ["1/2", "1/2", "1/2", "1/2"]);
metrics(analyze([[[1n, diag([0n, 1n])]]], 1n, [[2n]]), ["1/1", "1/1", "0/1", "1/1"]);
metrics(analyze([[[1n, Y]]], 1n, I), ["0/1", "0/1", "1/1", null]);
metrics(analyze([[[1n, diag(1n, [0n, 1n])]]], 1n, I), ["1/2", "1/2", null, null]);

// Two operators within one outcome reset to zero. Adjoint order matters.
const lower = [[0n, 1n], [0n, 0n]];
const raise = [[0n, 0n], [1n, 0n]];
const reset = analyze([[[1n, P], [1n, lower]]], 1n, Q);
metrics(reset, ["0/1", "0/1", "1/1", null]);
assert(reset.forgotten.numerator[0][0][0] === 1n, "reset");
throws(() => analyze([[[1n, P], [1n, raise]]], 1n, I));

// A singular minimizer with a positive, nonscalar aligned Kraus operator.
const flagged = [[[1n, diag(5n, 0n, 3n)]], [[1n, diag(0n, 5n, 4n)]]];
metrics(analyze(flagged, 25n, diag(1n, 1n, 0n)), ["1/2", "1/2", "1/2", "1/2"]);

// Six rank-one effects. Pure axial states and the mixed minimizer differ.
const axes = [plusY, minusY, [[1n, 1n], [1n, 1n]], [[1n, -1n], [-1n, 1n]],
    diag(2n, 0n), diag(0n, 2n)];
const octahedron = axes.map(M => [[1n, M]]);
metrics(analyze(octahedron, 12n, I), ["1/2", "1/2", "1/2", "1/2"]);
for (const R of axes) metrics(analyze(octahedron, 12n, R), ["2/3", null, null, null]);

// Common denominator 240 for two implementations of the same four effects.
function qutrit(t) {
    const edge = s => [[30n / (1n + t*t),
        [[1n, 2n*s, 0n], [s*t, 2n*t, 0n], [0n, 0n, 0n]]]];
    return [[[20n, diag(3n, 0n, 2n)]], [[160n, diag(0n, 0n, 1n)]], edge(1n), edge(-1n)];
}
const basic = analyze(qutrit(2n), 240n, diag(4n, 9n, 6n));
const best = analyze(qutrit(3n), 240n, diag(2n, 3n, 2n));
metrics(basic, ["8/19", "8/19", "11/19", null]);
metrics(best, ["3/7", "3/7", "4/7", "3/7"]);
assert(basic.branches.every((b, j) => sameMatrix(b.effect, best.branches[j].effect)),
    "changed effects");
const l = analyze(qutrit(2n), 240n, diag(1n, 0n, 0n));
const r = analyze(qutrit(3n), 240n, diag(1n, 0n, 0n));
assert(l.branches.every((b, j) => b.probability === r.branches[j].probability),
    "changed probabilities");
assert(!sameMatrix(l.branches[2].conditional, r.branches[2].conditional) &&
    !sameMatrix(l.forgotten, r.forgotten), "missing disturbance");

// This state minimizes the supplied dephasing channel but fails the
// pointwise optimality test. The maximally mixed witness above succeeds.
metrics(analyze([[[1n, P]], [[1n, Q]]], 1n, plusY), ["1/2", "1/2", "1/2", null]);
throws(() => analyze([[[1n, I]]], 1n, [[0n, 1n], [1n, 1n]]));

const fixed = [[[1n, X]]];
for (const R of [[], X, diag(0n, 0n), diag(3n, -1n), [[1n, 1n], [1n, 0n]],
    [[0n, 1n], [1n, 1n]], [[2n, 0n], [1n, 2n]], [[2n, 1], [1n, 2n]],
    [[1n, [0n, 1n]], [[0n, 1n], 1n]], [[1n, 0n], [0n]], new Array(2)]) {
    throws(() => analyze(fixed, 1n, R));
}
for (const w of [-1n, 0n, 1.0]) {
    throws(() => analyze([[[w, I]]], 1n, I));
    throws(() => analyze(fixed, w, I));
}
throws(() => analyze([], 1n, I));
throws(() => analyze(fixed, 2n, I));

function checkRatio(s, n, d) {
    const [a, b] = s.split("/").map(BigInt);
    assert(b > 0n && a*d === b*n, "ratio mismatch");
}

function* range(lo, hi) {
    for (let i = lo; i <= hi; ++i) yield i;
}

// Independent determinant and probability tests for 2,025 Hermitian inputs.
const dephase = [[[1n, P]], [[1n, Q]]];
for (const p of range(0n, 4n)) for (const q of range(0n, 4n)) {
    for (const a of range(-4n, 4n)) for (const b of range(-4n, 4n)) {
        const R = [[p, [a, b]], [[a, -b], q]];
        const n = p + q;
        if (!n || p*q < a*a + b*b) {
            throws(() => analyze(dephase, 1n, R));
            continue;
        }
        const u = analyze(dephase, 1n, R);
        checkRatio(u.fidelity, p*p + q*q, n*n);
        checkRatio(u.branches[0].probability, p, n);
        checkRatio(u.branches[1].probability, q, n);
        assert((u.branches[0].conditional === null) === !p, "first support");
        assert((u.branches[1].conditional === null) === !q, "second support");
        assert(u.forgotten.numerator[0][1].every(x => x === 0n), "residual phase");
        const min = p === q ? "1/2" : null;
        metrics(u, [u.fidelity, min, min, a || b ? null : min]);
    }
}

// The second operator differs from a positive square root by a phase.
for (const p of range(0n, 15n)) for (const q of range(0n, 15n)) {
    const D = p*p + q*q;
    if (!D) continue;
    const terms = [[[1n, diag(p, q)]], [[1n, diag([0n, q], [0n, p])]]];
    const u = analyze(terms, D, I);
    checkRatio(u.optimalFidelity, (p+q)**2n, 2n*D);
    checkRatio(u.halfDiamond, (p-q)**2n, 2n*D);
}

// Compare the matrix test with both scalar quadratics on a diagonal grid.
for (const t of [2n, 3n]) {
    const terms = qutrit(t);
    for (const p of range(0n, 9n)) for (const q of range(0n, 9n)) {
        for (const r of range(0n, 9n)) {
            if (!(p + q + r)) continue;
            const u = analyze(terms, 240n, diag(p, q, r));
            const n = (3n*p*p + 4n*p*r + 4n*r*r)*(1n+t*t) + (p+2n*t*q)**2n;
            checkRatio(u.fidelity, n, 4n*(1n+t*t)*(p+q+r)**2n);
            const minimizes = t === 2n ? 9n*p === 4n*q && 3n*p === 2n*r :
                3n*p === 2n*q && p === r;
            assert(Boolean(u.minimumFidelity) === minimizes, "qutrit minimum");
            assert(Boolean(u.halfDiamond) === minimizes, "qutrit distance");
            assert(Boolean(u.optimalFidelity) === (minimizes && t === 3n), "qutrit optimum");
        }
    }
}
console.log("Instrument checks passed");
