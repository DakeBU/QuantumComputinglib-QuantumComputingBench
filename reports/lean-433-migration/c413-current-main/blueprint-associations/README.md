# Actual rendered declaration associations

`observation-004.json` checks the actual generated HTML at the pinned
`32a5cc29db08839cd2429e0d60ad3a386c4223d7` runtime: every public declaration's
catalog URL resolves to an existing fragment, and its own declaration panel
contains exactly one source link to the correct repository, commit and file,
with a source range containing the catalog declaration line. All checked
declarations passed, including every QA-referenced public declaration. The
non-declaration QA identities are explicitly listed outside this probe's scope.

The helper hashes its exact code, catalog, preparation-002 and inspected pages.
Four unit tests cover declaration-local parsing and negative host/repository,
revision, path, query, line-range and CSS-class cases. They do not require Lean.

The original `helper-001.py` and failed `observation-001.json` are retained.
That helper incorrectly required the source range to **start** on the catalog
declaration line; a declaration attribute may legitimately start the Lean
source range one line earlier. All fragments were already present. The
successor checks actual range containment, still requiring the exact
declaration-local link, source file and commit. No HTML, source file or catalog
was changed to satisfy the probe. Two private intermediate passing observations
preceded the unit-test/refactor and explicit repository/query hardening; the
final helper and result are archived here without relabelling those attempts.

Reproduce outside this frozen evidence directory:

```text
python -m unittest discover -s reports/lean-433-migration/c413-current-main/blueprint-associations -p test_blueprint_associations.py
python reports/lean-433-migration/c413-current-main/blueprint-associations/check_blueprint_associations.py --root <integration-checkout> --blueprint <actual-output>/blueprint/html-multi --output <new-scratch-observation.json>
```

This is read-only artifact inspection, not visual browser review, mathematical
equivalence, QA admission, unified-site module/navigation checks, deployment or
main migration. Its source-URL aliases are the old and canonical names of the
same repository. The original immutable QA graph is not replaced by these
current rendered locators.
