import tempfile
from pathlib import Path

from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from apps.content.services.content_pipeline import ContentPipeline
from apps.core.tests.content_fixtures import FakeDiagramRenderer, write_concept, write_everything

MAX_PAGE_BYTES = 30 * 1024
OS = {"subject_slug": "operating-systems"}
DEADLOCK = {**OS, "concept_slug": "deadlock"}


class LibraryPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with tempfile.TemporaryDirectory() as directory:
            content_directory = write_everything(Path(directory))
            write_concept(
                content_directory,
                "unsafe",
                "## Raw HTML {#raw}\n\n<script>alert(1)</script> <img src=x onerror=alert(1)>\n",
                requires=["os.process"],
            )
            ContentPipeline(content_directory, diagram_renderer=FakeDiagramRenderer()).sync()

    def setUp(self):
        cache.clear()

    def get(self, url_name, **kwargs):
        return self.client.get(reverse(url_name, kwargs=kwargs))

    def test_subject_index_lists_subjects_by_domain(self):
        with self.assertNumQueries(2):
            response = self.get("library:subjects")
        self.assertContains(response, "<h2>Computer Science</h2>")
        self.assertContains(response, 'href="/subjects/operating-systems/"')

    def test_subject_page_is_a_map_of_grouped_concepts(self):
        with self.assertNumQueries(4):
            response = self.get("library:subject", **OS)
        html = response.content.decode()
        self.assertIn("<h2>Processes</h2>", html)
        self.assertIn("<h2>Synchronization</h2>", html)
        self.assertIn("<h2>Other concepts</h2>", html)
        self.assertLess(html.index("Critical section</a>"), html.index("Deadlock</a>"))
        self.assertContains(
            response, 'href="/subjects/operating-systems/collections/fundamentals/"'
        )
        self.assertContains(response, "An OS book")

    def test_concept_page_shows_the_canonical_explanation(self):
        with self.assertNumQueries(7):
            response = self.get("library:concept", **DEADLOCK)
        self.assertContains(response, "<h1>Deadlock</h1>")
        self.assertContains(response, "Also called: process deadlock")
        self.assertContains(
            response, '<strong>Requires:</strong> <a href="/subjects/operating-systems/process/">'
        )
        self.assertContains(response, '<h3 id="mutual-exclusion">Mutual exclusion</h3>')
        self.assertContains(response, 'class="callout callout-confusion"')
        self.assertContains(response, 'href="#vs-starvation"')

    def test_concept_page_links_related_resources_curricula_and_sources(self):
        html = self.get("library:concept", **DEADLOCK).content.decode()
        self.assertIn(
            '<a href="/subjects/operating-systems/critical-section/">Critical section</a>', html
        )
        self.assertIn("Synchronization explained", html)
        self.assertIn(
            'href="/u/upes/btech-cse/semester-3/operating-systems/unit-2/">Unit 2: Synchronization',
            html,
        )
        self.assertIn("Operating Systems: Three Easy Pieces", html)
        self.assertIn("Lecture notes", html)
        self.assertIn("Reviewed by Test Reviewer on 16 Dec 2026.", html)

    def test_related_shows_on_both_concepts(self):
        response = self.get("library:concept", **OS, concept_slug="critical-section")
        self.assertContains(
            response, '<a href="/subjects/operating-systems/deadlock/">Deadlock</a>'
        )

    def test_artifacts_are_placed_in_the_page(self):
        html = self.get("library:concept", **DEADLOCK).content.decode()
        diagram = '<img src="/subjects/operating-systems/deadlock/wait-for.svg"'
        self.assertIn(diagram, html)
        self.assertLess(html.index("All four must hold"), html.index(diagram))
        self.assertLess(html.index(diagram), html.index('id="mutual-exclusion"'))
        self.assertIn('alt="Two processes each waiting for the other"', html)
        self.assertIn('<span class="k">def</span>', html)

    def test_diagram_is_served_as_svg_with_its_own_policy(self):
        response = self.get("library:diagram", **DEADLOCK, diagram_name="wait-for")
        self.assertEqual(response["Content-Type"], "image/svg+xml; charset=utf-8")
        self.assertIn("style-src 'unsafe-inline'", response["Content-Security-Policy"])
        self.assertNotIn("script-src", response["Content-Security-Policy"])
        self.assertIn(b"<svg", response.content)

    def test_collection_lists_concepts_in_order(self):
        with self.assertNumQueries(2):
            response = self.get("library:collection", **OS, collection_slug="fundamentals")
        html = response.content.decode()
        positions = [
            html.index(f"{title}</a>") for title in ("Process", "Critical section", "Deadlock")
        ]
        self.assertEqual(positions, sorted(positions))

    def test_raw_html_in_content_never_executes(self):
        response = self.get("library:concept", **OS, concept_slug="unsafe")
        self.assertNotContains(response, "<script>alert")
        self.assertNotContains(response, "<img src=x")
        self.assertContains(response, "&lt;script&gt;alert(1)&lt;/script&gt;")

    def test_unknown_pages_are_404(self):
        for url_name, kwargs in [
            ("library:subject", {"subject_slug": "alchemy"}),
            ("library:concept", {**OS, "concept_slug": "alchemy"}),
            ("library:concept", {"subject_slug": "alchemy", "concept_slug": "deadlock"}),
            ("library:collection", {**OS, "collection_slug": "alchemy"}),
            ("library:diagram", {**DEADLOCK, "diagram_name": "alchemy"}),
        ]:
            with self.subTest(url_name=url_name, kwargs=kwargs):
                self.assertEqual(self.get(url_name, **kwargs).status_code, 404)

    def test_pages_work_without_javascript_and_stay_small(self):
        for url_name, kwargs in [
            ("pages:home", {}),
            ("library:subjects", {}),
            ("library:subject", OS),
            ("library:concept", DEADLOCK),
            ("library:collection", {**OS, "collection_slug": "fundamentals"}),
        ]:
            with self.subTest(url_name=url_name):
                response = self.get(url_name, **kwargs)
                self.assertEqual(response.status_code, 200)
                self.assertNotIn(b"<script", response.content)
                self.assertIn("script-src 'none'", response["Content-Security-Policy"])
                self.assertLess(len(response.content), MAX_PAGE_BYTES)

    def test_home_page_leads_with_subjects_then_universities(self):
        with self.assertNumQueries(4):
            html = self.get("pages:home").content.decode()
        self.assertLess(html.index("Operating Systems</a>"), html.index("UPES University</a>"))
        self.assertIn('href="/u/upes/btech-cse/">B.Tech CSE</a>', html)

    def test_sitemap_lists_canonical_pages(self):
        response = self.client.get(reverse("sitemap"))
        for path in [
            "/subjects/",
            "/subjects/operating-systems/",
            "/subjects/operating-systems/deadlock/",
            "/subjects/operating-systems/collections/fundamentals/",
            "/u/upes/btech-cse/semester-3/operating-systems/unit-2/",
        ]:
            self.assertContains(response, f"<loc>http://testserver{path}</loc>")
