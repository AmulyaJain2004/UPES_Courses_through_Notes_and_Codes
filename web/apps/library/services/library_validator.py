"""
Checks across the whole library, after every file has parsed.

Errors stop the sync: broken references, duplicate ids, prerequisite cycles,
published content pointing at unpublished content. Warnings never stop it; they
measure how complete the content is (see `manage.py content_report`).
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass

from apps.library.ir import ArtifactKind, BlockType, ConceptIR, LibraryIR

LARGE_BLOCK_WORDS = 600


@dataclass(frozen=True)
class ContentWarning:
    code: str
    subject_id: str
    message: str


@dataclass(frozen=True)
class ValidationReport:
    errors: tuple[str, ...]
    warnings: tuple[ContentWarning, ...]


class LibraryValidator:
    def validate(
        self, library: LibraryIR, curriculum_concept_ids: Iterable[str] = ()
    ) -> ValidationReport:
        self.library = library
        self.concepts = library.concepts_by_id()
        self.errors: list[str] = []
        self.warnings: list[ContentWarning] = []

        self._check_unique_ids()
        self._check_subjects()
        self._check_concept_references()
        self._check_cycles()
        self._check_sources()
        self._check_collections()
        self._check_resources()
        self._collect_warnings(set(curriculum_concept_ids))
        return ValidationReport(errors=tuple(self.errors), warnings=tuple(self.warnings))

    # Errors ---------------------------------------------------------------

    def _check_unique_ids(self) -> None:
        library = self.library
        for kind, items in [
            ("domain", [(item.id, item.source_path) for item in library.domains]),
            ("subject", [(item.id, item.source_path) for item in library.subjects]),
            ("concept", [(item.id, item.source_path) for item in library.concepts]),
            ("source", [(item.id, item.source_path) for item in library.sources]),
            ("resource", [(item.id, item.source_path) for item in library.resources]),
            ("collection", [(item.id, item.source_path) for item in library.collections]),
        ]:
            counts = Counter(item_id for item_id, _ in items)
            for item_id, source_path in items:
                if counts[item_id] > 1:
                    self.errors.append(f"{source_path}: {kind} id {item_id!r} is used twice")

    def _check_subjects(self) -> None:
        domain_ids = {domain.id for domain in self.library.domains}
        grouped: Counter[str] = Counter()
        for subject in self.library.subjects:
            if subject.domain_id not in domain_ids:
                self.errors.append(
                    f"{subject.source_path}: no domain {subject.domain_id!r} in domains/"
                )
            for group in subject.groups:
                for concept_id in group.concept_ids:
                    grouped[concept_id] += 1
                    concept = self.concepts.get(concept_id)
                    if concept is None or concept.subject_id != subject.id:
                        self.errors.append(
                            f"{subject.source_path}: group {group.title!r} lists "
                            f"{concept_id!r}, which is not a concept of this subject"
                        )
        for concept_id, count in grouped.items():
            if count > 1:
                self.errors.append(f"subjects: {concept_id!r} is in more than one group")

    def _check_concept_references(self) -> None:
        for concept in self.library.concepts:
            references = [
                *(("requires", target) for target in concept.requires),
                *(("related", target) for target in concept.related),
                *((("parent", concept.parent_id),) if concept.parent_id else ()),
            ]
            for field, target_id in references:
                target = self.concepts.get(target_id)
                if target_id == concept.id:
                    self.errors.append(f"{concept.source_path}: {field} lists the concept itself")
                elif target is None:
                    self.errors.append(
                        f"{concept.source_path}: {field} names {target_id!r}, "
                        "which is not a concept"
                    )
                elif concept.is_published and not target.is_published:
                    self.errors.append(
                        f"{concept.source_path}: {field} names {target_id!r}, "
                        "which is not published yet"
                    )
            for field in ("requires", "related", "aliases"):
                values = getattr(concept, field)
                if len(values) != len(set(values)):
                    self.errors.append(f"{concept.source_path}: {field} lists an item twice")

    def _check_cycles(self) -> None:
        requires = {
            concept.id: [target for target in concept.requires if target in self.concepts]
            for concept in self.library.concepts
        }
        cycle = find_cycle(requires)
        if cycle:
            self.errors.append(f"concepts: prerequisites form a cycle: {' -> '.join(cycle)}")
        parents = {
            concept.id: [concept.parent_id] if concept.parent_id in self.concepts else []
            for concept in self.library.concepts
        }
        cycle = find_cycle(parents)
        if cycle:
            self.errors.append(f"concepts: parents form a cycle: {' -> '.join(cycle)}")

    def _check_sources(self) -> None:
        source_ids = {source.id for source in self.library.sources}
        for concept in self.library.concepts:
            for source_id in sorted(set(concept.cited_source_ids) - source_ids):
                self.errors.append(
                    f"{concept.source_path}: source {source_id!r} is not defined in sources/"
                )

    def _check_collections(self) -> None:
        for collection in self.library.collections:
            if not collection.concept_ids:
                self.errors.append(f"{collection.source_path}: the collection lists no concepts")
            for concept_id in collection.concept_ids:
                concept = self.concepts.get(concept_id)
                if concept is None:
                    self.errors.append(f"{collection.source_path}: {concept_id!r} is not a concept")
                elif not concept.is_published:
                    self.errors.append(
                        f"{collection.source_path}: {concept_id!r} is not published yet"
                    )
            if not collection.allow_duplicates:
                repeated = [
                    concept_id
                    for concept_id, count in Counter(collection.concept_ids).items()
                    if count > 1
                ]
                for concept_id in repeated:
                    self.errors.append(
                        f"{collection.source_path}: {concept_id!r} is listed twice "
                        "(set allow_duplicates: true if that is intended)"
                    )

    def _check_resources(self) -> None:
        subject_ids = {subject.id for subject in self.library.subjects}
        for resource in self.library.resources:
            for concept_id in resource.concept_ids:
                if concept_id not in self.concepts:
                    self.errors.append(f"{resource.source_path}: {concept_id!r} is not a concept")
            for subject_id in resource.subject_ids:
                if subject_id not in subject_ids:
                    self.errors.append(f"{resource.source_path}: {subject_id!r} is not a subject")

    # Warnings -------------------------------------------------------------

    def _warn(self, code: str, concept: ConceptIR, message: str) -> None:
        self.warnings.append(
            ContentWarning(
                code=code, subject_id=concept.subject_id, message=f"{concept.id}: {message}"
            )
        )

    def _collect_warnings(self, curriculum_concept_ids: set[str]) -> None:
        resourced = {
            concept_id for resource in self.library.resources for concept_id in resource.concept_ids
        }
        resourced_subjects = {
            subject_id for resource in self.library.resources for subject_id in resource.subject_ids
        }
        required_by = {target for concept in self.library.concepts for target in concept.requires}
        related_to = {target for concept in self.library.concepts for target in concept.related}
        collected = {
            concept_id
            for collection in self.library.collections
            for concept_id in collection.concept_ids
        }
        for concept in self.library.published_concepts:
            if not concept.aliases:
                self._warn("no-aliases", concept, "no aliases")
            if not concept.has_block_type(BlockType.EXAMPLE):
                self._warn("no-example", concept, "no :::example")
            if not concept.has_artifact_kind(ArtifactKind.DIAGRAM):
                self._warn("no-diagram", concept, "no diagram")
            if concept.id not in resourced and concept.subject_id not in resourced_subjects:
                self._warn("no-resources", concept, "no resources")
            if not concept.has_block_type(BlockType.SUMMARY):
                self._warn("no-summary", concept, "no :::summary")
            for block in concept.blocks:
                if block.word_count > LARGE_BLOCK_WORDS:
                    self._warn(
                        "large-block",
                        concept,
                        f"#{block.anchor} has {block.word_count} words; consider splitting it",
                    )
                if not block.explicit_anchor:
                    self._warn(
                        "unstable-anchor",
                        concept,
                        f"#{block.anchor} comes from heading text; add {{#{block.anchor}}} "
                        "to keep links stable",
                    )
            for artifact in concept.artifacts:
                if artifact.kind == ArtifactKind.DIAGRAM and not artifact.semantics:
                    self._warn(
                        "diagram-without-semantics",
                        concept,
                        f"diagram {artifact.file_name} has no 'semantics' text for search",
                    )
            connected = (
                concept.requires
                or concept.related
                or concept.id in required_by
                or concept.id in related_to
                or concept.id in collected
                or concept.id in curriculum_concept_ids
            )
            if not connected:
                self._warn("isolated", concept, "no prerequisites, relations or collections")

        for resource in self.library.resources:
            for concept_id in resource.concept_ids:
                concept = self.concepts.get(concept_id)
                if concept is not None and not concept.is_published:
                    self._warn(
                        "unpublished-resource-target",
                        concept,
                        f"resource {resource.id} waits for this concept to be published",
                    )
        used_sources = {
            source_id for concept in self.library.concepts for source_id in concept.cited_source_ids
        }
        for source in self.library.sources:
            if source.id not in used_sources:
                self.warnings.append(
                    ContentWarning(
                        code="unused-source",
                        subject_id="",
                        message=f"{source.id}: no concept cites this source",
                    )
                )


def find_cycle(graph: dict[str, list[str]]) -> list[str] | None:
    """A cycle in a directed graph as [a, b, ..., a], or None."""
    unvisited, in_progress, done = 0, 1, 2
    state = dict.fromkeys(graph, unvisited)
    stack_path: list[str] = []

    def visit(node: str) -> list[str] | None:
        state[node] = in_progress
        stack_path.append(node)
        for target in graph.get(node, ()):
            if state.get(target, done) == in_progress:
                return [*stack_path[stack_path.index(target) :], target]
            if state.get(target) == unvisited:
                cycle = visit(target)
                if cycle:
                    return cycle
        stack_path.pop()
        state[node] = done
        return None

    for node in graph:
        if state[node] == unvisited:
            cycle = visit(node)
            if cycle:
                return cycle
    return None


def prerequisite_order(concepts: list[ConceptIR]) -> list[ConceptIR]:
    """
    Concepts with every prerequisite before the concepts that need it. Among
    concepts that are free to go next, the input order decides. Assumes no cycles.
    """
    by_id = {concept.id: concept for concept in concepts}
    remaining = {
        concept.id: {target for target in concept.requires if target in by_id}
        for concept in concepts
    }
    ordered: list[ConceptIR] = []
    while remaining:
        ready = next(
            concept.id
            for concept in concepts
            if concept.id in remaining and not remaining[concept.id]
        )
        ordered.append(by_id[ready])
        del remaining[ready]
        for needs in remaining.values():
            needs.discard(ready)
    return ordered
