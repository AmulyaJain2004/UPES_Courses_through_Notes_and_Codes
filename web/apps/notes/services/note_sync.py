"""Rendering loaded note files and storing them against their catalog units."""

from apps.catalog.models import Unit
from apps.notes.exceptions import NoteError
from apps.notes.models import Note
from apps.notes.services.markdown_renderer import MarkdownRenderer
from apps.notes.services.note_loader import NoteFile


class NoteSynchronizer:
    """Rebuilds every note. Run after the catalog sync, inside the same transaction."""

    def __init__(self, renderer: MarkdownRenderer | None = None):
        self.renderer = renderer or MarkdownRenderer()

    def sync(self, note_files: list[NoteFile]) -> int:
        Note.objects.all().delete()
        units_by_location = {
            (unit.course.programme.slug, unit.course.semester, unit.course.slug, unit.number): unit
            for unit in Unit.objects.select_related("course__programme")
        }
        notes = []
        for note_file in note_files:
            location = (
                note_file.programme_slug,
                note_file.semester,
                note_file.course_slug,
                note_file.unit_number,
            )
            unit = units_by_location.get(location)
            if unit is None:
                raise NoteError(
                    f"{note_file.source_path}: no such unit in the catalog. "
                    "Check the programme and course folder names, the semester and the unit number."
                )
            rendered = self.renderer.render(note_file.markdown_text)
            notes.append(
                Note(
                    unit=unit,
                    title=note_file.title or unit.title,
                    body_html=rendered.html,
                    plain_text=rendered.plain_text,
                    table_of_contents=[
                        {"level": heading.level, "anchor": heading.anchor, "text": heading.text}
                        for heading in rendered.headings
                    ],
                    authors=list(note_file.authors),
                    sources=list(note_file.sources),
                    updated_on=note_file.updated_on,
                    source_path=note_file.source_path,
                )
            )
        Note.objects.bulk_create(notes)
        return len(notes)
