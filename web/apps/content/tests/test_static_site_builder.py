import tempfile
from pathlib import Path

from django.test import TestCase, override_settings

from apps.catalog.tests.content_fixtures import write_content, write_note
from apps.content.services.content_pipeline import ContentPipeline
from apps.content.services.static_site_builder import StaticSiteBuilder


class StaticSiteBuilderTests(TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        root = Path(temporary_directory.name)
        content_directory = write_content(root / "content")
        write_note(
            content_directory, "btech-cse/semester-3/database-management-systems/unit-1.md", "Hi\n"
        )
        ContentPipeline(content_directory).sync()
        self.static_root = root / "static-root"
        (self.static_root / "css").mkdir(parents=True)
        (self.static_root / "css" / "site.css").write_text("body {}")
        self.output_directory = root / "site"

    def build(self):
        with override_settings(STATIC_ROOT=self.static_root, ALLOWED_HOSTS=["courses.example"]):
            return StaticSiteBuilder(self.output_directory, "https://courses.example").build()

    def test_writes_every_catalog_page_as_index_html(self):
        summary = self.build()

        for relative_path in [
            "index.html",
            "about/index.html",
            "btech-cse/semester-3/index.html",
            "btech-cse/semester-3/database-management-systems/index.html",
            "btech-cse/semester-3/database-management-systems/unit-1/index.html",
            "btech-cse/semester-3/database-management-systems/print/index.html",
            "btech-cse/index.html",
            "btech-cse/specializations/aiml/index.html",
            "404.html",
            "robots.txt",
            "sitemap.xml",
            "static/css/site.css",
        ]:
            with self.subTest(relative_path=relative_path):
                self.assertTrue((self.output_directory / relative_path).is_file())
        self.assertGreater(summary.page_count, 8)

    def test_server_rendered_pages_are_left_out(self):
        self.build()
        self.assertFalse((self.output_directory / "contact").exists())
        self.assertFalse((self.output_directory / "search").exists())

    def test_absolute_urls_use_the_public_address(self):
        self.build()
        sitemap = (self.output_directory / "sitemap.xml").read_text()
        self.assertIn("<loc>https://courses.example/btech-cse/semester-3/</loc>", sitemap)
