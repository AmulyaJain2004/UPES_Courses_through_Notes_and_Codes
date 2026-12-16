import tempfile
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

from apps.catalog.exceptions import CatalogError
from apps.catalog.services.catalog_loader import CatalogLoader
from apps.core.tests.content_fixtures import DATABASE_COURSE, write_content


class CatalogLoaderTests(SimpleTestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.content_directory = Path(temporary_directory.name)

    def load(self, **content):
        write_content(self.content_directory, **content)
        return CatalogLoader(self.content_directory / "catalog").load()

    def test_reads_universities_programmes_courses_and_units(self):
        catalog = self.load()
        [university] = catalog.universities
        [programme] = catalog.programmes
        self.assertEqual((university.slug, university.short_name), ("upes", "UPES"))
        self.assertEqual((programme.university_slug, programme.slug), ("upes", "btech-cse"))
        self.assertEqual(programme.semester_count, 8)
        self.assertEqual([s.slug for s in programme.specializations], ["aiml"])
        database_course = programme.courses[0]
        self.assertEqual(database_course.slug, "database-management-systems")
        self.assertEqual(database_course.units[0].title, "Introduction to Databases")
        self.assertEqual(programme.courses[3].specialization_slugs, ("aiml",))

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

    def test_programmes_are_ordered_by_position(self):
        write_content(self.content_directory, programme_slug="mca", position=2)
        catalog = self.load(programme_slug="bca", position=1)
        self.assertEqual([p.slug for p in catalog.programmes], ["bca", "mca"])

    def test_two_universities_keep_their_programmes_apart(self):
        write_content(self.content_directory, university_slug="other")
        catalog = self.load()
        self.assertEqual(
            [(p.university_slug, p.slug) for p in catalog.programmes],
            [("other", "btech-cse"), ("upes", "btech-cse")],
        )

    def test_programme_reads_only_its_own_semester_count(self):
        [programme] = self.load(
            courses_by_semester={2: [DATABASE_COURSE]}, semester_count=2
        ).programmes
        self.assertEqual([course.semester for course in programme.courses], [2])

    def test_rejects_bad_folder_names(self):
        with self.assertRaisesMessage(CatalogError, "lowercase letters"):
            self.load(programme_slug="BTech")

    def test_university_needs_a_file(self):
        write_content(self.content_directory)
        (self.content_directory / "catalog" / "upes" / "university.yaml").unlink()
        with self.assertRaisesMessage(CatalogError, "university.yaml: file not found"):
            CatalogLoader(self.content_directory / "catalog").load()

    def test_programme_needs_a_semester_count(self):
        write_content(self.content_directory)
        (self.content_directory / "catalog" / "upes" / "btech-cse" / "programme.yaml").write_text(
            "name: Only a name\n"
        )
        with self.assertRaisesMessage(CatalogError, "needs 'name' and 'semesters'"):
            CatalogLoader(self.content_directory / "catalog").load()

    def test_error_names_the_file(self):
        write_content(self.content_directory)
        (self.content_directory / "catalog" / "upes" / "btech-cse" / "semester-6.yaml").write_text(
            "courses: ["
        )
        with self.assertRaisesMessage(CatalogError, "semester-6.yaml"):
            CatalogLoader(self.content_directory / "catalog").load()


class RealContentTests(SimpleTestCase):
    """The committed catalog must always load."""

    def test_repository_catalog_is_valid(self):
        catalog = CatalogLoader(settings.CONTENT_DIR / "catalog").load()
        btech = next(p for p in catalog.programmes if p.slug == "btech-cse")
        self.assertEqual(btech.university_slug, "upes")
        self.assertGreater(len(btech.courses), 100)
        self.assertEqual(len(btech.specializations), 9)
