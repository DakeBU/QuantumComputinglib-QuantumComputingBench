"use strict";

// Integer coefficients, constant first. [] is zero. Throughout, dividing
// out content uses a POSITIVE factor so Sturm signs survive normalization.
function gcd(a, b) {
    while (b) [a, b] = [b, a % b];
    return a < 0n ? -a : a;
}

function primitive(coefficients) {
    const a = coefficients.slice();
    while (a.length && a.at(-1) === 0n) a.pop();
    if (a.length === 0) return a;
    const content = a.reduce(gcd, 0n);
    return a.map(x => x / content);
}

const derivative = a => primitive(a.slice(1).map((x, i) => BigInt(i+1) * x));

// Remainder up to positive rational scaling. Cancel one leading term at
// a time without introducing fractions, even for negative leading terms.
function remainder(a, b) {
    if (!b.length) throw new Error("zero divisor");
    const lead = b.at(-1);
    const abs = lead < 0n ? -lead : lead;
    while (a.length >= b.length) {
        const shift = a.length - b.length;
        const factor = lead < 0n ? -a.at(-1) : a.at(-1);
        a = primitive(a.map((x, i) => abs*x - (i < shift ? 0n : factor*b[i-shift])));
    }
    return a;
}

function common(a, b) {
    while (b.length) [a, b] = [b, remainder(a, b)];
    return a;
}

// Both inputs are primitive and the divisor divides exactly over Q.
function divide(a, b) {
    if (!b.length || b.length > a.length) throw new Error("invalid division");
    const work = a.slice();
    const q = new Array(a.length - b.length + 1);
    for (let i = q.length - 1; i >= 0; --i) {
        const x = work[i+b.length-1] / b.at(-1);
        q[i] = x;
        for (let j = 0; j < b.length; ++j) work[i+j] -= x*b[j];
    }
    if (work.some(x => x !== 0n)) throw new Error("inexact division");
    return primitive(q);
}

function variations(signs) {
    let n = 0;
    for (let i = 1; i < signs.length; ++i) {
        if (signs[i] !== signs[i-1]) ++n;
    }
    return n;
}

// Distinct positive roots of a square-free factor. Use limits at 0+ and
// infinity, including when an intermediate polynomial vanishes at zero.
function positiveRoots(a) {
    const left = [], right = [];
    let b = derivative(a);
    while (a.length) {
        left.push(a.find(x => x !== 0n) > 0n);
        right.push(a.at(-1) > 0n);
        if (!b.length) break;
        [a, b] = [b, remainder(a, b).map(x => -x)];
    }
    return variations(left) - variations(right);
}

function nonnegative(coefficients) {
    const f = primitive(coefficients);
    if (f.length === 0) return { nonnegative: true, initialSign: 0, oddPositiveRoots: 0 };
    const initialSign = f.find(x => x !== 0n) > 0n ? 1 : -1;
    let repeated = common(f, derivative(f));
    let distinct = divide(f, repeated);
    let oddPositiveRoots = 0;
    for (let m = 1; distinct.length > 1; ++m) {
        const next = common(distinct, repeated);
        if (m % 2) oddPositiveRoots += positiveRoots(divide(distinct, next));
        repeated = divide(repeated, next);
        distinct = next;
    }
    return { nonnegative: initialSign > 0 && oddPositiveRoots === 0,
        initialSign, oddPositiveRoots };
}

// Forward differences give p(u) in the binomial basis. Convert to powers
// with a common factor n! before removing content.
function interpolate(values) {
    let scale = 1n;
    for (let i = 1; i < values.length; ++i) scale *= BigInt(i);
    const a = new Array(values.length).fill(0n);
    let basis = [1n];
    for (let j = 0; values.length; ++j) {
        for (let i = 0; i <= j; ++i) a[i] += scale * values[0] * basis[i];
        if (values.length === 1) break;
        values = values.slice(1).map((v, i) => v - values[i]);
        basis = basis.concat(0n).map((v, i) => (i ? basis[i-1] : 0n) - BigInt(j)*v);
        scale /= BigInt(j+1);
    }
    return primitive(a);
}

module.exports = { nonnegative, interpolate };
