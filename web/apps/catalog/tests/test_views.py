import tempfile
from pathlib import Path

from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from apps.content.services.content_pipeline import ContentPipeline
from apps.core.tests.content_fixtures import (
    DATABASE_COURSE,
    FakeDiagramRenderer,
    write_content,
    write_everything,
)

MAX_PAGE_BYTES = 30 * 1024
UPES = {"university_slug": "upes"}
BTECH = {**UPES, "programme_slug": "btech-cse"}
OPERATING_SYSTEMS = {**BTECH, "semester": 3, "course_slug": "operating-systems"}
DATABASE = {**BTECH, "semester": 3, "course_slug": "database-management-systems"}


class CatalogPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with tempfile.TemporaryDirectory() as directory:
            content_directory = write_everything(Path(directory))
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
            ContentPipeline(content_directory, diagram_renderer=FakeDiagramRenderer()).sync()

    def setUp(self):
        cache.clear()

    def get(self, url_name, **kwargs):
        return self.client.get(reverse(url_name, kwargs=kwargs))

    def test_university_index_lists_universities_and_programmes(self):
        with self.assertNumQueries(2):
            response = self.get("catalog:universities")
        self.assertContains(response, 'href="/u/upes/">UPES University</a>')
        self.assertContains(response, 'href="/u/upes/mca/">MCA</a>')

    def test_university_lists_every_programme_with_its_semesters(self):
        with self.assertNumQueries(3):
            response = self.get("catalog:university", **UPES)
        self.assertContains(response, "B.Tech Computer Science and Engineering</a>")
        self.assertContains(response, "Master of Computer Applications</a>")
        self.assertContains(
            response, 'href="/u/upes/btech-cse/semester-3/">Semester 3</a>: 3 courses'
        )
        self.assertContains(response, "2 of 6 units mapped to concepts")

    def test_programme_lists_semesters_and_specializations(self):
        with self.assertNumQueries(3):
            response = self.get("catalog:programme", **BTECH)
        self.assertContains(response, "Semester 3</a>: 3 courses, 2 of 5 units mapped")
        self.assertContains(response, 'href="/u/upes/btech-cse/specializations/aiml/"')

    def test_semester_groups_core_and_specialization_courses(self):
        with self.assertNumQueries(2):
            response = self.get("catalog:semester", **BTECH, semester=4)
        self.assertContains(response, "<h2>Artificial Intelligence and Machine Learning</h2>")
        self.assertNotContains(response, "Core courses")

    def test_course_lists_units_with_their_concept_counts(self):
        with self.assertNumQueries(4):
            response = self.get("catalog:course", **OPERATING_SYSTEMS)
        self.assertContains(response, "6 hours, 1 concept</small>")
        self.assertContains(response, "8 hours, 2 concepts</small>")
        self.assertContains(response, "6 hours, not mapped yet</small>")
        self.assertContains(response, "Every mapped concept on one page")

    def test_unit_is_an_ordered_route_into_canonical_concepts(self):
        with self.assertNumQueries(3):
            response = self.get("catalog:unit", **OPERATING_SYSTEMS, unit_number=2)
        html = response.content.decode()
        critical = '<a href="/subjects/operating-systems/critical-section/">Critical section</a>'
        deadlock = '<a href="/subjects/operating-systems/deadlock/">Deadlock</a>'
        self.assertIn(critical, html)
        self.assertLess(html.index(critical), html.index(deadlock))
        self.assertIn("The part of a program that touches shared data.", html)
        # A route links to the explanation; it never copies it.
        self.assertNotIn("Both read 5", html)
        self.assertContains(response, "Previous: Unit 1")
        self.assertContains(response, 'href="/u/upes/btech-cse/">B.Tech CSE</a>')

    def test_unmapped_unit_says_so(self):
        response = self.get("catalog:unit", **DATABASE, unit_number=2)
        self.assertContains(response, "not mapped to concepts yet")

    def test_course_print_page_has_every_mapped_concept_in_unit_order(self):
        response = self.get("catalog:course_print", **OPERATING_SYSTEMS)
        html = response.content.decode()
        self.assertIn("Unit 1: Processes", html)
        self.assertLess(html.index("A process is a program"), html.index("Both read 5"))
        self.assertIn('<img src="/subjects/operating-systems/deadlock/wait-for.svg"', html)

    def test_print_page_is_404_without_mapped_units(self):
        self.assertEqual(self.get("catalog:course_print", **DATABASE).status_code, 404)

    def test_same_course_in_two_programmes_stays_separate(self):
        response = self.get("catalog:course", **{**DATABASE, "programme_slug": "mca"})
        self.assertContains(response, "Master of Computer Applications")
        self.assertContains(
            response, 'href="/u/upes/mca/semester-3/database-management-systems/unit-1/"'
        )

    def test_specialization_lists_its_courses(self):
        response = self.get("catalog:specialization", **BTECH, specialization_slug="aiml")
        self.assertContains(response, "Applied Machine Learning")

    def test_unknown_pages_are_404(self):
        for url_name, kwargs in [
            ("catalog:university", {"university_slug": "alchemy"}),
            ("catalog:programme", {**UPES, "programme_slug": "alchemy"}),
            ("catalog:programme", {"university_slug": "alchemy", "programme_slug": "btech-cse"}),
            ("catalog:semester", {**BTECH, "semester": 9}),
            ("catalog:course", {**DATABASE, "course_slug": "alchemy"}),
            ("catalog:unit", {**DATABASE, "unit_number": 9}),
            ("catalog:specialization", {**BTECH, "specialization_slug": "alchemy"}),
            (
                "catalog:specialization",
                {**UPES, "programme_slug": "mca", "specialization_slug": "aiml"},
            ),
        ]:
            with self.subTest(url_name=url_name, kwargs=kwargs):
                self.assertEqual(self.get(url_name, **kwargs).status_code, 404)

    def test_old_addresses_redirect_permanently(self):
        for old_path, new_path in [
            ("/semester-3/", "/u/upes/btech-cse/semester-3/"),
            (
                "/semester-3/database-management-systems/unit-1/",
                "/u/upes/btech-cse/semester-3/database-management-systems/unit-1/",
            ),
            ("/specializations/aiml/", "/u/upes/btech-cse/specializations/aiml/"),
            ("/btech-cse/", "/u/upes/btech-cse/"),
            (
                "/btech-cse/semester-3/operating-systems/",
                "/u/upes/btech-cse/semester-3/operating-systems/",
            ),
        ]:
            with self.subTest(old_path=old_path):
                response = self.client.get(old_path)
                self.assertRedirects(response, new_path, status_code=301)

    def test_other_top_level_pages_still_work(self):
        self.assertContains(self.client.get("/about/"), "<h1>About")
        self.assertEqual(self.client.get("/health/").status_code, 200)

    def test_pages_ship_no_javascript_and_stay_small(self):
        for url_name, kwargs in [
            ("catalog:universities", {}),
            ("catalog:university", UPES),
            ("catalog:programme", BTECH),
            ("catalog:semester", {**BTECH, "semester": 3}),
            ("catalog:course", OPERATING_SYSTEMS),
            ("catalog:unit", {**OPERATING_SYSTEMS, "unit_number": 1}),
        ]:
            with self.subTest(url_name=url_name):
                html = self.get(url_name, **kwargs).content
                self.assertNotIn(b"<script", html)
                self.assertLess(len(html), MAX_PAGE_BYTES)
