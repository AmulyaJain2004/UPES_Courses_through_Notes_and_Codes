"""
The knowledge intermediate representation (IR).

Loaders turn `content/` YAML and Markdown into these frozen objects; every later
step (validation, the database, search, the content report, retrieval records)
reads the IR and never parses Markdown again.

    Markdown/YAML -> parse -> IR -> validate -> database / static pages / retrieval
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass
from enum import StrEnum


class ReviewStatus(StrEnum):
    DRAFT = "draft"
    IN_REVIEW = "in-review"
    PUBLISHED = "published"


class BlockType(StrEnum):
    CORE = "core"
    SUMMARY = "summary"
    EXAMPLE = "example"
    INTUITION = "intuition"
    CONFUSION = "confusion"
    WARNING = "warning"


class ArtifactKind(StrEnum):
    CODE = "code"
    DIAGRAM = "diagram"


class EdgeKind(StrEnum):
    REQUIRES = "requires"
    RELATED = "related"


@dataclass(frozen=True)
class Review:
    status: ReviewStatus
    reviewed_by: str = ""
    reviewed_on: datetime.date | None = None


@dataclass(frozen=True)
class DomainIR:
    id: str
    title: str
    description: str
    position: int
    source_path: str


@dataclass(frozen=True)
class ConceptGroupIR:
    """A titled group of concepts on a subject page."""

    title: str
    concept_ids: tuple[str, ...]


@dataclass(frozen=True)
class SubjectIR:
    id: str
    slug: str
    title: str
    domain_id: str
    description: str
    position: int
    groups: tuple[ConceptGroupIR, ...]
    source_path: str


@dataclass(frozen=True)
class SourceIR:
    """Material used to write or check content. Citation metadata only."""

    id: str
    title: str
    kind: str
    authors: tuple[str, ...]
    url: str
    access: str
    publisher: str
    year: int | None
    source_path: str


@dataclass(frozen=True)
class ResourceIR:
    """An external link recommended to students; not provenance."""

    id: str
    kind: str
    title: str
    url: str
    description: str
    concept_ids: tuple[str, ...]
    subject_ids: tuple[str, ...]
    source_path: str


@dataclass(frozen=True)
class BlockIR:
    """One semantic block of a concept, the unit of linking and retrieval."""

    id: str
    concept_id: str
    anchor: str
    block_type: BlockType
    heading: str
    heading_path: tuple[str, ...]
    plain_text: str
    html: str
    source_ids: tuple[str, ...]
    content_hash: str
    position: int
    explicit_anchor: bool
    # 2 or 3 when the block's heading belongs in the page's contents, else 0.
    toc_level: int = 0

    @property
    def word_count(self) -> int:
        return len(self.plain_text.split())

    @property
    def section(self) -> str:
        return " > ".join(self.heading_path)


@dataclass(frozen=True)
class ArtifactIR:
    id: str
    concept_id: str
    kind: ArtifactKind
    file_name: str
    title: str
    caption: str
    alt: str
    semantics: str
    language: str
    after_anchor: str
    source_text: str
    # Highlighted HTML for code, SVG markup for diagrams.
    rendered: str
    position: int

    @property
    def name(self) -> str:
        """The file name without its extension, used in diagram URLs."""
        return self.file_name.rsplit(".", 1)[0]


@dataclass(frozen=True)
class ConceptIR:
    id: str
    slug: str
    subject_id: str
    title: str
    aliases: tuple[str, ...]
    requires: tuple[str, ...]
    related: tuple[str, ...]
    parent_id: str
    source_ids: tuple[str, ...]
    review: Review
    blocks: tuple[BlockIR, ...]
    artifacts: tuple[ArtifactIR, ...]
    source_path: str

    @property
    def is_published(self) -> bool:
        return self.review.status == ReviewStatus.PUBLISHED

    @property
    def summary(self) -> str:
        for block in self.blocks:
            if block.block_type == BlockType.SUMMARY:
                return " ".join(block.plain_text.split())
        return ""

    def has_block_type(self, block_type: BlockType) -> bool:
        return any(block.block_type == block_type for block in self.blocks)

    def has_artifact_kind(self, kind: ArtifactKind) -> bool:
        return any(artifact.kind == kind for artifact in self.artifacts)

    @property
    def cited_source_ids(self) -> tuple[str, ...]:
        """Concept-level sources, then any extra ones cited by single blocks."""
        cited = dict.fromkeys(self.source_ids)
        for block in self.blocks:
            cited.update(dict.fromkeys(block.source_ids))
        return tuple(cited)

    def anchors(self) -> set[str]:
        return {block.anchor for block in self.blocks}


@dataclass(frozen=True)
class CollectionIR:
    """An ordered route through concepts. Holds ids only, never prose."""

    id: str
    slug: str
    subject_id: str
    title: str
    description: str
    concept_ids: tuple[str, ...]
    allow_duplicates: bool
    source_path: str


@dataclass(frozen=True)
class LibraryIR:
    domains: tuple[DomainIR, ...] = ()
    subjects: tuple[SubjectIR, ...] = ()
    concepts: tuple[ConceptIR, ...] = ()
    sources: tuple[SourceIR, ...] = ()
    resources: tuple[ResourceIR, ...] = ()
    collections: tuple[CollectionIR, ...] = ()

    @property
    def published_concepts(self) -> tuple[ConceptIR, ...]:
        return tuple(concept for concept in self.concepts if concept.is_published)

    def concepts_by_id(self) -> dict[str, ConceptIR]:
        return {concept.id: concept for concept in self.concepts}

    def subjects_by_id(self) -> dict[str, SubjectIR]:
        return {subject.id: subject for subject in self.subjects}
