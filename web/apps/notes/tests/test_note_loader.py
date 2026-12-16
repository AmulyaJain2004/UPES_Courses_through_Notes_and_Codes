import tempfile
from pathlib import Path

from django.test import SimpleTestCase

from apps.catalog.tests.content_fixtures import write_note
from apps.notes.exceptions import NoteError
from apps.notes.services.note_loader import NoteLoader


class NoteLoaderTests(SimpleTestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.content_directory = Path(temporary_directory.name)
        self.loader = NoteLoader(self.content_directory / "notes")

    def test_reads_location_and_header(self):
        write_note(
            self.content_directory,
            "btech-cse/semester-3/database-management-systems/unit-2.md",
            "Body\n",
        )

        [note_file] = self.loader.load()

        self.assertEqual(
            (
                note_file.programme_slug,
                note_file.semester,
                note_file.course_slug,
                note_file.unit_number,
            ),
            ("btech-cse", 3, "database-management-systems", 2),
        )
        self.assertEqual(note_file.authors, ("Test Author",))
        self.assertEqual(note_file.markdown_text, "Body\n")

    def test_drafts_are_skipped(self):
        write_note(
            self.content_directory,
            "btech-cse/semester-3/x/unit-1.md",
            "Body",
            header="draft: true\n",
        )
        self.assertEqual(self.loader.load(), [])

    def test_missing_notes_folder_means_no_notes(self):
        self.assertEqual(self.loader.load(), [])

    def test_wrong_location_is_an_error(self):
        write_note(self.content_directory, "dbms/unit-1.md", "Body")
        with self.assertRaisesMessage(NoteError, "dbms/unit-1.md"):
            self.loader.load()

    def test_missing_header_is_an_error(self):
        note_path = (
            self.content_directory / "notes" / "btech-cse" / "semester-3" / "x" / "unit-1.md"
        )
        note_path.parent.mkdir(parents=True)
        note_path.write_text("No header here")
        with self.assertRaisesMessage(NoteError, "missing the --- header"):
            self.loader.load()
