import tempfile
from pathlib import Path

from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from apps.catalog.tests.content_fixtures import DATABASE_COURSE, write_content, write_note
from apps.content.services.content_pipeline import ContentPipeline

MAX_PAGE_BYTES = 30 * 1024
BTECH = {"programme_slug": "btech-cse"}
DATABASE = {**BTECH, "semester": 3, "course_slug": "database-management-systems"}


class CatalogPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with tempfile.TemporaryDirectory() as directory:
            content_directory = write_content(Path(directory))
            # A second programme with a course of the same name in the same semester.
            write_content(
                content_directory,
                courses_by_semester={3: [DATABASE_COURSE]},
                specializations=[],
                programme_slug="mca",
                programme_name="Master of Computer Applications",
                short_name="MCA",
                semester_count=4,
                position=2,
            )
            write_note(
                content_directory,
                "btech-cse/semester-3/database-management-systems/unit-1.md",
                "## Keys\n\nA key is $K \\subseteq R$.\n",
            )
            ContentPipeline(content_directory).sync()

    def setUp(self):
        cache.clear()

    def get(self, url_name, **kwargs):
        return self.client.get(reverse(url_name, kwargs=kwargs))

    def test_home_lists_every_programme_with_its_semesters(self):
        with self.assertNumQueries(2):
            response = self.get("catalog:home")
        self.assertContains(response, "B.Tech Computer Science and Engineering</a>")
        self.assertContains(response, "Master of Computer Applications</a>")
        self.assertContains(response, 'href="/btech-cse/semester-3/">Semester 3</a>: 2 courses')
        self.assertContains(response, 'href="/mca/semester-3/">Semester 3</a>: 1 courses')

    def test_programme_lists_semesters_and_specializations(self):
        with self.assertNumQueries(3):
            response = self.get("catalog:programme", **BTECH)
        self.assertContains(response, "Semester 3</a>: 2 courses, notes for 1 of 2 units")
        self.assertContains(response, 'href="/btech-cse/specializations/aiml/"')

    def test_semester_groups_core_and_specialization_courses(self):
        with self.assertNumQueries(2):
            response = self.get("catalog:semester", **BTECH, semester=4)
        self.assertContains(response, "<h2>Artificial Intelligence and Machine Learning</h2>")
        self.assertNotContains(response, "Core courses")

    def test_course_lists_units_with_note_status(self):
        with self.assertNumQueries(3):
            response = self.get("catalog:course", **DATABASE)
        self.assertContains(response, "notes ready")
        self.assertContains(response, "no notes yet")
        self.assertContains(response, "All notes on one page")

    def test_same_course_in_two_programmes_stays_separate(self):
        response = self.get("catalog:course", **{**DATABASE, "programme_slug": "mca"})
        self.assertContains(response, "Master of Computer Applications")
        self.assertNotContains(response, "notes ready")
        self.assertContains(response, 'href="/mca/semester-3/database-management-systems/unit-1/"')

    def test_unit_with_note_shows_rendered_maths(self):
        with self.assertNumQueries(2):
            response = self.get("catalog:unit", **DATABASE, unit_number=1)
        self.assertContains(response, "<math")
        self.assertContains(response, 'href="#keys"')
        self.assertContains(response, "Next: Unit 2")
        self.assertContains(response, "Written by Test Author")
        self.assertContains(response, 'href="/btech-cse/">B.Tech CSE</a>')

    def test_unit_without_note_says_so(self):
        response = self.get("catalog:unit", **DATABASE, unit_number=2)
        self.assertContains(response, "not written yet")

    def test_course_print_page_has_every_note(self):
        response = self.get("catalog:course_print", **DATABASE)
        self.assertContains(response, "Unit 1: Introduction to Databases")
        self.assertContains(response, "<math")

    def test_print_page_is_404_without_notes(self):
        response = self.get(
            "catalog:course_print",
            **BTECH,
            semester=4,
            course_slug="applied-machine-learning",
        )
        self.assertEqual(response.status_code, 404)

    def test_specialization_lists_its_courses(self):
        response = self.get("catalog:specialization", **BTECH, specialization_slug="aiml")
        self.assertContains(response, "Applied Machine Learning")

    def test_unknown_pages_are_404(self):
        for url_name, kwargs in [
            ("catalog:programme", {"programme_slug": "alchemy"}),
            ("catalog:semester", {**BTECH, "semester": 9}),
            ("catalog:semester", {"programme_slug": "alchemy", "semester": 3}),
            ("catalog:course", {**DATABASE, "course_slug": "alchemy"}),
            ("catalog:unit", {**DATABASE, "unit_number": 9}),
            ("catalog:specialization", {**BTECH, "specialization_slug": "alchemy"}),
            ("catalog:specialization", {"programme_slug": "mca", "specialization_slug": "aiml"}),
        ]:
            with self.subTest(url_name=url_name, kwargs=kwargs):
                self.assertEqual(self.get(url_name, **kwargs).status_code, 404)

    def test_old_addresses_redirect_permanently_to_btech_cse(self):
        for old_path, new_path in [
            ("/semester-3/", "/btech-cse/semester-3/"),
            (
                "/semester-3/database-management-systems/unit-1/",
                "/btech-cse/semester-3/database-management-systems/unit-1/",
            ),
            ("/specializations/aiml/", "/btech-cse/specializations/aiml/"),
        ]:
            with self.subTest(old_path=old_path):
                response = self.client.get(old_path)
                self.assertRedirects(response, new_path, status_code=301)

    def test_other_top_level_pages_still_win_over_programmes(self):
        self.assertContains(self.client.get("/about/"), "<h1>About")
        self.assertEqual(self.client.get("/health/").status_code, 200)

    def test_pages_ship_no_javascript_and_stay_small(self):
        for url_name, kwargs in [
            ("catalog:home", {}),
            ("catalog:programme", BTECH),
            ("catalog:semester", {**BTECH, "semester": 3}),
            ("catalog:course", DATABASE),
            ("catalog:unit", {**DATABASE, "unit_number": 1}),
        ]:
            with self.subTest(url_name=url_name):
                html = self.get(url_name, **kwargs).content
                self.assertNotIn(b"<script", html)
                self.assertLess(len(html), MAX_PAGE_BYTES)
