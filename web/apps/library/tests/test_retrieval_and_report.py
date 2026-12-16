import json
import tempfile
from io import StringIO
from pathlib import Path
from unittest import mock

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, override_settings

from apps.core.tests.content_fixtures import FakeDiagramRenderer, write_concept, write_everything
from apps.library.services.concept_parser import ConceptParser
from apps.library.services.content_report import ContentReporter
from apps.library.services.library_loader import LibraryLoader
from apps.library.services.library_validator import LibraryValidator
from apps.library.services.retrieval_records import RetrievalRecordBuilder


def concept_url(subject, concept):
    return f"/subjects/{subject.slug}/{concept.slug}/"


class ContentTestCase(SimpleTestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.root = write_everything(Path(temporary_directory.name))

    def load(self):
        parser = ConceptParser(diagram_renderer=FakeDiagramRenderer())
        return LibraryLoader(self.root, parser).load()


class RetrievalRecordTests(ContentTestCase):
    def records(self):
        return {
            record.id: record for record in RetrievalRecordBuilder(concept_url).build(self.load())
        }

    def test_one_record_per_block_with_exact_metadata(self):
        record = self.records()["os.deadlock#mutual-exclusion"]
        self.assertEqual(
            record.as_dict(),
            {
                "id": "os.deadlock#mutual-exclusion",
                "subject": "os",
                "concept": "os.deadlock",
                "concept_title": "Deadlock",
                "section": "Necessary conditions > Mutual exclusion",
                "type": "core",
                "aliases": ["process deadlock"],
                "requires": ["os.process"],
                "text": "A resource is held by one process at a time.",
                "url": "/subjects/operating-systems/deadlock/#mutual-exclusion",
                "source_ids": ["SRC_OS_002"],
                "content_hash": record.content_hash,
            },
        )
        self.assertEqual(len(record.content_hash), 64)

    def test_typed_blocks_and_diagram_semantics_become_records(self):
        records = self.records()
        self.assertEqual(records["os.deadlock#vs-starvation"].type, "confusion")
        self.assertEqual(records["os.process#summary"].type, "summary")
        diagram = records["os.deadlock#diagram-wait-for"]
        self.assertEqual(diagram.type, "diagram")
        self.assertEqual(diagram.text, "P1 waits for P2 and P2 waits for P1, a cycle.")

    def test_drafts_are_left_out(self):
        write_concept(self.root, "paging", "## Idea {#idea}\n\nText.\n", review={"status": "draft"})
        self.assertFalse(any(key.startswith("os.paging") for key in self.records()))

    def test_hashes_change_only_where_content_changed(self):
        before = {key: record.content_hash for key, record in self.records().items()}
        index = self.root / "concepts" / "operating-systems" / "process" / "index.md"
        index.write_text(index.read_text().replace("New, ready", "New, Ready"))
        after = {key: record.content_hash for key, record in self.records().items()}
        changed = [key for key in before if before[key] != after[key]]
        self.assertEqual(changed, ["os.process#states"])


class ContentReportTests(ContentTestCase):
    def test_report_counts_optional_content_without_failing(self):
        library = self.load()
        report = LibraryValidator().validate(library, {"os.process"})
        [subject] = ContentReporter().build(library, report.warnings)
        self.assertEqual(subject.concept_count, 3)
        self.assertEqual(subject.block_count, 11)
        self.assertEqual(subject.prerequisite_edge_count, 2)
        self.assertEqual(subject.source_count, 2)
        self.assertEqual(subject.resource_count, 2)
        self.assertEqual(subject.share(subject.with_example), "33%")
        self.assertEqual(subject.share(subject.with_diagram), "33%")
        self.assertEqual(subject.share(subject.with_code), "33%")


@mock.patch(
    "apps.content.services.content_pipeline.ConceptParser",
    lambda diagram_renderer=None: ConceptParser(diagram_renderer=FakeDiagramRenderer()),
)
class CommandTests(ContentTestCase):
    def run_command(self, *args):
        output = StringIO()
        with override_settings(CONTENT_DIR=self.root):
            call_command(*args, stdout=output, stderr=StringIO())
        return output.getvalue()

    def test_content_report_command(self):
        output = self.run_command("content_report")
        self.assertIn("Operating Systems", output)
        self.assertRegex(output, r"Concepts:\s+3")
        self.assertRegex(output, r"Concepts with examples:\s+33%")
        self.assertRegex(output, r"Dependency cycles:\s+0")
        self.assertIn("[no-diagram] os.process: no diagram", output)

    def test_content_report_stops_on_errors(self):
        write_concept(self.root, "process", "Text.\n", requires=["os.deadlock"])
        with self.assertRaisesMessage(CommandError, "prerequisites form a cycle"):
            self.run_command("content_report")

    def test_export_retrieval_records_writes_json_lines(self):
        output = self.run_command("export_retrieval_records")
        records = [json.loads(line) for line in output.splitlines()]
        self.assertIn("os.deadlock#mutual-exclusion", [record["id"] for record in records])
        self.assertTrue(all(record["url"].startswith("/subjects/") for record in records))
