"""
Reading the knowledge library in `content/` into a LibraryIR.

    domains/<domain>.yaml
    subjects/<subject-slug>.yaml
    concepts/<subject-slug>/<concept>/index.md   (+ artifact files)
    sources/*.yaml          list under `sources:`
    resources/*.yaml        list under `resources:`
    collections/<subject-slug>/<collection>.yaml

Every file is read even after a problem, so one run reports every problem.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from apps.core.exceptions import ContentError
from apps.library.ir import (
    CollectionIR,
    ConceptGroupIR,
    ConceptIR,
    DomainIR,
    LibraryIR,
    ResourceIR,
    SourceIR,
    SubjectIR,
)
from apps.library.services import documents
from apps.library.services.concept_parser import ConceptParser

SOURCE_KINDS = {"book", "documentation", "paper", "article", "standard", "course", "website"}
SOURCE_ACCESS = {"open", "free", "restricted"}
RESOURCE_KINDS = {
    "video",
    "article",
    "book",
    "book-chapter",
    "simulator",
    "notes",
    "documentation",
    "course",
    "tool",
}


class LibraryLoader:
    def __init__(self, content_directory: Path, concept_parser: ConceptParser | None = None):
        self.content_directory = content_directory
        self.concept_parser = concept_parser or ConceptParser()
        self.problems: list[str] = []

    def load(self) -> LibraryIR:
        self.problems = []
        domains = self._each_yaml("domains", self._domain)
        subjects = self._each_yaml("subjects", self._subject)
        subjects_by_slug = {subject.slug: subject for subject in subjects}
        library = LibraryIR(
            domains=tuple(domains),
            subjects=tuple(subjects),
            concepts=tuple(self._concepts(subjects_by_slug)),
            sources=tuple(self._listed("sources", "sources", self._source)),
            resources=tuple(self._listed("resources", "resources", self._resource)),
            collections=tuple(self._collections(subjects_by_slug)),
        )
        if self.problems:
            raise ContentError(self.problems)
        return library

    # Walking folders ------------------------------------------------------

    def _label(self, path: Path) -> str:
        return path.relative_to(self.content_directory).as_posix()

    def _attempt(self, read: Callable, *args):
        try:
            return read(*args)
        except ContentError as error:
            self.problems.extend(error.problems)
            return None

    def _yaml_files(self, folder: Path) -> list[Path]:
        return sorted(folder.glob("*.yaml")) if folder.is_dir() else []

    def _each_yaml(self, folder_name: str, read: Callable) -> list:
        items = []
        for path in self._yaml_files(self.content_directory / folder_name):
            item = self._attempt(read, path, self._label(path))
            if item is not None:
                items.append(item)
        return items

    def _listed(self, folder_name: str, key: str, read: Callable) -> list:
        """Files holding a list of entries under one key (sources, resources)."""
        items = []
        for path in self._yaml_files(self.content_directory / folder_name):
            label = self._label(path)
            document = self._attempt(documents.read_yaml, path, label)
            if document is None:
                continue
            entries = document.get(key)
            if set(document) != {key} or not isinstance(entries, list):
                self.problems.append(f"{label}: expected a single '{key}:' list")
                continue
            for index, entry in enumerate(entries):
                item = self._attempt(read, entry, f"{label}: {key}[{index}]")
                if item is not None:
                    items.append(item)
        return items

    def _subject_folders(self, folder_name: str, subjects_by_slug: dict[str, SubjectIR]):
        root = self.content_directory / folder_name
        if not root.is_dir():
            return
        for folder in sorted(path for path in root.iterdir() if path.is_dir()):
            subject = subjects_by_slug.get(folder.name)
            if subject is None:
                self.problems.append(
                    f"{self._label(folder)}: no subject file subjects/{folder.name}.yaml"
                )
                continue
            yield folder, subject

    def _concepts(self, subjects_by_slug) -> list[ConceptIR]:
        concepts = []
        for subject_folder, subject in self._subject_folders("concepts", subjects_by_slug):
            for folder in sorted(path for path in subject_folder.iterdir() if path.is_dir()):
                concept = self._attempt(
                    self.concept_parser.parse, folder, subject, self._label(folder)
                )
                if concept is not None:
                    concepts.append(concept)
        return concepts

    def _collections(self, subjects_by_slug) -> list[CollectionIR]:
        collections = []
        for folder, subject in self._subject_folders("collections", subjects_by_slug):
            for path in self._yaml_files(folder):
                collection = self._attempt(self._collection, path, self._label(path), subject)
                if collection is not None:
                    collections.append(collection)
        return collections

    # Reading single entries ----------------------------------------------

    @staticmethod
    def _domain(path: Path, label: str) -> DomainIR:
        document = documents.read_yaml(path, label)
        documents.check_keys(document, label, {"title"}, {"id", "description", "position"})
        _check_file_identity(document.get("id"), path.stem, label)
        return DomainIR(
            id=path.stem,
            title=documents.text(document["title"], label, "title"),
            description=documents.text(document.get("description"), label, "description"),
            position=documents.position(document.get("position"), label),
            source_path=label,
        )

    @staticmethod
    def _subject(path: Path, label: str) -> SubjectIR:
        document = documents.read_yaml(path, label)
        documents.check_keys(
            document, label, {"id", "title", "domain"}, {"description", "position", "groups"}
        )
        if not documents.SLUG_PATTERN.match(path.stem):
            raise ContentError(f"{label}: file names use lowercase letters, digits and -")
        subject_id = str(document["id"])
        if not documents.SLUG_PATTERN.match(subject_id):
            raise ContentError(f"{label}: id uses lowercase letters, digits and -")
        groups = []
        for index, group in enumerate(document.get("groups") or []):
            group_label = f"{label}: groups[{index}]"
            documents.check_keys(group, group_label, {"title", "concepts"})
            groups.append(
                ConceptGroupIR(
                    title=documents.text(group["title"], group_label, "title"),
                    concept_ids=documents.string_list(group["concepts"], group_label, "concepts"),
                )
            )
        return SubjectIR(
            id=subject_id,
            slug=path.stem,
            title=documents.text(document["title"], label, "title"),
            domain_id=str(document["domain"]),
            description=documents.text(document.get("description"), label, "description"),
            position=documents.position(document.get("position"), label),
            groups=tuple(groups),
            source_path=label,
        )

    @staticmethod
    def _source(entry, label: str) -> SourceIR:
        documents.check_keys(
            entry, label, {"id", "title", "type"}, {"authors", "url", "access", "publisher", "year"}
        )
        label = f"{label} ({entry['id']})"
        kind = str(entry["type"])
        if kind not in SOURCE_KINDS:
            raise ContentError(f"{label}: type must be one of {', '.join(sorted(SOURCE_KINDS))}")
        access = documents.text(entry.get("access"), label, "access")
        if access and access not in SOURCE_ACCESS:
            raise ContentError(f"{label}: access must be one of {', '.join(sorted(SOURCE_ACCESS))}")
        url = documents.text(entry.get("url"), label, "url")
        if url and not documents.is_http_url(url):
            raise ContentError(f"{label}: url must start with https://")
        year = entry.get("year")
        if year is not None and (not isinstance(year, int) or isinstance(year, bool)):
            raise ContentError(f"{label}: year must be a number")
        return SourceIR(
            id=str(entry["id"]),
            title=documents.text(entry["title"], label, "title"),
            kind=kind,
            authors=documents.string_list(entry.get("authors"), label, "authors"),
            url=url,
            access=access,
            publisher=documents.text(entry.get("publisher"), label, "publisher"),
            year=year,
            source_path=label,
        )

    @staticmethod
    def _resource(entry, label: str) -> ResourceIR:
        documents.check_keys(
            entry, label, {"id", "type", "title", "url"}, {"description", "concepts", "subjects"}
        )
        label = f"{label} ({entry['id']})"
        kind = str(entry["type"])
        if kind not in RESOURCE_KINDS:
            raise ContentError(f"{label}: type must be one of {', '.join(sorted(RESOURCE_KINDS))}")
        url = documents.text(entry["url"], label, "url")
        if not documents.is_http_url(url):
            raise ContentError(f"{label}: url must start with https://")
        concept_ids = documents.string_list(entry.get("concepts"), label, "concepts")
        subject_ids = documents.string_list(entry.get("subjects"), label, "subjects")
        if not concept_ids and not subject_ids:
            raise ContentError(f"{label}: list the concepts or subjects it helps with")
        return ResourceIR(
            id=str(entry["id"]),
            kind=kind,
            title=documents.text(entry["title"], label, "title"),
            url=url,
            description=documents.text(entry.get("description"), label, "description"),
            concept_ids=concept_ids,
            subject_ids=subject_ids,
            source_path=label,
        )

    @staticmethod
    def _collection(path: Path, label: str, subject: SubjectIR) -> CollectionIR:
        document = documents.read_yaml(path, label)
        documents.check_keys(
            document,
            label,
            {"id", "title", "concepts"},
            {"subject", "description", "allow_duplicates"},
        )
        collection_id = str(document["id"])
        if collection_id != f"{subject.id}.{path.stem}":
            raise ContentError(f"{label}: id must be '{subject.id}.{path.stem}'")
        if document.get("subject", subject.id) != subject.id:
            raise ContentError(f"{label}: this folder belongs to subject {subject.id!r}")
        if not documents.SLUG_PATTERN.match(path.stem):
            raise ContentError(f"{label}: file names use lowercase letters, digits and -")
        return CollectionIR(
            id=collection_id,
            slug=path.stem,
            subject_id=subject.id,
            title=documents.text(document["title"], label, "title"),
            description=documents.text(document.get("description"), label, "description"),
            concept_ids=documents.string_list(document["concepts"], label, "concepts"),
            allow_duplicates=bool(document.get("allow_duplicates", False)),
            source_path=label,
        )


def _check_file_identity(declared_id, file_stem: str, label: str) -> None:
    if not documents.SLUG_PATTERN.match(file_stem):
        raise ContentError(f"{label}: file names use lowercase letters, digits and -")
    if declared_id is not None and declared_id != file_stem:
        raise ContentError(f"{label}: id must match the file name ({file_stem})")
