"""
Retrieval-ready records derived from the knowledge IR, with no AI involved.

One record per published semantic block that has text, plus one per diagram
with a `semantics` description. A future search or embedding index ingests these
directly instead of chunking documents: ids are stable, metadata is exact, and
`content_hash` says when a record needs re-embedding (hash changed, or the
embedding model changed).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import asdict, dataclass

from apps.library.ir import ArtifactKind, ConceptIR, LibraryIR, SubjectIR
from apps.library.services.content_hash import content_hash

DIAGRAM_RECORD_TYPE = "diagram"


@dataclass(frozen=True)
class RetrievalRecord:
    id: str
    subject: str
    concept: str
    concept_title: str
    section: str
    type: str
    aliases: tuple[str, ...]
    requires: tuple[str, ...]
    text: str
    url: str
    source_ids: tuple[str, ...]
    content_hash: str

    def as_dict(self) -> dict:
        record = asdict(self)
        for key in ("aliases", "requires", "source_ids"):
            record[key] = list(record[key])
        return record


class RetrievalRecordBuilder:
    def __init__(self, concept_url: Callable[[SubjectIR, ConceptIR], str]):
        self.concept_url = concept_url

    def build(self, library: LibraryIR) -> list[RetrievalRecord]:
        subjects = library.subjects_by_id()
        records = []
        for concept in library.published_concepts:
            url = self.concept_url(subjects[concept.subject_id], concept)
            for block in concept.blocks:
                text = " ".join(block.plain_text.split())
                if not text:
                    continue
                records.append(
                    RetrievalRecord(
                        id=block.id,
                        subject=concept.subject_id,
                        concept=concept.id,
                        concept_title=concept.title,
                        section=block.section or concept.title,
                        type=str(block.block_type),
                        aliases=concept.aliases,
                        requires=concept.requires,
                        text=text,
                        url=f"{url}#{block.anchor}",
                        source_ids=block.source_ids,
                        content_hash=block.content_hash,
                    )
                )
            for artifact in concept.artifacts:
                if artifact.kind != ArtifactKind.DIAGRAM or not artifact.semantics:
                    continue
                heading_path = (f"Diagram: {artifact.title}",)
                records.append(
                    RetrievalRecord(
                        id=f"{concept.id}#diagram-{artifact.name}",
                        subject=concept.subject_id,
                        concept=concept.id,
                        concept_title=concept.title,
                        section=heading_path[0],
                        type=DIAGRAM_RECORD_TYPE,
                        aliases=concept.aliases,
                        requires=concept.requires,
                        text=artifact.semantics,
                        url=f"{url}#diagram-{artifact.name}",
                        source_ids=concept.source_ids,
                        content_hash=content_hash(
                            concept_id=concept.id,
                            heading_path=heading_path,
                            block_type=DIAGRAM_RECORD_TYPE,
                            source_ids=concept.source_ids,
                            text=artifact.semantics,
                        ),
                    )
                )
        return records
