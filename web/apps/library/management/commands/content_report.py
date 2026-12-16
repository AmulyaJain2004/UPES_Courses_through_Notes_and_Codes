from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.content.services.content_pipeline import ContentPipeline
from apps.core.exceptions import ContentError
from apps.library.ir import ReviewStatus
from apps.library.services.content_report import ContentReporter


class Command(BaseCommand):
    help = "Report content quality per subject. Reads content/ only; changes nothing."

    def add_arguments(self, parser):
        parser.add_argument(
            "--no-warnings", action="store_true", help="Print the metrics without each warning."
        )

    def handle(self, *args, **options):
        try:
            content = ContentPipeline(settings.CONTENT_DIR).load()
        except ContentError as error:
            # Broken references and cycles are errors; report them and stop.
            raise CommandError(f"{len(error.problems)} problem(s) in content/:\n{error}") from error

        reports = ContentReporter().build(content.library, content.warnings)
        if not reports:
            self.stdout.write("No subjects yet.")
        for report in reports:
            counts = report.status_counts
            rows = [
                ("Concepts", report.concept_count),
                ("Published", counts.get(ReviewStatus.PUBLISHED, 0)),
                ("In review", counts.get(ReviewStatus.IN_REVIEW, 0)),
                ("Draft", counts.get(ReviewStatus.DRAFT, 0)),
                ("Blocks", report.block_count),
                ("Sources cited", report.source_count),
                ("Resources", report.resource_count),
                ("Prerequisite edges", report.prerequisite_edge_count),
                ("Related edges", report.related_edge_count),
                ("Collections", report.collection_count),
                ("Concepts with summary", report.share(report.with_summary)),
                ("Concepts with examples", report.share(report.with_example)),
                ("Concepts with diagrams", report.share(report.with_diagram)),
                ("Concepts with code", report.share(report.with_code)),
                ("Broken references", 0),
                ("Dependency cycles", 0),
                ("Warnings", len(report.warnings)),
            ]
            self.stdout.write(self.style.MIGRATE_HEADING(report.title))
            for label, value in rows:
                self.stdout.write(f"  {label + ':':<26}{value:>6}")
            if not options["no_warnings"]:
                for warning in report.warnings:
                    self.stdout.write(f"  - [{warning.code}] {warning.message}")
            self.stdout.write("")

        other_warnings = [warning for warning in content.warnings if not warning.subject_id]
        if other_warnings and not options["no_warnings"]:
            self.stdout.write(self.style.MIGRATE_HEADING("Other"))
            for warning in other_warnings:
                self.stdout.write(f"  - [{warning.code}] {warning.message}")
