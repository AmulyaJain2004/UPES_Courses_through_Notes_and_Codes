import tempfile
from pathlib import Path

from django.test import SimpleTestCase

from apps.catalog.services.catalog_loader import CatalogLoader
from apps.catalog.services.overlays import OverlayLoader, OverlayValidator
from apps.core.exceptions import ContentError
from apps.core.tests.content_fixtures import (
    FakeDiagramRenderer,
    write_concept,
    write_everything,
    write_overlay,
)
from apps.library.services.concept_parser import ConceptParser
from apps.library.services.library_loader import LibraryLoader


class OverlayTests(SimpleTestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.root = write_everything(Path(temporary_directory.name))

    def problems(self):
        overlays = OverlayLoader(self.root).load()
        catalog = CatalogLoader(self.root / "catalog").load()
        library = LibraryLoader(
            self.root, ConceptParser(diagram_renderer=FakeDiagramRenderer())
        ).load()
        return OverlayValidator().validate(overlays, catalog, library)

    def assert_problem(self, text):
        problems = self.problems()
        self.assertTrue(any(text in problem for problem in problems), problems)

    def test_valid_mapping(self):
        [overlay] = OverlayLoader(self.root).load()
        self.assertEqual(overlay.id, "upes.btech-cse.2023-27.os")
        self.assertEqual(
            [(unit.number, unit.concept_ids) for unit in overlay.units],
            [(1, ("os.process",)), (2, ("os.critical-section", "os.deadlock"))],
        )
        self.assertEqual(self.problems(), [])

    def test_missing_concept_fails(self):
        write_overlay(self.root, units=[{"number": 1, "concepts": ["os.paging"]}])
        self.assert_problem("unit 1: 'os.paging' is not a concept")

    def test_unpublished_concept_fails(self):
        write_concept(self.root, "paging", "Text.\n", review={"status": "draft"})
        write_overlay(self.root, units=[{"number": 3, "concepts": ["os.paging"]}])
        self.assert_problem("'os.paging' is not published yet")

    def test_unit_must_exist_and_titles_must_match(self):
        write_overlay(
            self.root,
            units=[
                {"number": 9, "concepts": ["os.process"]},
                {"number": 1, "title": "Threads", "concepts": ["os.process"]},
            ],
        )
        self.assert_problem("unit 9 is not a unit of Operating Systems")
        self.assert_problem("title 'Threads' does not match the catalog ('Processes')")

    def test_course_must_exist_in_the_programme(self):
        write_overlay(
            self.root, course={"code": "CSEG9999", "title": "Operating Systems", "semester": 3}
        )
        self.assert_problem("no course CSEG9999 in semester 3")

    def test_batch_must_match_the_programme(self):
        write_overlay(self.root, batch="2024-2028")
        self.assert_problem("batch '2024-2028' does not match")

    def test_concept_listed_twice_in_a_unit_fails(self):
        write_overlay(self.root, units=[{"number": 1, "concepts": ["os.process", "os.process"]}])
        self.assert_problem("'os.process' is listed twice")

    def test_overlay_holds_mappings_not_prose(self):
        write_overlay(self.root, notes="Deadlock is when...")
        with self.assertRaisesMessage(ContentError, "unknown fields notes"):
            OverlayLoader(self.root).load()

    def test_overlay_lives_under_its_university(self):
        write_overlay(self.root, university="other")
        with self.assertRaisesMessage(ContentError, "under overlays/other/"):
            OverlayLoader(self.root).load()
