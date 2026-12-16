"""
Content quality metrics per subject. Optional content (examples, diagrams,
code, resources) is measured here instead of being required by validation.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from apps.library.ir import ArtifactKind, BlockType, LibraryIR, ReviewStatus
from apps.library.services.library_validator import ContentWarning


@dataclass(frozen=True)
class SubjectReport:
    title: str
    concept_count: int
    status_counts: dict[str, int]
    block_count: int
    source_count: int
    resource_count: int
    prerequisite_edge_count: int
    related_edge_count: int
    collection_count: int
    with_example: int
    with_diagram: int
    with_code: int
    with_summary: int
    warnings: tuple[ContentWarning, ...]

    def share(self, count: int) -> str:
        published = self.status_counts.get(ReviewStatus.PUBLISHED, 0)
        return f"{round(100 * count / published)}%" if published else "n/a"


class ContentReporter:
    def build(
        self, library: LibraryIR, warnings: tuple[ContentWarning, ...]
    ) -> list[SubjectReport]:
        reports = []
        for subject in sorted(library.subjects, key=lambda item: (item.position, item.id)):
            concepts = [concept for concept in library.concepts if concept.subject_id == subject.id]
            published = [concept for concept in concepts if concept.is_published]
            concept_ids = {concept.id for concept in concepts}
            cited = {source_id for concept in concepts for source_id in concept.cited_source_ids}
            resources = [
                resource
                for resource in library.resources
                if subject.id in resource.subject_ids or concept_ids & set(resource.concept_ids)
            ]
            reports.append(
                SubjectReport(
                    title=subject.title,
                    concept_count=len(concepts),
                    status_counts=dict(Counter(concept.review.status for concept in concepts)),
                    block_count=sum(len(concept.blocks) for concept in published),
                    source_count=len(cited),
                    resource_count=len(resources),
                    prerequisite_edge_count=sum(len(concept.requires) for concept in concepts),
                    related_edge_count=sum(len(concept.related) for concept in concepts),
                    collection_count=sum(
                        1 for item in library.collections if item.subject_id == subject.id
                    ),
                    with_example=sum(c.has_block_type(BlockType.EXAMPLE) for c in published),
                    with_diagram=sum(c.has_artifact_kind(ArtifactKind.DIAGRAM) for c in published),
                    with_code=sum(c.has_artifact_kind(ArtifactKind.CODE) for c in published),
                    with_summary=sum(c.has_block_type(BlockType.SUMMARY) for c in published),
                    warnings=tuple(
                        warning for warning in warnings if warning.subject_id == subject.id
                    ),
                )
            )
        return reports
