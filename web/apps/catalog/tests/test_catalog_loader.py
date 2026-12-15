import tempfile
from pathlib import Path

from django.test import SimpleTestCase

from apps.catalog.exceptions import CatalogError
from apps.catalog.services.catalog_loader import CatalogLoader
from apps.catalog.tests.content_fixtures import DATABASE_COURSE, write_content


class CatalogLoaderTests(SimpleTestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.content_directory = Path(temporary_directory.name)

    def load(self, **content):
        write_content(self.content_directory, **content)
        return CatalogLoader(self.content_directory / "catalog").load()

    def test_reads_courses_units_and_specializations(self):
        catalog = self.load()

        self.assertEqual([s.slug for s in catalog.specializations], ["aiml"])
        database_course = catalog.courses[0]
        self.assertEqual(database_course.slug, "database-management-systems")
        self.assertEqual(database_course.semester, 3)
        self.assertEqual(
            [unit.title for unit in database_course.units][0], "Introduction to Databases"
        )
        self.assertEqual(catalog.courses[2].specialization_slugs, ("aiml",))

    def test_rejects_gaps_in_unit_numbers(self):
        broken_course = {**DATABASE_COURSE, "units": [{"number": 2, "title": "X", "hours": 1}]}
        with self.assertRaisesMessage(CatalogError, "units must be numbered"):
            self.load(courses_by_semester={3: [broken_course]})

    def test_rejects_unknown_specializations(self):
        course = {**DATABASE_COURSE, "specializations": ["astrology"]}
        with self.assertRaisesMessage(CatalogError, "unknown specializations"):
            self.load(courses_by_semester={3: [course]})

    def test_rejects_unknown_kind(self):
        with self.assertRaisesMessage(CatalogError, "unknown kind"):
            self.load(courses_by_semester={3: [{**DATABASE_COURSE, "kind": "seminar"}]})

    def test_rejects_two_courses_with_one_name(self):
        with self.assertRaisesMessage(CatalogError, "two courses are both named"):
            self.load(courses_by_semester={3: [DATABASE_COURSE, DATABASE_COURSE]})

    def test_error_names_the_file(self):
        write_content(self.content_directory)
        (self.content_directory / "catalog" / "semester-6.yaml").write_text("courses: [")
        with self.assertRaisesMessage(CatalogError, "semester-6.yaml"):
            CatalogLoader(self.content_directory / "catalog").load()


class RealCatalogTests(SimpleTestCase):
    """The committed catalog must always load."""

    def test_repository_catalog_is_valid(self):
        from django.conf import settings

        catalog = CatalogLoader(settings.CONTENT_DIR / "catalog").load()
        self.assertGreater(len(catalog.courses), 100)
        self.assertEqual(len(catalog.specializations), 9)
