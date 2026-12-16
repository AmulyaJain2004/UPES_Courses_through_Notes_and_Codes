"""
Reading note files into plain data.

A note lives at `content/notes/<programme>/semester-<n>/<course-slug>/unit-<k>.md`
and starts
with a YAML header:

    ---
    authors: [Your Name]
    sources: ["Faculty slides, unit 2", "Own class notes"]
    updated: 2026-12-15
    draft: false          # true keeps it off the site
    ---
"""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from apps.notes.exceptions import NoteError

NOTE_PATH_PATTERN = re.compile(r"^([a-z0-9-]+)/semester-(\d+)/([a-z0-9-]+)/unit-(\d+)\.md$")
FRONT_MATTER_PATTERN = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)


@dataclass(frozen=True)
class NoteFile:
    programme_slug: str
    semester: int
    course_slug: str
    unit_number: int
    source_path: str
    title: str | None
    authors: tuple[str, ...]
    sources: tuple[str, ...]
    updated_on: datetime.date | None
    markdown_text: str


class NoteLoader:
    def __init__(self, notes_directory: Path):
        self.notes_directory = notes_directory

    def load(self) -> list[NoteFile]:
        if not self.notes_directory.exists():
            return []
        note_files = []
        for path in sorted(self.notes_directory.rglob("*.md")):
            relative_path = path.relative_to(self.notes_directory).as_posix()
            if relative_path.lower() == "readme.md":
                continue
            note_file = self._read(path, relative_path)
            if note_file is not None:
                note_files.append(note_file)
        return note_files

    def _read(self, path: Path, relative_path: str) -> NoteFile | None:
        location = NOTE_PATH_PATTERN.match(relative_path)
        if not location:
            raise NoteError(
                f"{relative_path}: notes must be at "
                "<programme>/semester-<n>/<course-slug>/unit-<k>.md"
            )
        text = path.read_text(encoding="utf-8")
        front_matter_match = FRONT_MATTER_PATTERN.match(text)
        if not front_matter_match:
            raise NoteError(f"{relative_path}: missing the --- header block at the top")
        try:
            front_matter = yaml.safe_load(front_matter_match.group(1)) or {}
        except yaml.YAMLError as error:
            raise NoteError(f"{relative_path}: invalid header: {error}") from error
        if front_matter.get("draft"):
            return None
        updated_on = front_matter.get("updated")
        if updated_on is not None and not isinstance(updated_on, datetime.date):
            raise NoteError(f"{relative_path}: 'updated' must be a date like 2026-12-15")
        return NoteFile(
            programme_slug=location.group(1),
            semester=int(location.group(2)),
            course_slug=location.group(3),
            unit_number=int(location.group(4)),
            source_path=relative_path,
            title=front_matter.get("title"),
            authors=tuple(front_matter.get("authors") or ()),
            sources=tuple(front_matter.get("sources") or ()),
            updated_on=updated_on,
            markdown_text=text[front_matter_match.end() :],
        )
