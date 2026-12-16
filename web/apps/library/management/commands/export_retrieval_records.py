import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.urls import reverse

from apps.content.services.content_pipeline import ContentPipeline
from apps.core.exceptions import ContentError
from apps.library.services.retrieval_records import RetrievalRecordBuilder


def concept_url(subject, concept) -> str:
    return reverse(
        "library:concept", kwargs={"subject_slug": subject.slug, "concept_slug": concept.slug}
    )


class Command(BaseCommand):
    help = (
        "Write retrieval-ready records (one JSON object per line) for every published "
        "semantic block, straight from content/. For inspecting and future indexing; "
        "nothing is published."
    )

    def add_arguments(self, parser):
        parser.add_argument("--output", type=Path, help="File to write; default is stdout.")

    def handle(self, *args, **options):
        try:
            content = ContentPipeline(settings.CONTENT_DIR).load()
        except ContentError as error:
            raise CommandError(f"{len(error.problems)} problem(s) in content/:\n{error}") from error
        records = RetrievalRecordBuilder(concept_url).build(content.library)
        lines = "".join(
            json.dumps(record.as_dict(), ensure_ascii=False) + "\n" for record in records
        )
        if options["output"]:
            options["output"].write_text(lines, encoding="utf-8")
            self.stderr.write(f"Wrote {len(records)} records to {options['output']}")
        else:
            self.stdout.write(lines, ending="")
