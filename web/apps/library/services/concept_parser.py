"""
Reading one concept folder (`concepts/<subject>/<concept>/index.md` plus its
artifact files) into a ConceptIR.

Only checks that need nothing but this one folder happen here. Checks across
files (does a prerequisite exist? is a source defined?) are LibraryValidator's.
"""

from __future__ import annotations

import datetime
import re
from pathlib import Path

from pygments.lexers import get_lexer_for_filename
from pygments.util import ClassNotFound

from apps.core.exceptions import ContentError
from apps.library.ir import ArtifactIR, ArtifactKind, ConceptIR, Review, ReviewStatus, SubjectIR
from apps.library.services import documents
from apps.library.services.block_parser import BlockParser
from apps.library.services.diagram_renderer import DiagramRenderer
from apps.library.services.markdown_renderer import highlight_source

CONCEPT_FILE_NAME = "index.md"
CONCEPT_ID_PATTERN = re.compile(r"^([a-z0-9]+(?:-[a-z0-9]+)*)\.([a-z0-9]+(?:-[a-z0-9]+)*)$")
REQUIRED_FIELDS = {"id", "title", "subject", "review"}
OPTIONAL_FIELDS = {"aliases", "requires", "related", "parent", "sources", "artifacts"}
REVIEW_FIELDS = {"status"}
OPTIONAL_REVIEW_FIELDS = {"reviewed_by", "reviewed_on"}
ARTIFACT_FIELDS = {"file"}
OPTIONAL_ARTIFACT_FIELDS = {"kind", "title", "caption", "alt", "semantics", "language", "after"}
DIAGRAM_EXTENSION = ".d2"
# Paths under /subjects/<subject>/ that are not concepts.
RESERVED_CONCEPT_SLUGS = frozenset({"collections"})
DIAGRAM_ANCHOR_PREFIX = "diagram-"


