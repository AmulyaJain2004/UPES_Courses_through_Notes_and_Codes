"""
Loads `content/` (catalog YAML and note Markdown) into the database in one
transaction: if any file is invalid, nothing changes.
"""

from dataclasses import dataclass
from pathlib import Path

from django.core.cache import cache
from django.db import transaction

from apps.catalog.services.catalog_loader import CatalogLoader
from apps.catalog.services.catalog_sync import CatalogSynchronizer, CatalogSyncSummary
from apps.notes.services.note_loader import NoteLoader
from apps.notes.services.note_sync import NoteSynchronizer

CATALOG_DIRECTORY_NAME = "catalog"
NOTES_DIRECTORY_NAME = "notes"


@dataclass(frozen=True)
class ContentSyncSummary:
    catalog: CatalogSyncSummary
    note_count: int


class ContentPipeline:
    def __init__(self, content_directory: Path):
        self.catalog_loader = CatalogLoader(content_directory / CATALOG_DIRECTORY_NAME)
        self.note_loader = NoteLoader(content_directory / NOTES_DIRECTORY_NAME)

    def sync(self) -> ContentSyncSummary:
        # Read and validate every file before touching the database.
        catalog = self.catalog_loader.load()
        note_files = self.note_loader.load()
        with transaction.atomic():
            catalog_summary = CatalogSynchronizer().sync(catalog)
            note_count = NoteSynchronizer().sync(note_files)
        cache.clear()
        return ContentSyncSummary(catalog=catalog_summary, note_count=note_count)
