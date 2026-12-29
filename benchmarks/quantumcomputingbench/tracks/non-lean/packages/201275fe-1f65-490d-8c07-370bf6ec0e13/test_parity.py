"""Executable boundary checks for the three public parity exercises."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
import json
from math import sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_parity import HERE, PIN
from packet_audit import export, read, read_json, verify
import exposure


class IntakeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest, cls.rows, cls.summary = read(HERE, PIN)

    def test_scope_and_edited_evidence(self):
        self.assertEqual(set(self.rows), {"V1", "V2", "V3"})
        self.assertEqual(self.summary["new_cores_admitted"], 0)
        for key, count in (("source_cards", 12), ("core_neighbors", 14), ("proposal_neighbors", 9)):
            self.assertEqual(len(self.manifest[key]), count)
        for field in (("proposed_contract", "question"), ("reference", "steps", 0, "criterion"),
                      ("step_nodes", 0, 0), ("review", "reconstruction"), ("split",)):
            rows = deepcopy(self.rows)
            obj = rows["V2"]
            for k in field[:-1]:
                obj = obj[k]
            obj[field[-1]] += " altered"
            with self.assertRaises(ValueError):
                verify(self.manifest, rows, HERE, PIN)
        # The shared verifier expects schema-valid packets. Null is also rejected
        # but can fail at the field access before the digest is evaluated.
        rows = deepcopy(self.rows)
        rows["V2"]["proposed_contract"] = None
        with self.assertRaises((TypeError, ValueError)):
            verify(self.manifest, rows, HERE, PIN)

    def test_exact_question_export(self):
        with TemporaryDirectory() as folder:
            out = Path(folder)/"inputs"
            export(out, self.rows, PIN)
            self.assertEqual(list(out.iterdir()), [out/"questions.jsonl"])
            items = [json.loads(t) for t in (out/"questions.jsonl").read_text().splitlines()]
            self.assertEqual(len({x.pop("id") for x in items}), 3)
            for slot, ask in zip(sorted(self.rows), items, strict=True):
                self.assertEqual(ask, {k: self.rows[slot]["proposed_contract"][k]
                                       for k in ("assumptions", "conventions", "question")})
            with self.assertRaises(FileExistsError):
                export(out, self.rows, PIN)

    def test_direct_transfers_and_no_pooling(self):
        r = exposure.audit()
        summary = r["summary"]
        self.assertFalse(summary["pooling_authorized"])
        self.assertEqual(summary["new_admissions"], 0)
        self.assertEqual(summary["candidate_families"], 27)
        self.assertEqual(summary["candidate_splits"][exposure.base.PENDING], 32)
        self.assertEqual(summary["contacts"], 77)
        self.assertEqual(summary["actions"]["cross_split_review"], 7)
        self.assertEqual(summary["actions"]["review_before_assignment"], 50)
        extra = [c for c in r["comparisons"] if c["group"] == "parity"]
        self.assertEqual(sorted(c["source"] for c in extra if c["material"] == "prompt"),
                         ["plan-113", "plan-411"])
        self.assertEqual([c["target"] for c in extra if c["source"] == "201275fe/V3"],
                         ["graph/envelope2"])
        for k in self.rows:
            self.assertEqual(len(exposure.base.focus(r, "201275fe/"+k)["same_family"]), 2)

    def test_stale_review(self):
        here = exposure.base.HERE
        parent = exposure.supplement.append_intake(read_json(here/"intake.json"),
                                                   read_json(here/"diagonal_addition.json"))
        raw = read_json(HERE/"exposure.json")
        changed = deepcopy(raw)
        changed["comparisons"][0]["residual"] = "replaced"
        self.assertRaises(ValueError, exposure.binding, changed, parent)
        self.assertRaises(ValueError, exposure.binding, raw, {})


class MathTests(unittest.TestCase):
    def test_pure_completions(self):
        for i, j in product(range(-8, 9), repeat=2):
            x, z = i/8, j/8
            # Independent construction by applying a one-qubit unitary to one half.
            a, b, c, e = (sqrt((1+r*x)*(1+s*z)/8)
                          for r, s in ((1, 1), (-1, 1), (1, -1), (-1, -1)))
            state = (a+1j*b, e+1j*c, -e+1j*c, a-1j*b)
            self.assertAlmostEqual(sum(abs(t)**2 for t in state), 1)
            self.assertAlmostEqual(sum(t.conjugate()*u for t, u in zip(state, state[::-1])), x)
            self.assertAlmostEqual(sum(v*abs(t)**2 for t, v in zip(state, (1, -1, -1, 1))), z)
            self.assertAlmostEqual(sum(abs(t)**2 for t in state[:2]), 0.5)
            self.assertAlmostEqual(sum(t.conjugate()*u for t, u in zip(state[:2], state[2:])), 0)

    def test_minimum_bell_mixtures(self):
        for i, j in product(range(9), repeat=2):
            u, v = F(i, 8), F(j, 8)
            # Preferred signs are ++ after local flips. Bell populations from the mixtures.
            w = max(F(0), u+v-1)
            mixed = 1-u-v+w
            p = {(a, b): mixed/4+(u-w)*(a == 1)/2+(v-w)*(b == 1)/2+w*(a == b == 1)
                 for a, b in product((-1, 1), repeat=2)}
            self.assertGreaterEqual(min(p.values()), 0)
            self.assertEqual(sum(p.values()), 1)
            self.assertEqual(sum(a*t for (a, b), t in p.items()), u)
            self.assertEqual(sum(b*t for (a, b), t in p.items()), v)
            # Transposing Bob reverses YY, yielding this multiset of eigenvalues.
            self.assertEqual((sum(abs(F(1, 2)-t) for t in p.values())-1)/2, w/2)

    def test_flip_couplings_and_joint_law(self):
        observed = (F(1, 2), F(3, 8), F(1, 8))
        for j in range(33):
            t = F(j, 32)
            a, b, c = F(1, 2)+t/4, F(3, 8)+t/8, F(1, 8)+t/8
            joint = {(x, y): (1+x*a+y*b+x*y*c)/4 for x, y in product((-1, 1), repeat=2)}
            self.assertGreaterEqual(min(joint.values()), 0)
            self.assertEqual(joint[1, 1], F(1, 2)+t/8)
            for r, z in zip(observed, (a, b, c)):
                h = (r/z-F(1, 2))/4
                q = [F(3, 4)+h, F(1, 8)-h, F(1, 8)-h, h]
                self.assertGreaterEqual(min(q), 0)
                self.assertEqual(sum(q), 1)
                self.assertEqual(q[1]+q[3], F(1, 8))
                self.assertEqual((q[0]-q[1]-q[2]+q[3])*z, r)
        a, b, c = [r*16/9 for r in observed]
        self.assertGreater(a+b, 1+c)

    def test_signed_operator_and_orthogonal_source(self):
        for n in range(2, 8):
            d = 1 << n

            def diagonal(x):
                return (-1)**(x & (x >> 1)).bit_count()

            for s in range(1, d):
                z = ((s << 1) ^ (s >> 1)) & (d-1)
                m = (s & z).bit_count()
                self.assertEqual(m % 2, 0)
                sign = diagonal(s)*(-1)**(m//2)
                for x in range(d):
                    phase = 1j**m * (-1)**(x & z).bit_count()
                    self.assertEqual(sign*phase, diagonal(x)*diagonal(x ^ s))
                self.assertEqual(sum((s & y).bit_count() % 2 == 0 for y in range(1, d)), d//2-1)

    def test_variance_on_all_conjugate_basis_states(self):
        for n in range(2, 6):
            d = 1 << n
            reciprocal = {s: F(s+2, 3) for s in range(1, d)}
            scale = sum(reciprocal.values())/d
            for y in range(d):
                first = second = 0
                for s, inv in reciprocal.items():
                    for sign in (-1, 1):
                        prob = inv/(d*scale)*(1+sign*(-1)**(s & y).bit_count()/inv)/2
                        value = F(1, d)+sign*scale
                        first += prob*value
                        second += prob*value**2
                self.assertEqual(first, int(y == 0))
                self.assertEqual(second-first**2, scale**2-(first-F(1, d))**2)
            uniform = sum(v**2 for v in reciprocal.values())*(d-1)/d**2
            self.assertGreater(uniform, scale**2)


if __name__ == "__main__":
    unittest.main()
