"""
The content compiler: `content/` files in, database rows out.

    load()   read every file into IR and validate it all; touches no database
    sync()   load(), then replace every content table in one transaction

If any file is invalid, load() raises ContentError listing every problem and
the database is left exactly as it was.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from django.core.cache import cache
from django.db import transaction

from apps.catalog.services.catalog_loader import CatalogData, CatalogLoader
from apps.catalog.services.catalog_sync import CatalogSynchronizer, CatalogSyncSummary
from apps.catalog.services.overlays import (
    OverlayIR,
    OverlayLoader,
    OverlaySynchronizer,
    OverlayValidator,
)
from apps.core.exceptions import ContentError
from apps.library.ir import LibraryIR
from apps.library.services.concept_parser import ConceptParser
from apps.library.services.diagram_renderer import DiagramRenderer
from apps.library.services.library_loader import LibraryLoader
from apps.library.services.library_sync import LibrarySynchronizer, LibrarySyncSummary
from apps.library.services.library_validator import ContentWarning, LibraryValidator

CATALOG_DIRECTORY_NAME = "catalog"


@dataclass(frozen=True)
class LoadedContent:
    catalog: CatalogData
    library: LibraryIR
    overlays: tuple[OverlayIR, ...]
    warnings: tuple[ContentWarning, ...]


@dataclass(frozen=True)
class ContentSyncSummary:
    catalog: CatalogSyncSummary
    library: LibrarySyncSummary
    overlay_count: int
    warning_count: int


class ContentPipeline:
    def __init__(self, content_directory: Path, diagram_renderer: DiagramRenderer | None = None):
        self.catalog_loader = CatalogLoader(content_directory / CATALOG_DIRECTORY_NAME)
        self.library_loader = LibraryLoader(
            content_directory, ConceptParser(diagram_renderer=diagram_renderer)
        )
        self.overlay_loader = OverlayLoader(content_directory)

    def load(self) -> LoadedContent:
        problems: list[str] = []
        catalog = self._collect(self.catalog_loader.load, problems)
        library = self._collect(self.library_loader.load, problems)
        overlays = self._collect(self.overlay_loader.load, problems)
        if problems:
            raise ContentError(problems)

        problems.extend(OverlayValidator().validate(overlays, catalog, library))
        curriculum_concept_ids = {
            concept_id for overlay in overlays for concept_id in overlay.concept_ids
        }
        report = LibraryValidator().validate(library, curriculum_concept_ids)
        problems.extend(report.errors)
        if problems:
            raise ContentError(problems)
        return LoadedContent(
            catalog=catalog, library=library, overlays=overlays, warnings=report.warnings
        )

    def sync(self) -> ContentSyncSummary:
        # Read and validate every file before touching the database.
        content = self.load()
        with transaction.atomic():
            catalog_summary = CatalogSynchronizer().sync(content.catalog)
            library_summary = LibrarySynchronizer().sync(content.library)
            overlay_count = OverlaySynchronizer().sync(content.overlays)
        cache.clear()
        return ContentSyncSummary(
            catalog=catalog_summary,
            library=library_summary,
            overlay_count=overlay_count,
            warning_count=len(content.warnings),
        )

    @staticmethod
    def _collect(load, problems: list[str]):
        try:
            return load()
        except ContentError as error:
            problems.extend(error.problems)
            return None
