from django.test import SimpleTestCase

from apps.library.services.markdown_renderer import MarkdownRenderer, MarkdownSyntaxError


class MarkdownRendererTests(SimpleTestCase):
    def setUp(self):
        self.renderer = MarkdownRenderer()

    def test_inline_and_block_maths_become_mathml(self):
        rendered = self.renderer.render("Energy $E = mc^2$.\n\n$$\\frac{a}{b}$$\n")
        self.assertIn(
            '<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline">', rendered.html
        )
        self.assertIn('display="block"', rendered.html)
        self.assertIn("<mfrac>", rendered.html)

    def test_invalid_latex_falls_back_to_source(self):
        with self.assertLogs("apps.library.services.markdown_renderer", level="WARNING"):
            rendered = self.renderer.render("$\\frac{a}{$\n")
        self.assertNotIn("<math", rendered.html)

    def test_code_is_highlighted(self):
        rendered = self.renderer.render("```python\ndef add(a, b):\n    return a + b\n```\n")
        self.assertIn('<span class="k">def</span>', rendered.html)

    def test_raw_html_is_escaped(self):
        rendered = self.renderer.render("<script>alert(1)</script>\n\nText <b>bold</b>\n")
        self.assertNotIn("<script>", rendered.html)
        self.assertIn("&lt;script&gt;", rendered.html)

    def test_tables_render(self):
        rendered = self.renderer.render("| A | B |\n|---|---|\n| 1 | 2 |\n")
        self.assertIn("<table>", rendered.html)

    def test_headings_build_a_table_of_contents(self):
        rendered = self.renderer.render("# Title\n\n## Keys\n\n### Primary keys\n\n#### Deep\n")
        self.assertEqual(
            [(heading.level, heading.anchor, heading.text) for heading in rendered.headings],
            [(2, "keys", "Keys"), (3, "primary-keys", "Primary keys")],
        )

    def test_explicit_anchor_is_used_and_removed_from_the_text(self):
        rendered = self.renderer.render("## Mutual exclusion {#mutual-exclusion}\n")
        self.assertIn('<h2 id="mutual-exclusion">Mutual exclusion</h2>', rendered.html)
        self.assertNotIn("{#", rendered.html)

    def test_explicit_anchor_survives_formatting_in_the_heading(self):
        rendered = self.renderer.render("## The *wait* graph {#wait-graph}\n")
        self.assertIn('<h2 id="wait-graph">The <em>wait</em> graph</h2>', rendered.html)

    def test_bad_anchor_is_an_error(self):
        with self.assertRaisesMessage(MarkdownSyntaxError, "lowercase"):
            self.renderer.render("## Heading {#Bad_Anchor}\n")

    def test_containers_parse_by_type(self):
        tokens = self.renderer.parse(":::summary\nA\n:::\n\n:::example {#ex}\nB\n:::\n")
        self.assertEqual(
            [token.type for token in tokens if token.level == 0 and "container" in token.type],
            [
                "container_summary_open",
                "container_summary_close",
                "container_example_open",
                "container_example_close",
            ],
        )

    def test_plain_text_keeps_words_code_and_latex_source(self):
        rendered = self.renderer.render("## Keys\n\nA *key* is $K$.\n\n```sql\nSELECT 1;\n```\n")
        self.assertIn("Keys", rendered.plain_text)
        self.assertIn("A key is K.", rendered.plain_text)
        self.assertIn("SELECT 1;", rendered.plain_text)
        self.assertNotIn("<", rendered.plain_text)
