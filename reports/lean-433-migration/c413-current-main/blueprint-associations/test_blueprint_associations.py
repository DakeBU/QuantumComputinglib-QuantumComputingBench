import unittest
from check_blueprint_associations import COMMIT, Page, source_matches


class AssociationTests(unittest.TestCase):
    def test_source_link_may_include_preceding_attribute_line(self):
        decl = {"source": "QuantumBlockEncoding/Foo.lean", "line": 168}
        base = "https://github.com/DakeBU/Quantum-Computing-Block-Encoding/blob/" + COMMIT + "/" + decl["source"]
        self.assertTrue(source_matches(base + "#L167-L173", decl))
        self.assertTrue(source_matches(base + "#L168", decl))
        self.assertFalse(source_matches(base + "#L167", decl))
        self.assertFalse(source_matches(base + "#L169-L173", decl))
        self.assertFalse(source_matches(base + "#L168-L167", decl))

    def test_wrong_revision_path_host_scheme_or_unpinned_link_refused(self):
        decl = {"source": "QuantumBlockEncoding/Foo.lean", "line": 168}
        link = "https://github.com/DakeBU/Quantum-Computing-Block-Encoding/blob/" + COMMIT + "/" + decl["source"] + "#L168"
        for changed in (link.replace(COMMIT, "main"), link.replace("Foo.lean", "Bar.lean"),
                        link.replace("github.com", "example.org"), link.replace("https:", "http:"),
                        link.replace("/DakeBU/", "/DifferentOwner/"),
                        link.replace("#L168", "?spoof=1#L168"),
                        link.replace("#L168", "#L168-L0")):
            self.assertFalse(source_matches(changed, decl))

    def test_parser_links_are_declaration_local_not_page_global(self):
        raw = b'<div id="alpha"><div data-decl="A"><div><a class="bp_external_decl_source_path" href="a">A</a></div></div><div data-decl="B"><a class="bp_external_decl_source_path" href="b">B</a></div><a class="bp_external_decl_source_path" href="global">g</a></div>'
        page = Page(raw)
        self.assertEqual(page.ids, {"alpha"})
        self.assertEqual(page.sources, {"A": {"a"}, "B": {"b"}})

    def test_parser_requires_exact_source_link_class_and_unescapes_attributes(self):
        page = Page(b'<div data-decl="A"><a class="not_bp_external_decl_source_path" href="wrong">bad</a><a class="x bp_external_decl_source_path" href="a?x=1&amp;y=2">good</a></div>')
        self.assertEqual(page.sources, {"A": {"a?x=1&y=2"}})


if __name__ == "__main__":
    unittest.main()
