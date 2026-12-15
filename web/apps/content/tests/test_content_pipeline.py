import tempfile
from pathlib import Path

from django.test import TestCase

from apps.catalog.models import Course, Unit
from apps.catalog.tests.content_fixtures import write_content, write_note
from apps.content.services.content_pipeline import ContentPipeline
from apps.notes.exceptions import NoteError
from apps.notes.models import Note


class ContentPipelineTests(TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.content_directory = write_content(Path(temporary_directory.name))

    def test_loads_catalog_and_notes(self):
        write_note(
            self.content_directory,
            "btech-cse/semester-3/database-management-systems/unit-1.md",
            "Hi\n",
        )

        summary = ContentPipeline(self.content_directory).sync()

        self.assertEqual((summary.catalog.course_count, summary.catalog.unit_count), (3, 3))
        self.assertEqual(summary.note_count, 1)
        note = Note.objects.get()
        self.assertEqual(note.title, "Introduction to Databases")
        self.assertEqual(Course.objects.get(code="CSAI2016P").specializations.get().slug, "aiml")

    def test_running_twice_gives_the_same_result(self):
        ContentPipeline(self.content_directory).sync()
        ContentPipeline(self.content_directory).sync()
        self.assertEqual(Course.objects.count(), 3)
        self.assertEqual(Unit.objects.count(), 3)

    def test_note_for_unknown_unit_changes_nothing(self):
        ContentPipeline(self.content_directory).sync()
        write_note(
            self.content_directory,
            "btech-cse/semester-3/database-management-systems/unit-9.md",
            "X",
        )

        with self.assertRaisesMessage(NoteError, "no such unit"):
            ContentPipeline(self.content_directory).sync()

        self.assertEqual(Course.objects.count(), 3)
        self.assertEqual(Note.objects.count(), 0)
