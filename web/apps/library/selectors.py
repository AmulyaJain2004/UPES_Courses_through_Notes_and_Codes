"""
Read-only library queries for views. Each function makes a fixed, small number
of queries however large the library grows; tests pin those numbers.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from django.db.models import Prefetch, Q

from apps.library.ir import EdgeKind
from apps.library.models import (
    Artifact,
    Collection,
    CollectionConcept,
    Concept,
    ConceptBlock,
    ConceptEdge,
    Domain,
    Resource,
    Source,
    Subject,
)

UNGROUPED_TITLE = "Other concepts"


@dataclass(frozen=True)
class ConceptGroup:
    title: str
    concepts: list[Concept]


@dataclass(frozen=True)
class SubjectMap:
    subject: Subject
    groups: list[ConceptGroup]
    collections: list[Collection]
    resources: list[Resource]

    @property
    def concept_count(self) -> int:
        return sum(len(group.concepts) for group in self.groups)


@dataclass(frozen=True)
class PageSection:
    """A block followed by the artifacts placed after it."""

    block: ConceptBlock
    artifacts: list[Artifact] = field(default_factory=list)


@dataclass(frozen=True)
class ConceptPage:
    concept: Concept
    sections: list[PageSection]
    trailing_artifacts: list[Artifact]
    requires: list[Concept]
    related: list[Concept]
    resources: list[Resource]
    sources: list[Source]

    @property
    def contents(self) -> list[ConceptBlock]:
        return [section.block for section in self.sections if section.block.toc_level]


def assemble_sections(
    blocks: list[ConceptBlock], artifacts: list[Artifact]
) -> tuple[list[PageSection], list[Artifact]]:
    """Blocks in order, each with the artifacts placed after it; then the rest."""
    placed: dict[str, list[Artifact]] = {}
    for artifact in artifacts:
        if artifact.after_anchor:
            placed.setdefault(artifact.after_anchor, []).append(artifact)
    sections = [
        PageSection(block=block, artifacts=placed.get(block.anchor, [])) for block in blocks
    ]
    return sections, [artifact for artifact in artifacts if not artifact.after_anchor]


def domains_with_subjects() -> list[Domain]:
    return list(Domain.objects.prefetch_related("subjects"))


def subject_map(subject_slug: str) -> SubjectMap | None:
    """A subject's concepts in its authored groups, each group in prerequisite order."""
    subject = Subject.objects.select_related("domain").filter(slug=subject_slug).first()
    if subject is None:
        return None
    concepts = list(subject.concepts.all())
    for concept in concepts:
        concept.subject = subject
    by_id = {concept.id: concept for concept in concepts}
    groups = []
    grouped_ids: set[str] = set()
    for group in subject.groups:
        members = [by_id[concept_id] for concept_id in group["concept_ids"] if concept_id in by_id]
        grouped_ids.update(concept.id for concept in members)
        if members:
            groups.append(ConceptGroup(title=group["title"], concepts=members))
    ungrouped = [concept for concept in concepts if concept.id not in grouped_ids]
    if ungrouped:
        groups.append(ConceptGroup(title=UNGROUPED_TITLE if groups else "", concepts=ungrouped))
    collections = list(subject.collections.all())
    for collection in collections:
        collection.subject = subject
    return SubjectMap(
        subject=subject,
        groups=groups,
        collections=collections,
        resources=list(subject.resources.all()),
    )


def concept_page(subject_slug: str, concept_slug: str) -> ConceptPage | None:
    concept = (
        Concept.objects.select_related("subject", "parent__subject")
        .filter(subject__slug=subject_slug, slug=concept_slug)
        .first()
    )
    if concept is None:
        return None
    artifacts = list(concept.artifacts.all())
    for artifact in artifacts:
        artifact.concept = concept
    sections, trailing_artifacts = assemble_sections(list(concept.blocks.all()), artifacts)

    edges = list(
        ConceptEdge.objects.filter(
            Q(from_concept=concept) | Q(to_concept=concept, kind=EdgeKind.RELATED)
        ).select_related("from_concept__subject", "to_concept__subject")
    )
    requires = [
        edge.to_concept
        for edge in edges
        if edge.from_concept_id == concept.id and edge.kind == EdgeKind.REQUIRES
    ]
    related: dict[str, Concept] = {}
    for edge in edges:
        if edge.kind != EdgeKind.RELATED:
            continue
        other = edge.to_concept if edge.from_concept_id == concept.id else edge.from_concept
        related.setdefault(other.id, other)

    # A concept also shows the resources of its parent concept.
    resource_concept_ids = [concept.id, *([concept.parent_id] if concept.parent_id else [])]
    resources = list(Resource.objects.filter(concepts__in=resource_concept_ids).distinct())
    return ConceptPage(
        concept=concept,
        sections=sections,
        trailing_artifacts=trailing_artifacts,
        requires=requires,
        related=list(related.values()),
        resources=resources,
        sources=list(concept.sources.all()),
    )


def collection_with_concepts(subject_slug: str, collection_slug: str):
    collection = (
        Collection.objects.select_related("subject")
        .filter(subject__slug=subject_slug, slug=collection_slug)
        .prefetch_related(
            Prefetch(
                "entries",
                queryset=CollectionConcept.objects.select_related("concept__subject"),
            )
        )
        .first()
    )
    return collection


def diagram(subject_slug: str, concept_slug: str, diagram_name: str) -> Artifact | None:
    return Artifact.objects.filter(
        kind="diagram",
        name=diagram_name,
        concept__slug=concept_slug,
        concept__subject__slug=subject_slug,
    ).first()


def all_diagrams() -> list[Artifact]:
    return list(Artifact.objects.filter(kind="diagram").select_related("concept__subject"))


def printable_concepts(concept_ids: list[str]) -> dict[str, tuple[list, list]]:
    """Each concept's page sections and trailing artifacts, for pages that print several."""
    concepts = (
        Concept.objects.filter(id__in=concept_ids)
        .select_related("subject")
        .prefetch_related("blocks", "artifacts")
    )
    printable = {}
    for concept in concepts:
        artifacts = list(concept.artifacts.all())
        for artifact in artifacts:
            artifact.concept = concept
        printable[concept.id] = assemble_sections(list(concept.blocks.all()), artifacts)
    return printable
