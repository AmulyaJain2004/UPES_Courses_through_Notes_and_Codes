"""Replacing the library tables with a validated LibraryIR. Call inside a transaction."""

from __future__ import annotations

from dataclasses import dataclass

from apps.library.ir import EdgeKind, LibraryIR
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
from apps.library.services.library_validator import prerequisite_order


@dataclass(frozen=True)
class LibrarySyncSummary:
    subject_count: int
    concept_count: int
    block_count: int
    source_count: int
    resource_count: int
    collection_count: int


class LibrarySynchronizer:
    """Full replace: the content files are the source of truth, so no diffing."""

    def sync(self, library: LibraryIR) -> LibrarySyncSummary:
        for model in (Collection, Resource, Concept, Source, Subject, Domain):
            model.objects.all().delete()

        Domain.objects.bulk_create(
            Domain(
                id=domain.id,
                title=domain.title,
                description=domain.description,
                position=domain.position,
            )
            for domain in library.domains
        )
        Subject.objects.bulk_create(
            Subject(
                id=subject.id,
                slug=subject.slug,
                domain_id=subject.domain_id,
                title=subject.title,
                description=subject.description,
                position=subject.position,
                groups=[
                    {"title": group.title, "concept_ids": list(group.concept_ids)}
                    for group in subject.groups
                ],
            )
            for subject in library.subjects
        )
        Source.objects.bulk_create(
            Source(
                id=source.id,
                title=source.title,
                kind=source.kind,
                authors=list(source.authors),
                url=source.url,
                access=source.access,
                publisher=source.publisher,
                year=source.year,
            )
            for source in library.sources
        )

        concepts = list(library.published_concepts)
        published_ids = {concept.id for concept in concepts}
        self._create_concepts(concepts, {subject.id: subject.title for subject in library.subjects})
        blocks = ConceptBlock.objects.bulk_create(
            ConceptBlock(
                id=block.id,
                concept_id=concept.id,
                anchor=block.anchor,
                block_type=block.block_type,
                heading=block.heading,
                heading_path=list(block.heading_path),
                plain_text=block.plain_text,
                html=block.html,
                source_ids=list(block.source_ids),
                content_hash=block.content_hash,
                position=block.position,
                toc_level=block.toc_level,
            )
            for concept in concepts
            for block in concept.blocks
        )
        ConceptEdge.objects.bulk_create(
            ConceptEdge(from_concept_id=concept.id, to_concept_id=target, kind=kind, position=index)
            for concept in concepts
            for kind, targets in (
                (EdgeKind.REQUIRES, concept.requires),
                (EdgeKind.RELATED, concept.related),
            )
            for index, target in enumerate(targets)
        )
        Artifact.objects.bulk_create(
            Artifact(
                id=artifact.id,
                concept_id=concept.id,
                kind=artifact.kind,
                file_name=artifact.file_name,
                name=artifact.name,
                title=artifact.title,
                caption=artifact.caption,
                alt=artifact.alt,
                semantics=artifact.semantics,
                language=artifact.language,
                after_anchor=artifact.after_anchor,
                source_text=artifact.source_text,
                rendered=artifact.rendered,
                position=artifact.position,
            )
            for concept in concepts
            for artifact in concept.artifacts
        )
        self._create_resources(library, published_ids)
        self._create_collections(library)
        return LibrarySyncSummary(
            subject_count=len(library.subjects),
            concept_count=len(concepts),
            block_count=len(blocks),
            source_count=len(library.sources),
            resource_count=len(library.resources),
            collection_count=len(library.collections),
        )

    @staticmethod
    def _create_concepts(concepts, subject_titles: dict[str, str]) -> None:
        positions = {}
        for subject_id in {concept.subject_id for concept in concepts}:
            in_subject = [concept for concept in concepts if concept.subject_id == subject_id]
            for position, concept in enumerate(prerequisite_order(in_subject)):
                positions[concept.id] = position
        Concept.objects.bulk_create(
            Concept(
                id=concept.id,
                subject_id=concept.subject_id,
                slug=concept.slug,
                title=concept.title,
                aliases=list(concept.aliases),
                summary=concept.summary,
                search_terms=" ".join(
                    [concept.title, *concept.aliases, subject_titles[concept.subject_id]]
                ),
                parent_id=concept.parent_id or None,
                reviewed_by=concept.review.reviewed_by,
                reviewed_on=concept.review.reviewed_on,
                source_path=concept.source_path,
                position=positions[concept.id],
            )
            for concept in concepts
        )
        concept_sources = Concept.sources.through
        concept_sources.objects.bulk_create(
            concept_sources(concept_id=concept.id, source_id=source_id)
            for concept in concepts
            for source_id in concept.cited_source_ids
        )

    @staticmethod
    def _create_resources(library: LibraryIR, published_ids: set[str]) -> None:
        Resource.objects.bulk_create(
            Resource(
                id=resource.id,
                kind=resource.kind,
                title=resource.title,
                url=resource.url,
                description=resource.description,
            )
            for resource in library.resources
        )
        resource_concepts = Resource.concepts.through
        resource_concepts.objects.bulk_create(
            resource_concepts(resource_id=resource.id, concept_id=concept_id)
            for resource in library.resources
            for concept_id in resource.concept_ids
            # A resource can wait for a draft concept; it shows once that is published.
            if concept_id in published_ids
        )
        resource_subjects = Resource.subjects.through
        resource_subjects.objects.bulk_create(
            resource_subjects(resource_id=resource.id, subject_id=subject_id)
            for resource in library.resources
            for subject_id in resource.subject_ids
        )

    @staticmethod
    def _create_collections(library: LibraryIR) -> None:
        Collection.objects.bulk_create(
            Collection(
                id=collection.id,
                subject_id=collection.subject_id,
                slug=collection.slug,
                title=collection.title,
                description=collection.description,
            )
            for collection in library.collections
        )
        CollectionConcept.objects.bulk_create(
            CollectionConcept(collection_id=collection.id, concept_id=concept_id, position=index)
            for collection in library.collections
            for index, concept_id in enumerate(collection.concept_ids)
        )
