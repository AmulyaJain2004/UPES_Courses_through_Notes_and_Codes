from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError

from apps.content.services.static_site_builder import StaticSiteBuilder, StaticSiteBuildError


class Command(BaseCommand):
    help = (
        "Render every public page to HTML files for static hosting. Runs migrate, "
        "sync_content and collectstatic first. Use config.settings.build."
    )

    def add_arguments(self, parser):
        parser.add_argument("--output", type=Path, required=True, help="Folder to write to.")

    def handle(self, *args, **options):
        call_command("migrate", interactive=False, verbosity=0)
        call_command("sync_content", stdout=self.stdout)
        call_command("collectstatic", interactive=False, clear=True, verbosity=0)
        builder = StaticSiteBuilder(options["output"].resolve(), settings.PUBLIC_SITE_URL)
        try:
            summary = builder.build()
        except StaticSiteBuildError as error:
            raise CommandError(str(error)) from error
        self.stdout.write(
            self.style.SUCCESS(f"Wrote {summary.page_count} pages to {summary.output_directory}")
        )
