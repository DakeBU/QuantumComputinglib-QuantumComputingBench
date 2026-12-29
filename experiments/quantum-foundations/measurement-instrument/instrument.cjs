"use strict";

// Exact small-matrix checks. K_ia = sqrt(weight_ia / denominator) M_ia.
// R is a nonzero PSD numerator. The input density matrix is R / tr(R).
const Z = [0n, 0n];
const real = x => [x, 0n];
const conj = ([r, i]) => [r, -i];
const plus = ([a, b], [c, d]) => [a + c, b + d];
const times = ([a, b], [c, d]) => [a*c - b*d, a*d + b*c];
const norm2 = ([r, i]) => r*r + i*i;
const sum = xs => xs.reduce(plus, Z);

function check(ok, message) {
    if (!ok) throw new Error(message);
}

function matrix(input, d) {
    function row(values) {
        check(Array.isArray(values) && values.length === d, "square matrix required");
        return Array.from(values);
    }
    return row(input).map(xs => row(xs).map(z => {
        if (typeof z === "bigint") return real(z);
        check(Array.isArray(z) && z.length === 2 &&
            typeof z[0] === "bigint" && typeof z[1] === "bigint", "Gaussian integer required");
        return [z[0], z[1]];
    }));
}

const generate = (n, f) => Array.from({length: n}, (_, j) => f(j));
const build = (n, f) => generate(n, i => generate(n, j => f(i, j)));
const eye = (n, k) => build(n, (i, j) => real(i === j ? k : 0n));
const adj = A => build(A.length, (i, j) => conj(A[j][i]));
const trace = A => sum(A.map((row, i) => row[i]));
const scale = (c, A) => build(A.length, (i, j) => times(c, A[i][j]));
const add = (A, B) => build(A.length, (i, j) => plus(A[i][j], B[i][j]));
const mul = (A, B) => build(A.length, (i, j) => sum(A[i].map((v, k) => times(v, B[k][j]))));
const isZero = A => A.every(row => row.every(z => norm2(z) === 0n));
const equal = (A, B) => isZero(add(A, scale(real(-1n), B)));
const hermitian = A => equal(A, adj(A));

function psd(A) {
    if (!hermitian(A)) return false;
    // Multiply the Schur complement by the positive pivot. At a zero
    // diagonal the entire corresponding row must vanish by the 2x2 minors.
    while (A.length) {
        const pivot = A[0][0][0];
        if (pivot < 0n) return false;
        if (pivot === 0n) {
            if (A[0].some(z => norm2(z) !== 0n)) return false;
            A = A.slice(1).map(row => row.slice(1));
        } else {
            A = build(A.length - 1, (i, j) => plus(
                times(real(pivot), A[i+1][j+1]),
                times(real(-1n), times(A[i+1][0], A[0][j+1]))
            ));
        }
    }
    return true;
}

function fraction(n, d) {
    check(0n <= n && n <= d && d > 0n, "invalid probability");
    let a = d, b = n;
    while (b) [a, b] = [b, a % b];
    return String(n / a) + "/" + String(d / a);
}

function analyze(outcomes, denominator, state) {
    check(typeof denominator === "bigint" && denominator > 0n, "positive denominator required");
    check(Array.isArray(state) && state.length > 0, "nonempty matrix required");
    const d = state.length;
    const R = matrix(state, d);
    const N = trace(R)[0];
    check(N > 0n && psd(R), "invalid state numerator");
    check(Array.isArray(outcomes) && outcomes.length > 0, "outcomes required");
    const zero = eye(d, 0n);
    let effectSum = zero, output = zero, G = zero, Q = 0n;
    let saturated = true;
    const branches = [];
    for (const group of outcomes) {
        check(Array.isArray(group), "invalid outcome");
        let E = zero, Y = zero, S = zero, q = 0n;
        for (const term of group) {
            check(Array.isArray(term) && term.length === 2, "invalid Kraus term");
            const [w, entries] = term;
            check(typeof w === "bigint" && w > 0n, "positive weight required");
            const M = matrix(entries, d);
            const T = mul(M, R);
            const star = adj(M);
            const z = trace(T);
            E = add(E, scale(real(w), mul(star, M)));
            Y = add(Y, scale(real(w), mul(T, star)));
            S = add(S, scale(times(real(w), conj(z)), M));
            q += w * norm2(z);
        }
        const mass = trace(Y)[0];
        check(psd(Y) && mass === trace(mul(E, R))[0], "invalid branch");
        branches.push({
            effect: { numerator: E, denominator },
            probability: fraction(mass, denominator * N),
            conditional: mass === 0n ? null : { numerator: Y, denominator: mass }
        });
        // Equality in the per-outcome trace-norm bound at R/N.
        const SR = mul(S, R);
        const RER = mul(R, mul(E, R));
        saturated &&= q === 0n ? isZero(RER) :
            psd(SR) && equal(mul(adj(SR), SR), scale(real(q), RER));
        effectSum = add(effectSum, E);
        output = add(output, Y);
        G = add(G, S);
        Q += q;
    }
    check(equal(effectSum, eye(d, denominator)), "incomplete instrument");
    check(trace(output)[0] === denominator * N, "trace mismatch");
    const gradientSlack = add(scale(real(N), add(G, adj(G))), eye(d, -2n * Q));
    const minimizing = psd(gradientSlack);
    const total = denominator * N * N;
    const fidelity = fraction(Q, total);
    // A sufficient test for the supplied channel, without output correction.
    const sharp = minimizing && (Q === 0n || hermitian(G));
    return {
        branches,
        forgotten: { numerator: output, denominator: denominator * N },
        fidelity,
        minimumFidelity: minimizing ? fidelity : null,
        halfDiamond: sharp ? fraction(total - Q, total) : null,
        optimalFidelity: minimizing && saturated ? fidelity : null
    };
}

module.exports = analyze;