class ConceptParser:
    def __init__(
        self,
        block_parser: BlockParser | None = None,
        diagram_renderer: DiagramRenderer | None = None,
    ):
        self.block_parser = block_parser or BlockParser()
        self.diagram_renderer = diagram_renderer or DiagramRenderer()

    def parse(self, folder: Path, subject: SubjectIR, label: str) -> ConceptIR:
        path = folder / CONCEPT_FILE_NAME
        if not path.is_file():
            raise ContentError(f"{label}: missing {CONCEPT_FILE_NAME}")
        label = f"{label}/{CONCEPT_FILE_NAME}"
        header, body = documents.split_front_matter(path.read_text(encoding="utf-8"), label)
        documents.check_keys(header, label, REQUIRED_FIELDS, OPTIONAL_FIELDS)

        concept_id = str(header["id"])
        self._check_identity(concept_id, header, subject, folder.name, label)
        title = documents.text(header["title"], label, "title")
        source_ids = documents.string_list(header.get("sources"), label, "sources")
        review = self._review(header["review"], label)
        if review.status == ReviewStatus.PUBLISHED and not source_ids:
            raise ContentError(f"{label}: a published concept needs at least one source")

        blocks = self.block_parser.parse(
            body, concept_id=concept_id, title=title, default_source_ids=source_ids, label=label
        )
        anchors = {block.anchor for block in blocks}
        artifacts = tuple(
            self._artifact(entry, position, folder, concept_id, anchors, review, label)
            for position, entry in enumerate(self._artifact_entries(header, label))
        )
        diagram_names = [a.name for a in artifacts if a.kind == ArtifactKind.DIAGRAM]
        if len(diagram_names) != len(set(diagram_names)):
            raise ContentError(f"{label}: two diagrams share a file name")
        # Each diagram's figure has the id diagram-<name> on the page.
        taken = anchors & {f"{DIAGRAM_ANCHOR_PREFIX}{name}" for name in diagram_names}
        if taken:
            raise ContentError(f"{label}: anchors {', '.join(sorted(taken))} are kept for diagrams")

        return ConceptIR(
            id=concept_id,
            slug=folder.name,
            subject_id=subject.id,
            title=title,
            aliases=documents.string_list(header.get("aliases"), label, "aliases"),
            requires=documents.string_list(header.get("requires"), label, "requires"),
            related=documents.string_list(header.get("related"), label, "related"),
            parent_id=documents.text(header.get("parent"), label, "parent"),
            source_ids=source_ids,
            review=review,
            blocks=blocks,
            artifacts=artifacts,
            source_path=label,
        )

    @staticmethod
    def _check_identity(concept_id, header, subject: SubjectIR, folder_name, label) -> None:
        match = CONCEPT_ID_PATTERN.match(concept_id)
        if not match:
            raise ContentError(
                f"{label}: id {concept_id!r} must look like <subject>.<name>, "
                "in lowercase letters, digits and -"
            )
        if header["subject"] != subject.id or match.group(1) != subject.id:
            raise ContentError(
                f"{label}: this folder belongs to subject {subject.id!r}; "
                f"set 'subject: {subject.id}' and an id starting '{subject.id}.'"
            )
        if folder_name in RESERVED_CONCEPT_SLUGS:
            raise ContentError(f"{label}: {folder_name!r} is used by another part of the site")
        if match.group(2) != folder_name:
            raise ContentError(
                f"{label}: the folder name must match the id: rename the folder to "
                f"{match.group(2)!r} or the id to '{subject.id}.{folder_name}'"
            )

    @staticmethod
    def _review(value, label) -> Review:
        review_label = f"{label}: review"
        documents.check_keys(value, review_label, REVIEW_FIELDS, OPTIONAL_REVIEW_FIELDS)
        try:
            status = ReviewStatus(value["status"])
        except ValueError as error:
            raise ContentError(
                f"{review_label}: status must be one of "
                f"{', '.join(status.value for status in ReviewStatus)}"
            ) from error
        reviewed_on = value.get("reviewed_on")
        if reviewed_on is not None and not isinstance(reviewed_on, datetime.date):
            raise ContentError(f"{review_label}: reviewed_on must be a date like 2026-12-16")
        reviewed_by = documents.text(value.get("reviewed_by"), review_label, "reviewed_by")
        if status == ReviewStatus.PUBLISHED and not (reviewed_by and reviewed_on):
            raise ContentError(
                f"{review_label}: a published concept needs reviewed_by and reviewed_on"
            )
        return Review(status=status, reviewed_by=reviewed_by, reviewed_on=reviewed_on)

    @staticmethod
    def _artifact_entries(header, label) -> list:
        entries = header.get("artifacts") or []
        if not isinstance(entries, list):
            raise ContentError(f"{label}: 'artifacts' must be a list")
        return entries

    def _artifact(self, entry, position, folder, concept_id, anchors, review, label):
        documents.check_keys(entry, f"{label}: artifact", ARTIFACT_FIELDS, OPTIONAL_ARTIFACT_FIELDS)
        file_name = str(entry["file"])
        artifact_label = f"{label}: artifact {file_name}"
        if "/" in file_name or "\\" in file_name or file_name.startswith("."):
            raise ContentError(f"{artifact_label}: give a file name in the concept's folder")
        path = folder / file_name
        if not path.is_file():
            raise ContentError(f"{artifact_label}: file not found")
        is_diagram = file_name.endswith(DIAGRAM_EXTENSION)
        try:
            kind = ArtifactKind(
                entry.get("kind") or (ArtifactKind.DIAGRAM if is_diagram else ArtifactKind.CODE)
            )
        except ValueError as error:
            raise ContentError(f"{artifact_label}: kind must be code or diagram") from error
        if (kind == ArtifactKind.DIAGRAM) != is_diagram:
            raise ContentError(f"{artifact_label}: diagrams are .d2 files, and .d2 files diagrams")
        after_anchor = documents.text(entry.get("after"), artifact_label, "after")
        if after_anchor and after_anchor not in anchors:
            raise ContentError(f"{artifact_label}: no block has the anchor #{after_anchor}")
        alt = documents.text(entry.get("alt"), artifact_label, "alt")
        name = file_name.rsplit(".", 1)[0]
        if kind == ArtifactKind.DIAGRAM:
            if not documents.SLUG_PATTERN.match(name):
                raise ContentError(
                    f"{artifact_label}: diagram file names use lowercase letters, digits and -"
                )
            if review.status == ReviewStatus.PUBLISHED and not alt:
                raise ContentError(f"{artifact_label}: a published diagram needs 'alt' text")

        source_text = path.read_text(encoding="utf-8")
        language = documents.text(entry.get("language"), artifact_label, "language")
        if kind == ArtifactKind.CODE:
            language = language or _language_of(file_name)
            rendered = highlight_source(source_text, language)
        else:
            rendered = self.diagram_renderer.render(source_text, artifact_label)
        return ArtifactIR(
            id=f"{concept_id}/{file_name}",
            concept_id=concept_id,
            kind=kind,
            file_name=file_name,
            title=documents.text(entry.get("title"), artifact_label, "title") or file_name,
            caption=documents.text(entry.get("caption"), artifact_label, "caption"),
            alt=alt,
            semantics=documents.text(entry.get("semantics"), artifact_label, "semantics"),
            language=language,
            after_anchor=after_anchor,
            source_text=source_text,
            rendered=rendered,
            position=position,
        )


def _language_of(file_name: str) -> str:
    try:
        return get_lexer_for_filename(file_name).aliases[0]
    except ClassNotFound:
        return "text"
