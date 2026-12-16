from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.catalog.exceptions import CatalogError
from apps.content.services.content_pipeline import ContentPipeline
from apps.notes.exceptions import NoteError


class Command(BaseCommand):
    help = "Load content/ (catalog YAML and note Markdown) into the database."

    def handle(self, *args, **options):
        try:
            summary = ContentPipeline(settings.CONTENT_DIR).sync()
        except (CatalogError, NoteError) as error:
            raise CommandError(str(error)) from error
        self.stdout.write(
            self.style.SUCCESS(
                f"Synced {summary.catalog.programme_count} programmes, "
                f"{summary.catalog.course_count} courses, "
                f"{summary.catalog.unit_count} units, "
                f"{summary.catalog.specialization_count} specializations, "
                f"{summary.note_count} notes."
            )
        )
