import tempfile
from pathlib import Path

from django.test import TestCase

from apps.catalog.models import Course, OverlayConcept, Unit
from apps.content.services.content_pipeline import ContentPipeline
from apps.core.exceptions import ContentError
from apps.core.tests.content_fixtures import (
    FakeDiagramRenderer,
    write_concept,
    write_everything,
    write_overlay,
)
from apps.library.models import (
    Artifact,
    Collection,
    Concept,
    ConceptBlock,
    ConceptEdge,
    Resource,
    Source,
)


class ContentPipelineTests(TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.content_directory = write_everything(Path(temporary_directory.name))

    def sync(self):
        return ContentPipeline(
            self.content_directory, diagram_renderer=FakeDiagramRenderer()
        ).sync()

    def counts(self):
        return {
            model.__name__: model.objects.count()
            for model in (
                Course,
                Unit,
                Concept,
                ConceptBlock,
                ConceptEdge,
                Source,
                Resource,
                Artifact,
                Collection,
                OverlayConcept,
            )
        }

    def test_compiles_catalog_library_and_overlays(self):
        summary = self.sync()

        self.assertEqual(summary.library.concept_count, 3)
        self.assertEqual(summary.overlay_count, 1)
        deadlock = Concept.objects.get(id="os.deadlock")
        self.assertEqual(deadlock.subject.slug, "operating-systems")
        self.assertEqual(
            list(deadlock.blocks.values_list("id", flat=True))[:2],
            ["os.deadlock#summary", "os.deadlock#necessary-conditions"],
        )
        block = ConceptBlock.objects.get(id="os.deadlock#mutual-exclusion")
        self.assertEqual(block.heading_path, ["Necessary conditions", "Mutual exclusion"])
        self.assertEqual(len(block.content_hash), 64)
        self.assertEqual(
            sorted(deadlock.sources.values_list("id", flat=True)), ["SRC_OS_001", "SRC_OS_002"]
        )
        self.assertEqual(
            set(ConceptEdge.objects.values_list("from_concept", "to_concept", "kind")),
            {
                ("os.critical-section", "os.process", "requires"),
                ("os.deadlock", "os.process", "requires"),
                ("os.deadlock", "os.critical-section", "related"),
            },
        )
        self.assertEqual(
            list(Resource.objects.get(id="RES_SYNC_VIDEO").concepts.values_list("id", flat=True)),
            ["os.critical-section", "os.deadlock"],
        )
        unit_two = OverlayConcept.objects.filter(unit__number=2).values_list("concept", flat=True)
        self.assertEqual(list(unit_two), ["os.critical-section", "os.deadlock"])

    def test_prerequisites_come_first_on_the_subject(self):
        self.sync()
        ordered = list(Concept.objects.order_by("position").values_list("id", flat=True))
        self.assertEqual(ordered[0], "os.process")

    def test_drafts_are_validated_but_not_published(self):
        write_concept(self.content_directory, "paging", "Text.\n", review={"status": "draft"})
        self.sync()
        self.assertFalse(Concept.objects.filter(id="os.paging").exists())

    def test_running_twice_gives_the_same_result(self):
        self.sync()
        first = self.counts()
        self.sync()
        self.assertEqual(self.counts(), first)

    def test_one_invalid_file_leaves_the_database_unchanged(self):
        self.sync()
        before = self.counts()
        hashes = list(ConceptBlock.objects.values_list("content_hash", flat=True))
        write_concept(self.content_directory, "process", "Changed.\n", requires=["os.nothing"])

        with self.assertRaisesMessage(ContentError, "'os.nothing', which is not a concept"):
            self.sync()

        self.assertEqual(self.counts(), before)
        self.assertEqual(list(ConceptBlock.objects.values_list("content_hash", flat=True)), hashes)

    def test_overlay_error_leaves_the_database_unchanged(self):
        self.sync()
        before = self.counts()
        write_overlay(self.content_directory, units=[{"number": 1, "concepts": ["os.paging"]}])
        with self.assertRaisesMessage(ContentError, "'os.paging' is not a concept"):
            self.sync()
        self.assertEqual(self.counts(), before)

    def test_problems_from_every_part_are_reported_together(self):
        write_concept(self.content_directory, "process", "Text.\n", title=None)
        (self.content_directory / "catalog" / "upes" / "university.yaml").write_text("x: [")
        with self.assertRaises(ContentError) as caught:
            self.sync()
        self.assertEqual(len(caught.exception.problems), 2)
