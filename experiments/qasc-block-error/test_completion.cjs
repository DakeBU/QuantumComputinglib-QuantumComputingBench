"use strict";

const completion = require("./completion.cjs");
const { nonnegative, interpolate } = require("./polynomial.cjs");

function check(condition, message) {
    if (!condition) throw new Error(message);
}

function rejects(data) {
    try {
        completion(data);
    } catch {
        return;
    }
    throw new Error("invalid input accepted");
}

const evaluate = (f, u) => f.reduceRight((a, b) => a*u+b, 0n);
function multiply(f, g) {
    const h = new Array(f.length + g.length - 1).fill(0n);
    f.forEach((a, i) => g.forEach((b, j) => { h[i+j] += a*b; }));
    return h;
}

// Test nonnegative polynomials, including endpoint zeros, repeated positive
// roots and changes of sign outside the requested half-line.
for (const [f, ok, count] of [
    [[], true, 0], [[0n, 0n], true, 0], [[-4n], false, 0],
    [[0n, 3n, 1n], true, 0], [[0n, -3n, -1n], false, 0],
    [[-2n, 0n, 1n], false, 1], [[4n, 0n, -4n, 0n, 1n], true, 0],
    [[2n, -3n, 1n], false, 2], [[-1n, 3n, -3n, 1n], false, 1]
]) {
    const out = nonnegative(f);
    check(out.nonnegative === ok && out.oddPositiveRoots === count, "root sign");
}
for (let m = 0; m <= 4; ++m) for (let n = 0; n <= 4; ++n) {
    for (const sign of [-1n, 1n]) {
        let f = [0n, 2n*sign, 5n*sign, 2n*sign];
        for (let j = 0; j < m; ++j) f = multiply(f, [-2n, 3n]);
        for (let j = 0; j < n; ++j) f = multiply(f, [-3n, 1n]);
        const data = Array.from({length: f.length + 2}, (_, j) => 71n*evaluate(f, BigInt(j)));
        const poly = interpolate(data);
        check(poly.length === f.length && f.every((v, i) => v === poly[i]), "interpolation");
        const out = nonnegative(poly);
        const odd = m%2 + n%2;
        check(out.oddPositiveRoots === odd && out.nonnegative === (sign > 0n && !odd),
            "root multiplicities");
    }
}

const I = [[1n, 0n], [0n, 1n]];
const basic = { A: I, input: [1n, 0n], bDen: 1n, y: [1n, 0n], alpha: 1n, epsilon: 0n };
check(completion(basic).feasible, "exact case");
check(completion({...basic, y: [0n, 0n]}).reason === "input-error", "zero tolerance");
check(completion({...basic, y: [2n, 0n], epsilon: 1n}).reason === "image-cap", "cap");
check(completion({...basic, A: [[1n, 0n], [0n, 2n]]}).reason === "target-cap",
    "unchecked complement");
check(completion({...basic, y: [0n, 0n], epsilon: 1n}).feasible, "zero acceptance");
// Slack spectrum (9, -1, -1). Both trace and determinant are positive,
// and the two equal factors hide the failure in the pencil determinant.
const paired = completion({
    A: [[0n, 0n, 0n], [0n, [3n, 1n], 0n], [0n, 0n, [3n, 1n]]],
    input: [1n, 0n, 0n], bDen: 1n, y: [0n, 0n, 0n], alpha: 2n, epsilon: 1n
});
check(!paired.feasible && paired.reason === "target-cap", "two negative eigenvalues");
const scalar = completion({ A: [[3n]], input: [1n], bDen: 1n,
    y: [2n], alpha: 2n, epsilon: 1n });
check(scalar.feasible && scalar.polynomial.length === 0, "identically singular");

const saturated = { A: [[15n, 0n], [0n, 0n]], input: [3n, 4n], bDen: 5n,
    alpha: 10n, epsilon: 5n };
const miss = completion({...saturated, y: [5n, 0n]});
check(!miss.feasible && miss.reason === "pencil" && miss.oddPositiveRoots === 2,
    "joint failure");
check(miss.polynomial.join() === "3,-5,-63,45,100", "determinant");
for (const b of [-4n, 0n, 4n]) {
    const out = completion({...saturated, y: [6n, [0n, b]]});
    check(out.feasible && out.oddPositiveRoots === 0, "saturated eigenspace");
}

// Every integer interpolation value is positive. At u=1/2 the determinant
// is negative, even when the mismatch is one part in 10^30.
for (const scale of [10n, 10n**30n]) {
    const out = completion({...saturated, A: [[15n*scale, 0n], [0n, 0n]],
        alpha: 10n*scale, epsilon: 5n*scale, y: [6n*scale+1n, 0n]});
    check(!out.feasible && out.reason === "pencil", "narrow failure");
    check([0n,1n,2n,3n,4n].every(u => evaluate(out.polynomial, u) > 0n),
        "sampling control");
    check(out.polynomial.reduce((a, c, i) => a + c*2n**BigInt(4-i), 0n) < 0n,
        "rational witness");
}

// This inward image needs a change on the other column as well.
const inward = completion({...basic, A: [[[3n,-2n], [-3n,-2n]], [[1n,4n], [-1n,1n]]],
    y: [[-3n,-2n], [1n,4n]], alpha: 6n, epsilon: 6n});
check(inward.feasible, "complex correction");

// For a one-row target the unused entry has to lie in two disks.
// Compare with their intersection criterion without taking square roots.
let cases = 0;
for (let a = 1n; a <= 5n; ++a) for (let e = 0n; e <= 5n; ++e) {
    for (let k = 0n; k <= a && k <= e; ++k) {
        const p = a*a-k*k, q = e*e-k*k;
        for (let d = 0n; d <= a+e+1n; ++d) {
            const slack = d*d-p-q;
            const expected = slack <= 0n || slack*slack <= 4n*p*q;
            const base = completion({...basic, A: [[0n, 0n], [0n, d]], alpha: a,
                epsilon: e, y: [0n, k]});
            check(base.feasible === expected, "disk comparison");
            // Apply U to both input and output bases, U=(3I+4iX)/5.
            // Clear the common denominator 25 from all operator quantities.
            const rotated = completion({
                A: [[16n*d, [0n,12n*d]], [[0n,-12n*d], 9n*d]],
                input: [3n, [0n,4n]], bDen: 5n, y: [[0n,20n*k], 15n*k],
                alpha: 25n*a, epsilon: 25n*e
            });
            check(rotated.feasible === expected && rotated.reason === base.reason,
                "basis change");
            if (base.polynomial) {
                check(base.polynomial.join() === rotated.polynomial.join(), "phase convention");
            }
            ++cases;
        }
    }
}

// A four-dimensional test with two unused directions and a singular slack.
const extended = { ...saturated, A: [[15n,0n,0n,0n],[0n,0n,0n,0n],
    [0n,0n,15n,0n],[0n,0n,0n,2n]], input: [3n,4n,0n,0n] };
check(completion({...extended, y: [6n,4n,0n,0n]}).feasible, "extension");
check(!completion({...extended, y: [5n,0n,0n,0n]}).feasible, "double zero in slack");

for (const edit of [{alpha: 0n}, {epsilon: -1n}, {alpha: 1}, {bDen: 0n},
    {input: [1n, 1n]}, {input: [1n]}, {input: [0n, 0n]}, {A: []},
    {A: [[1n], [1n]]}, {A: new Array(2)}, {y: [1n, [1n]]}, {y: [1n, 0]}]) {
    rejects({...basic, ...edit});
}
console.log("Completion checks passed on " + cases + " disk cases in two bases");
