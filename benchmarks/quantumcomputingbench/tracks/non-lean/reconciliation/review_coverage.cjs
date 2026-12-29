"use strict";

// Consume a fresh, trusted full report and optional local packets. Never print
// input values, filenames, identifiers, prompts, grades or solution passages.
const BEFORE = "review_before_assignment";
const PENDING = "unassigned_pending_reconciliation";
const pair = (a, b) => JSON.stringify([a, b]);
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const nonempty = s => typeof s === "string" && s.trim().length > 0;

function check(condition) {
    if (!condition) throw new Error("Invalid coverage input");
}

function sameSet(values, expected) {
    return Array.isArray(values) && values.length === expected.size &&
        new Set(values).size === values.length && values.every(v => expected.has(v));
}

function coverage(plan, packets) {
    check(plan.schema_version === "qcb.pending_review_units.v1" &&
        plan.reserved_blobs_verified === true && plan.new_admissions === 0 &&
        plan.pooling_authorized === false && Array.isArray(packets));
    check([plan.catalog_hash, plan.parent_digest, plan.snapshot_id].every(nonempty));
    // A focused report can omit every other group while retaining parent pins.
    check(Array.isArray(plan.units) && plan.units.length === 11 &&
        Array.isArray(plan.comparisons) && plan.comparisons.length === 77);
    const index = new Map(Object.entries(plan.index));
    const pending = new Set([...index].filter(([, v]) =>
        v.role === "candidate" && v.split === PENDING).map(([k]) => k));
    const members = new Map();
    const groups = new Map();
    const edges = new Map();

    for (const group of plan.units) {
        const key = group.members[0];
        check(nonempty(key) && !groups.has(key) && Array.isArray(group.owned));
        groups.set(key, group);
        for (const name of group.members) {
            check(pending.has(name) && !members.has(name));
            members.set(name, key);
        }
        for (const direction of group.owned) {
            const id = JSON.stringify(direction);
            check(!edges.has(id));
            edges.set(id, { owner: key });
        }
    }
    check(pending.size === 32 && members.size === pending.size && edges.size === 50);
    const observed = new Set();
    for (const row of plan.comparisons) {
        const { source, target, action, owner, kind } = row;
        const id = pair(source, target);
        check(index.has(source) && index.has(target) && source !== target && !observed.has(id));
        observed.add(id);
        const expected = members.get(target) ?? members.get(source);
        if (kind === "context" || expected === undefined) {
            check(action !== BEFORE && owner === null && !edges.has(id));
            continue;
        }
        const edge = edges.get(id);
        check(action === BEFORE && expected === owner && edge && edge.owner === owner);
        edge.row = row;
    }
    for (const edge of edges.values()) check(edge.row);

    const seen = new Set();
    let questions = 0;
    let directions = 0;
    let fragments = 0;
    for (const doc of packets) {
        const group = groups.get(doc.unit);
        check(group && !seen.has(doc.unit));
        seen.add(doc.unit);
        check(doc.schema_version === "qcb.public_residual_review.v1" &&
            doc.use === "maintainer_review_only" && doc.allocation === "unchanged" &&
            doc.new_admissions === 0 && doc.private_material_inspected === false &&
            doc.pooling_authorized === false &&
            doc.parent_digest_verified_reserved === plan.parent_digest &&
            doc.catalog_hash === plan.catalog_hash && doc.snapshot_id === plan.snapshot_id);
        for (const field of ["members", "mixed_direct", "mixed_workbook"]) {
            check(Array.isArray(group[field]) && same(doc[field], group[field]));
        }
        const names = new Set(group.members);
        const local = new Set();
        check(Array.isArray(doc.comparisons));
        for (const review of doc.comparisons) {
            const id = pair(review.source, review.target);
            const edge = edges.get(id);
            check(edge && edge.owner === doc.unit && !local.has(id));
            local.add(id);
            check(review.kind === edge.row.kind && review.material === edge.row.material &&
                review.action === BEFORE);
            check([review.public_information, review.residual, review.control].every(nonempty));
            const refs = review.fragments;
            check(Array.isArray(refs) && refs.length > 0 && refs.every(nonempty) &&
                new Set(refs).size === refs.length);
            fragments += refs.length;
            names.add(review.source);
            names.add(review.target);
        }
        check(local.size === group.owned.length);
        check(sameSet(Object.keys(doc.sources), names));
        for (const name of names) {
            const item = index.get(name);
            const binding = doc.sources[name];
            check(nonempty(item.contract_hash) && binding.contract_hash === item.contract_hash &&
                binding.split === item.split);
            if (item.role === "core") {
                check(nonempty(item.core_id) && binding.core_id === item.core_id);
            } else {
                check(nonempty(item.proposal_id) && nonempty(binding.proposal) &&
                    binding.proposal.endsWith("/" + item.proposal_id + ".json"));
            }
        }
        questions += group.members.length;
        directions += local.size;
    }
    return {
        groups_checked: seen.size, groups_remaining: groups.size - seen.size,
        questions_checked: questions, questions_remaining: pending.size - questions,
        directions_checked: directions, directions_remaining: edges.size - directions,
        fragment_references: fragments
    };
}

module.exports = coverage;

if (require.main === module) {
    try {
        const fs = require("node:fs");
        const read = file => JSON.parse(fs.readFileSync(file, "utf8"));
        const result = coverage(read(0), process.argv.slice(2).map(read));
        console.log(JSON.stringify(result));
    } catch {
        console.error("Coverage check failed. Check the full report and local packet files.");
        process.exitCode = 1;
    }
}
