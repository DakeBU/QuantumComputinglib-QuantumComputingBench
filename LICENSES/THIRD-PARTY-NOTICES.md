# Third-party reuse notices

This supplement accompanies, and does not replace or modify, the project's
existing [NOTICE.md](../NOTICE.md). The project default remains MIT; see
[LICENSE](../LICENSE). Third-party components retain their own licenses and
notices. See [reuse scope](REUSE.md).

The standard [Apache-2.0 text](Apache-2.0.txt) is provided for components
that specify it, not to relicense this project, references or other materials.

## Bundled MathJax 3.2.2

- Upstream: <https://github.com/mathjax/MathJax/tree/3.2.2>.
- License: Apache-2.0. Its original license is retained at
  `website/static/vendor/mathjax@3.2.2/LICENSE`.
- The adjacent `README.md` records package provenance and the existing
  whitespace-only modification. Keep both with redistributed runtime assets.
- This project's MIT license does not replace MathJax's license.

## Anthropic lattices adaptation

The proof adaptations in `QuantumBlockEncoding/LatticeRotationTree.lean`
and `QuantumBlockEncoding/LatticeCDF.lean` use, respectively, the
angle-error and dyadic interval-splitting arguments from
`anthropics/formal-math`, `lattices/`, commit
`487d55985d80f85f6b749248c513ec43eae38336`. The sealed experimental
versions of these adaptations likewise retain their own notices.
Copyright 2026 Anthropic, PBC; Apache-2.0. The exact upstream LICENSE and NOTICE
are retained under `research-wiki/external-lean-libraries/anthropic-lattices/`.
The adapted Lean files record their modifications. This does not
relicense unrelated project-authored work or assert local proof admission.

## References and dependencies

The existing project notices, [attribution](../docs/attribution.md) and pinned
external-library cards distinguish inspiration, dependency use and incorporated
source. A reference is not a grant to copy source, figures, papers or datasets.
Keep the exact upstream licenses/copyright notices and any upstream NOTICE
when redistributing covered components. This supplement is not a complete
dependency-license inventory and adds no conditions to MIT or Apache-2.0.
