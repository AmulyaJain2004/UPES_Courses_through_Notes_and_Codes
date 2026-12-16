import tempfile
from pathlib import Path

from django.test import TestCase
from django.urls import reverse

from apps.catalog.tests.content_fixtures import write_content, write_note
from apps.content.services.content_pipeline import ContentPipeline
from apps.search.services.search_service import SearchService


class SearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with tempfile.TemporaryDirectory() as directory:
            content_directory = write_content(Path(directory))
            write_note(
                content_directory,
                "btech-cse/semester-3/database-management-systems/unit-1.md",
                "A primary key identifies each row of a relation.\n",
            )
            ContentPipeline(content_directory).sync()

    def search(self, query):
        return SearchService().search(query)

    def test_finds_courses_by_name_and_code(self):
        self.assertEqual(self.search("database")[0].kind, "Course")
        self.assertEqual(self.search("cseg2046")[0].title, "CSEG2046 Database Management Systems")

    def test_finds_units_and_notes(self):
        kinds = [result.kind for result in self.search("introduction")]
        self.assertIn("Unit", kinds)
        [note_result] = self.search("primary key")
        self.assertEqual(note_result.kind, "Notes")
        self.assertIn("primary key", note_result.context)

    def test_every_word_must_match(self):
        self.assertEqual(self.search("database astrology"), [])

    def test_search_page_makes_three_queries(self):
        with self.assertNumQueries(3):
            response = self.client.get(reverse("search:results"), {"q": "database"})
        self.assertContains(response, "Database Management Systems")

    def test_empty_search_shows_a_hint(self):
        with self.assertNumQueries(0):
            response = self.client.get(reverse("search:results"))
        self.assertContains(response, "Type a course name")
