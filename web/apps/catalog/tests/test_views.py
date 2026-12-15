import tempfile
from pathlib import Path

from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from apps.catalog.tests.content_fixtures import write_content, write_note
from apps.content.services.content_pipeline import ContentPipeline

MAX_PAGE_BYTES = 30 * 1024


class CatalogPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with tempfile.TemporaryDirectory() as directory:
            content_directory = write_content(Path(directory))
            write_note(
                content_directory,
                "semester-3/database-management-systems/unit-1.md",
                "## Keys\n\nA key is $K \\subseteq R$.\n",
            )
            ContentPipeline(content_directory).sync()

    def setUp(self):
        cache.clear()

    def get(self, url_name, **kwargs):
        return self.client.get(reverse(url_name, kwargs=kwargs))

    def test_home_lists_semesters_and_specializations(self):
        with self.assertNumQueries(2):
            response = self.get("catalog:home")
        self.assertContains(response, "Semester 3</a>: 2 courses, notes for 1 of 2 units")
        self.assertContains(response, "Artificial Intelligence and Machine Learning")

    def test_semester_groups_core_and_specialization_courses(self):
        with self.assertNumQueries(2):
            response = self.get("catalog:semester", semester=4)
        self.assertContains(response, "<h2>Artificial Intelligence and Machine Learning</h2>")
        self.assertNotContains(response, "Core courses")

    def test_course_lists_units_with_note_status(self):
        with self.assertNumQueries(3):
            response = self.get(
                "catalog:course", semester=3, course_slug="database-management-systems"
            )
        self.assertContains(response, "notes ready")
        self.assertContains(response, "no notes yet")
        self.assertContains(response, "All notes on one page")

    def test_unit_with_note_shows_rendered_maths(self):
        with self.assertNumQueries(2):
            response = self.get(
                "catalog:unit",
                semester=3,
                course_slug="database-management-systems",
                unit_number=1,
            )
        self.assertContains(response, "<math")
        self.assertContains(response, 'href="#keys"')
        self.assertContains(response, "Next: Unit 2")
        self.assertContains(response, "Written by Test Author")

    def test_unit_without_note_says_so(self):
        response = self.get(
            "catalog:unit", semester=3, course_slug="database-management-systems", unit_number=2
        )
        self.assertContains(response, "not written yet")

    def test_course_print_page_has_every_note(self):
        response = self.get(
            "catalog:course_print", semester=3, course_slug="database-management-systems"
        )
        self.assertContains(response, "Unit 1: Introduction to Databases")
        self.assertContains(response, "<math")

    def test_print_page_is_404_without_notes(self):
        response = self.get(
            "catalog:course_print", semester=4, course_slug="applied-machine-learning"
        )
        self.assertEqual(response.status_code, 404)

    def test_specialization_lists_its_courses(self):
        response = self.get("catalog:specialization", specialization_slug="aiml")
        self.assertContains(response, "Applied Machine Learning")

    def test_unknown_pages_are_404(self):
        for url_name, kwargs in [
            ("catalog:semester", {"semester": 9}),
            ("catalog:course", {"semester": 3, "course_slug": "alchemy"}),
            (
                "catalog:unit",
                {"semester": 3, "course_slug": "database-management-systems", "unit_number": 9},
            ),
            ("catalog:specialization", {"specialization_slug": "alchemy"}),
        ]:
            with self.subTest(url_name=url_name):
                self.assertEqual(self.get(url_name, **kwargs).status_code, 404)

    def test_pages_ship_no_javascript_and_stay_small(self):
        for url_name, kwargs in [
            ("catalog:home", {}),
            ("catalog:semester", {"semester": 3}),
            ("catalog:course", {"semester": 3, "course_slug": "database-management-systems"}),
            (
                "catalog:unit",
                {"semester": 3, "course_slug": "database-management-systems", "unit_number": 1},
            ),
        ]:
            with self.subTest(url_name=url_name):
                html = self.get(url_name, **kwargs).content
                self.assertNotIn(b"<script", html)
                self.assertLess(len(html), MAX_PAGE_BYTES)
