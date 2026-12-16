import tempfile
from pathlib import Path

from django.test import TestCase, override_settings

from apps.content.services.content_pipeline import ContentPipeline
from apps.content.services.static_site_builder import StaticSiteBuilder
from apps.core.tests.content_fixtures import FakeDiagramRenderer, write_everything


class StaticSiteBuilderTests(TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        root = Path(temporary_directory.name)
        content_directory = write_everything(root / "content")
        ContentPipeline(content_directory, diagram_renderer=FakeDiagramRenderer()).sync()
        self.static_root = root / "static-root"
        (self.static_root / "css").mkdir(parents=True)
        (self.static_root / "css" / "site.css").write_text("body {}")
        self.output_directory = root / "site"

    def build(self):
        with override_settings(STATIC_ROOT=self.static_root, ALLOWED_HOSTS=["courses.example"]):
            return StaticSiteBuilder(self.output_directory, "https://courses.example").build()

    def test_writes_every_page_as_index_html(self):
        summary = self.build()

        course = "u/upes/btech-cse/semester-3/operating-systems"
        for relative_path in [
            "index.html",
            "about/index.html",
            "subjects/index.html",
            "subjects/operating-systems/index.html",
            "subjects/operating-systems/deadlock/index.html",
            "subjects/operating-systems/collections/fundamentals/index.html",
            "u/index.html",
            "u/upes/index.html",
            "u/upes/btech-cse/index.html",
            "u/upes/btech-cse/semester-3/index.html",
            f"{course}/index.html",
            f"{course}/unit-2/index.html",
            f"{course}/print/index.html",
            "u/upes/btech-cse/specializations/aiml/index.html",
            "404.html",
            "robots.txt",
            "sitemap.xml",
            "static/css/site.css",
        ]:
            with self.subTest(relative_path=relative_path):
                self.assertTrue((self.output_directory / relative_path).is_file())
        self.assertGreater(summary.page_count, 20)

    def test_diagrams_are_written_as_svg_files(self):
        self.build()
        svg = self.output_directory / "subjects/operating-systems/deadlock/wait-for.svg"
        self.assertTrue(svg.read_text().startswith("<svg"))

    def test_concept_page_in_the_export_needs_no_javascript(self):
        self.build()
        html = (
            self.output_directory / "subjects/operating-systems/deadlock/index.html"
        ).read_text()
        self.assertIn('<h3 id="mutual-exclusion">Mutual exclusion</h3>', html)
        self.assertNotIn("<script", html)

    def test_server_rendered_pages_are_left_out(self):
        self.build()
        self.assertFalse((self.output_directory / "contact").exists())
        self.assertFalse((self.output_directory / "search").exists())

    def test_absolute_urls_use_the_public_address(self):
        self.build()
        sitemap = (self.output_directory / "sitemap.xml").read_text()
        self.assertIn(
            "<loc>https://courses.example/subjects/operating-systems/deadlock/</loc>", sitemap
        )
        self.assertIn("<loc>https://courses.example/u/upes/btech-cse/semester-3/</loc>", sitemap)
