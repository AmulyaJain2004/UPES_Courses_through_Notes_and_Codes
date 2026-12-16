import tempfile
from pathlib import Path

from django.test import TestCase
from django.urls import reverse

from apps.content.services.content_pipeline import ContentPipeline
from apps.core.tests.content_fixtures import FakeDiagramRenderer, write_everything
from apps.search.services.search_service import SearchService


class SearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with tempfile.TemporaryDirectory() as directory:
            content_directory = write_everything(Path(directory))
            ContentPipeline(content_directory, diagram_renderer=FakeDiagramRenderer()).sync()

    def search(self, query):
        return SearchService().search(query)

    def test_concepts_come_first_and_match_title_aliases_and_subject(self):
        [first, *_] = self.search("deadlock")
        self.assertEqual((first.kind, first.title), ("Concept", "Deadlock"))
        self.assertEqual(first.url, "/subjects/operating-systems/deadlock/")
        self.assertEqual(
            first.context, "A set of processes each waiting for a resource another one holds."
        )
        self.assertEqual(self.search("task")[0].title, "Process")
        self.assertIn(
            "Deadlock", [r.title for r in self.search("operating systems") if r.kind == "Concept"]
        )

    def test_sections_link_to_their_block_anchor(self):
        results = [result for result in self.search("held by one") if result.kind == "Section"]
        self.assertEqual(
            [(result.title, result.url) for result in results],
            [
                (
                    "Deadlock: Mutual exclusion",
                    "/subjects/operating-systems/deadlock/#mutual-exclusion",
                )
            ],
        )
        self.assertIn("held by one process", results[0].context)

    def test_finds_courses_and_units(self):
        self.assertEqual(self.search("cseg2046")[0].title, "CSEG2046 Database Management Systems")
        kinds = [result.kind for result in self.search("introduction")]
        self.assertIn("Unit", kinds)

    def test_every_word_must_match(self):
        self.assertEqual(self.search("deadlock astrology"), [])

    def test_search_page_makes_four_queries(self):
        with self.assertNumQueries(4):
            response = self.client.get(reverse("search:results"), {"q": "deadlock"})
        self.assertContains(response, "Deadlock")
        self.assertNotContains(response, "<script")

    def test_empty_search_shows_a_hint(self):
        with self.assertNumQueries(0):
            response = self.client.get(reverse("search:results"))
        self.assertContains(response, "Type a concept")
