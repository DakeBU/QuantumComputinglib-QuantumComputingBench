"use strict";

// Synthetic identifiers and prose only. No checkout, corpus or private files.
const coverage = require("./review_coverage.cjs");
const action = "review_before_assignment";
const label = i => "member-" + i;
const members = Array.from({ length: 32 }, (_, i) => label(i));

function fixture() {
    const units = Array.from({ length: 11 }, (_, j) => ({
        members: members.filter((_, i) => i % 11 === j),
        owned: [], mixed_direct: [], mixed_workbook: []
    }));
    const plan = {
        schema_version: "qcb.pending_review_units.v1", parent_digest: "parent",
        catalog_hash: "catalog", snapshot_id: "snapshot", new_admissions: 0,
        pooling_authorized: false, reserved_blobs_verified: true,
        index: {}, units, comparisons: []
    };
    for (const name of members) {
        plan.index[name] = { role: "candidate", split: "unassigned_pending_reconciliation",
            contract_hash: name, proposal_id: name };
    }
    plan.index.other = { role: "core", split: "assigned", core_id: "id", contract_hash: "hash" };
    function add(source, target, unit) {
        const row = { source, target, owner: unit.members[0], kind: "supplies",
            material: "prompt", action };
        unit.owned.push([source, target]);
        plan.comparisons.push(row);
    }
    for (let i = 0; i < 32; ++i) add("other", label(i), units[i % 11]);
    for (let i = 0; i < 17; ++i) add(label(i), label(i + 1), units[(i + 1) % 11]);
    add(label(0), "other", units[0]);
    for (let i = 0; i < 27; ++i) {
        plan.comparisons.push({ source: label(i + 1), target: label(i),
            kind: "context", action: "context_only", owner: null });
    }

    const packets = units.map(group => {
        const unit = group.members[0];
        const names = new Set([...group.members, ...group.owned.flat()]);
        const sources = {};
        for (const name of names) {
            const item = plan.index[name];
            sources[name] = { split: item.split, contract_hash: item.contract_hash };
            if (item.role === "core") sources[name].core_id = item.core_id;
            else sources[name].proposal = "mock/" + item.proposal_id + ".json";
        }
        const comparisons = plan.comparisons.filter(r => r.owner === unit).map(r => ({
            ...r, fragments: ["part"], public_information: "mock", residual: "mock", control: "mock"
        }));
        return {
            schema_version: "qcb.public_residual_review.v1", catalog_hash: "catalog",
            snapshot_id: "snapshot", parent_digest_verified_reserved: "parent",
            new_admissions: 0, pooling_authorized: false, private_material_inspected: false,
            use: "maintainer_review_only", allocation: "unchanged",
            unit, members: group.members.slice(), mixed_direct: [], mixed_workbook: [],
            sources, comparisons
        };
    });
    return [plan, packets];
}

function assert(ok) {
    if (!ok) throw new Error("Coverage test failed");
}

const [plan, packets] = fixture();
const empty = coverage(plan, []);
assert(empty.groups_remaining === 11 && empty.questions_remaining === 32 &&
    empty.directions_remaining === 50);
const one = coverage(plan, [packets[0]]);
assert(one.questions_checked === 3 && one.directions_checked === 5 &&
    one.groups_remaining === 10 && one.fragment_references === 5);
const full = coverage(plan, packets.slice().reverse());
assert(full.questions_remaining === 0 && full.directions_remaining === 0 &&
    full.fragment_references === 50 && full.groups_checked === 11);
assert(Object.values(full).every(Number.isInteger));

const mutations = [
    p => p.units.pop(),
    p => { p.reserved_blobs_verified = false; },
    p => { p.pooling_authorized = true; },
    p => { p.comparisons[0].owner = label(1); },
    p => { p.comparisons[0].action = "context_only"; },
    p => p.units[1].owned.push(p.units[0].owned[0]),
    (p, docs) => docs.push(docs[0]),
    (p, docs) => { docs[0].parent_digest_verified_reserved = "stale"; },
    (p, docs) => { docs[0].private_material_inspected = true; },
    (p, docs) => { docs[0].new_admissions = 1; },
    (p, docs) => docs[0].members.pop(),
    (p, docs) => docs[0].mixed_direct.push(label(0)),
    (p, docs) => { delete docs[0].sources.other; },
    (p, docs) => { docs[0].sources.other.contract_hash = "stale"; },
    (p, docs) => { docs[0].sources[label(0)].proposal = "wrong"; },
    (p, docs) => docs[0].comparisons.pop(),
    (p, docs) => { docs[0].comparisons[1] = docs[0].comparisons[0]; },
    (p, docs) => { docs[0].comparisons[0] = docs[1].comparisons[0]; },
    (p, docs) => { docs[0].comparisons[0].material = "wrong"; },
    (p, docs) => { docs[0].comparisons[0].control = "  "; },
    (p, docs) => { docs[0].comparisons[0].fragments = ["part", "part"]; }
];
for (const change of mutations) {
    const args = fixture();
    change(...args);
    let rejected = false;
    try {
        coverage(...args);
    } catch {
        rejected = true;
    }
    assert(rejected);
}
console.log("Coverage tests passed");
