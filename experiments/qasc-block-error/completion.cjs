"use strict";

const { interpolate, nonnegative } = require("./polynomial.cjs");

function check(ok, message) {
    if (!ok) throw new Error(message);
}

const entries = (n, f) => Array.from({length: n}, (_, i) => f(i));
const matrix = (n, f) => entries(n, i => entries(n, j => f(i, j)));
const scalar = x => [x, 0n];
const add = ([a, b], [c, d]) => [a+c, b+d];
const sub = ([a, b], [c, d]) => [a-c, b-d];
const mul = ([a, b], [c, d]) => [a*c-b*d, a*d+b*c];
const times = (s, [a, b]) => [s*a, s*b];
const star = ([a, b]) => [a, -b];
const norm2 = v => v.reduce((s, [a, b]) => s + a*a + b*b, 0n);
const dot = (row, col) => row.reduce((s, a, i) => add(s, mul(a, col[i])), scalar(0n));
const product = (A, B) => matrix(A.length, (i, j) =>
    dot(A[i], B.map(row => row[j])));

function vector(v, n) {
    check(Array.isArray(v) && v.length === n, "wrong vector length");
    return Array.from(v, z => {
        if (typeof z === "bigint") return scalar(z);
        check(Array.isArray(z) && z.length === 2 &&
            typeof z[0] === "bigint" && typeof z[1] === "bigint", "Gaussian integer required");
        return [z[0], z[1]];
    });
}

// Coefficients of det(I + t H) by the adjugate recurrence. The last
// coefficient is det H. For Hermitian H they are all real integers.
function coefficients(H) {
    const n = H.length;
    const values = [1n];
    let B = matrix(n, (i, j) => scalar(i === j ? 1n : 0n));
    for (let k = 1; k <= n; ++k) {
        const T = product(H, B);
        const [a, b] = T.reduce((s, row, i) => add(s, row[i]), scalar(0n));
        check(b === 0n && a % BigInt(k) === 0n, "nonintegral coefficient");
        const e = a / BigInt(k);
        values.push(e);
        B = matrix(n, (i, j) => sub(scalar(i === j ? e : 0n), T[i][j]));
    }
    return values;
}

// Decide whether Cb=y, ||C||<=alpha and ||A-C||<=epsilon are jointly
// feasible. The unit vector is input/bDen. A, y, alpha and epsilon must
// use the same units. Clear a common rational denominator before calling.
function completion({ A, input, bDen, y, alpha, epsilon }) {
    check(typeof alpha === "bigint" && alpha > 0n, "positive scale required");
    check(typeof epsilon === "bigint" && epsilon >= 0n, "nonnegative error required");
    check(typeof bDen === "bigint" && bDen > 0n, "positive input denominator required");
    check(Array.isArray(A) && A.length > 0, "nonempty square matrix required");
    const n = A.length;
    const b = vector(input, n);
    check(norm2(b) === bDen*bDen, "input is not a unit vector");
    const rows = Array.from(A, row => vector(row, n));
    // Rescale all operator quantities by bDen, so x is integral as well.
    const x = rows.map(row => dot(row, b));
    const Y = vector(y, n).map(v => times(bDen, v));
    const z = x.map((v, i) => sub(v, Y[i]));
    const a = bDen * alpha, e = bDen * epsilon;
    if (norm2(Y) > a*a) return { feasible: false, reason: "image-cap" };
    if (norm2(z) > e*e) return { feasible: false, reason: "input-error" };
    const gram = matrix(n, (i, j) =>
        times(bDen*bDen, dot(rows[i], rows[j].map(star))));
    const slack = matrix(n, (i, j) =>
        sub(scalar(i === j ? (a+e)**2n : 0n), gram[i][j]));
    if (coefficients(slack).some(c => c < 0n)) {
        return { feasible: false, reason: "target-cap" };
    }
    function determinant(u) {
        const g = (1n+u)*(u*a*a+e*e);
        const v = Y.map((entry, i) => sub(times(u, entry), z[i]));
        const H = matrix(n, (i, j) => sub(
            sub(scalar(i === j ? g : 0n), times(u, gram[i][j])),
            mul(v[i], star(v[j]))));
        return coefficients(H).at(-1);
    }
    const polynomial = interpolate(entries(2*n+1, i => determinant(BigInt(i))));
    const { nonnegative: feasible, initialSign, oddPositiveRoots } = nonnegative(polynomial);
    return { feasible, reason: feasible ? "feasible" : "pencil",
        polynomial, initialSign, oddPositiveRoots };
}

module.exports = completion;
