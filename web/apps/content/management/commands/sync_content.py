from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.content.services.content_pipeline import ContentPipeline
from apps.core.exceptions import ContentError


class Command(BaseCommand):
    help = "Compile content/ (catalog, library, overlays) into the database, all or nothing."

    def handle(self, *args, **options):
        try:
            summary = ContentPipeline(settings.CONTENT_DIR).sync()
        except ContentError as error:
            raise CommandError(
                f"{len(error.problems)} problem(s) in content/, nothing changed:\n{error}"
            ) from error
        catalog, library = summary.catalog, summary.library
        self.stdout.write(
            self.style.SUCCESS(
                f"Synced {catalog.university_count} universities, "
                f"{catalog.programme_count} programmes, {catalog.course_count} courses, "
                f"{catalog.unit_count} units; {library.subject_count} subjects, "
                f"{library.concept_count} concepts, {library.block_count} blocks, "
                f"{library.source_count} sources, {library.resource_count} resources, "
                f"{library.collection_count} collections; {summary.overlay_count} overlays."
            )
        )
        if summary.warning_count:
            self.stdout.write(
                f"{summary.warning_count} content warning(s); "
                "run `manage.py content_report` for details."
            )
