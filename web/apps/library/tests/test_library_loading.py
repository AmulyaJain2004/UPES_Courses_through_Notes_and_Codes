"""Loading and validating the library: every hard rule of content/README.md."""

import tempfile
from pathlib import Path

from django.test import SimpleTestCase

from apps.core.exceptions import ContentError
from apps.core.tests.content_fixtures import (
    PROCESS_BODY,
    FakeDiagramRenderer,
    write_concept,
    write_library,
    write_yaml,
)
from apps.library.ir import ArtifactKind, BlockType, ReviewStatus
from apps.library.services.concept_parser import ConceptParser
from apps.library.services.library_loader import LibraryLoader
from apps.library.services.library_validator import (
    LibraryValidator,
    find_cycle,
    prerequisite_order,
)


class LibraryTestCase(SimpleTestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.root = write_library(Path(temporary_directory.name))
        self.diagrams = FakeDiagramRenderer()

    def load(self):
        return LibraryLoader(self.root, ConceptParser(diagram_renderer=self.diagrams)).load()

    def validate(self, curriculum=()):
        return LibraryValidator().validate(self.load(), curriculum)

    def assert_valid(self):
        self.assertEqual(self.validate().errors, ())

    def assert_error(self, text):
        self.assertTrue(
            any(text in error for error in self.validate().errors),
            f"no error contains {text!r}: {self.validate().errors}",
        )


class LoaderTests(LibraryTestCase):
    def test_valid_library_loads(self):
        library = self.load()
        self.assert_valid()
        self.assertEqual(
            [concept.id for concept in library.concepts],
            ["os.critical-section", "os.deadlock", "os.process"],
        )
        deadlock = library.concepts_by_id()["os.deadlock"]
        self.assertEqual(deadlock.slug, "deadlock")
        self.assertEqual(deadlock.aliases, ("process deadlock",))
        self.assertEqual(deadlock.review.status, ReviewStatus.PUBLISHED)
        self.assertTrue(deadlock.has_block_type(BlockType.CONFUSION))
        self.assertEqual(
            deadlock.summary, "A set of processes each waiting for a resource another one holds."
        )
        self.assertEqual(deadlock.cited_source_ids, ("SRC_OS_001", "SRC_OS_002"))

    def test_artifacts_load_and_diagrams_are_rendered(self):
        deadlock = self.load().concepts_by_id()["os.deadlock"]
        diagram, code = deadlock.artifacts
        self.assertEqual((diagram.kind, diagram.name), (ArtifactKind.DIAGRAM, "wait-for"))
        self.assertIn("<svg", diagram.rendered)
        self.assertEqual(self.diagrams.sources, ["P1 -> P2\nP2 -> P1\n"])
        self.assertEqual((code.kind, code.language), (ArtifactKind.CODE, "python"))
        self.assertIn('<span class="k">def</span>', code.rendered)

    def test_missing_required_field_fails(self):
        write_concept(self.root, "process", PROCESS_BODY, title=None)
        with self.assertRaisesMessage(ContentError, "missing title"):
            self.load()

    def test_unknown_field_fails(self):
        write_concept(self.root, "process", PROCESS_BODY, prerequisites=["os.deadlock"])
        with self.assertRaisesMessage(ContentError, "unknown fields prerequisites"):
            self.load()

    def test_malformed_front_matter_fails(self):
        folder = self.root / "concepts" / "operating-systems" / "process"
        (folder / "index.md").write_text("---\nid: [unclosed\n---\n# Process\n\nText.\n")
        with self.assertRaisesMessage(ContentError, "invalid header"):
            self.load()

    def test_missing_front_matter_fails(self):
        folder = self.root / "concepts" / "operating-systems" / "process"
        (folder / "index.md").write_text("# Process\n\nText.\n")
        with self.assertRaisesMessage(ContentError, "missing the --- header"):
            self.load()

    def test_folder_must_match_the_id(self):
        write_concept(self.root, "thread", PROCESS_BODY, id="os.process")
        with self.assertRaisesMessage(ContentError, "folder name must match the id"):
            self.load()

    def test_id_must_belong_to_the_subject(self):
        write_concept(self.root, "process", PROCESS_BODY, id="dbms.process")
        with self.assertRaisesMessage(ContentError, "belongs to subject 'os'"):
            self.load()

    def test_invalid_review_status_fails(self):
        write_concept(self.root, "process", PROCESS_BODY, review={"status": "done"})
        with self.assertRaisesMessage(ContentError, "status must be one of"):
            self.load()

    def test_published_concept_needs_a_reviewer_and_date(self):
        write_concept(self.root, "process", PROCESS_BODY, review={"status": "published"})
        with self.assertRaisesMessage(ContentError, "needs reviewed_by and reviewed_on"):
            self.load()

    def test_published_concept_with_no_source_fails(self):
        write_concept(self.root, "process", PROCESS_BODY, sources=None)
        with self.assertRaisesMessage(ContentError, "needs at least one source"):
            self.load()

    def test_draft_needs_neither_source_nor_review(self):
        write_concept(
            self.root,
            "scheduling",
            "## Idea {#idea}\n\nText.\n",
            sources=None,
            review={"status": "draft"},
        )
        self.assert_valid()
        self.assertNotIn("os.scheduling", [c.id for c in self.load().published_concepts])

    def test_missing_artifact_file_fails(self):
        write_concept(self.root, "process", PROCESS_BODY, artifacts=[{"file": "missing.py"}])
        with self.assertRaisesMessage(ContentError, "missing.py: file not found"):
            self.load()

    def test_published_diagram_needs_alt_text(self):
        write_concept(
            self.root,
            "process",
            PROCESS_BODY,
            artifacts=[{"file": "states.d2"}],
            files={"states.d2": "a -> b"},
        )
        with self.assertRaisesMessage(ContentError, "needs 'alt' text"):
            self.load()

    def test_artifact_placed_after_an_unknown_anchor_fails(self):
        write_concept(
            self.root,
            "process",
            PROCESS_BODY,
            artifacts=[{"file": "a.py", "after": "nowhere"}],
            files={"a.py": "x = 1"},
        )
        with self.assertRaisesMessage(ContentError, "no block has the anchor #nowhere"):
            self.load()

    def test_diagram_render_failure_names_the_file(self):
        (self.root / "concepts" / "operating-systems" / "deadlock" / "wait-for.d2").write_text(
            "syntax error"
        )
        with self.assertRaisesMessage(ContentError, "artifact wait-for.d2: d2 could not render"):
            self.load()

    def test_concept_folder_without_subject_file_fails(self):
        write_concept(self.root, "join", "Text.\n", subject_slug="databases", subject_id="db")
        with self.assertRaisesMessage(ContentError, "no subject file subjects/databases.yaml"):
            self.load()

    def test_reserved_concept_slug_fails(self):
        write_concept(self.root, "collections", "Text.\n")
        with self.assertRaisesMessage(ContentError, "used by another part of the site"):
            self.load()

    def test_every_problem_is_reported_at_once(self):
        write_concept(self.root, "process", PROCESS_BODY, title=None)
        write_concept(self.root, "deadlock", "Text.\n", review={"status": "done"})
        with self.assertRaises(ContentError) as caught:
            self.load()
        self.assertEqual(len(caught.exception.problems), 2)

    def test_malformed_yaml_fails(self):
        (self.root / "sources" / "operating-systems.yaml").write_text("sources: [")
        with self.assertRaisesMessage(ContentError, "sources/operating-systems.yaml: invalid YAML"):
            self.load()


class RelationshipTests(LibraryTestCase):
    def test_missing_prerequisite_fails(self):
        write_concept(self.root, "process", PROCESS_BODY, requires=["os.program"])
        self.assert_error("requires names 'os.program', which is not a concept")

    def test_prerequisite_cycle_fails(self):
        write_concept(self.root, "process", PROCESS_BODY, requires=["os.deadlock"])
        self.assert_error("prerequisites form a cycle")

    def test_self_prerequisite_fails(self):
        write_concept(self.root, "process", PROCESS_BODY, requires=["os.process"])
        self.assert_error("requires lists the concept itself")

    def test_missing_related_concept_fails(self):
        write_concept(self.root, "process", PROCESS_BODY, related=["os.thread"])
        self.assert_error("related names 'os.thread'")

    def test_published_concept_cannot_require_a_draft(self):
        write_concept(self.root, "program", "Text.\n", review={"status": "draft"})
        write_concept(self.root, "process", PROCESS_BODY, requires=["os.program"])
        self.assert_error("which is not published yet")

    def test_find_cycle_reports_the_path(self):
        self.assertEqual(find_cycle({"a": ["b"], "b": ["c"], "c": ["a"]}), ["a", "b", "c", "a"])
        self.assertIsNone(find_cycle({"a": ["b"], "b": []}))

    def test_prerequisite_order_puts_requirements_first(self):
        library = self.load()
        ordered = [concept.id for concept in prerequisite_order(list(library.concepts))]
        self.assertLess(ordered.index("os.process"), ordered.index("os.critical-section"))
        self.assertLess(ordered.index("os.process"), ordered.index("os.deadlock"))


class SourceAndResourceTests(LibraryTestCase):
    def test_valid_sources_resolve(self):
        self.assert_valid()

    def test_undefined_source_fails(self):
        write_concept(self.root, "process", PROCESS_BODY, sources=["SRC_NOPE"])
        self.assert_error("source 'SRC_NOPE' is not defined")

    def test_undefined_block_source_fails(self):
        write_concept(self.root, "process", "## Idea {#idea src=SRC_GONE}\n\nText.\n")
        self.assert_error("source 'SRC_GONE' is not defined")

    def test_duplicate_source_id_fails(self):
        write_yaml(
            self.root / "sources" / "more.yaml",
            {"sources": [{"id": "SRC_OS_001", "title": "Again", "type": "book"}]},
        )
        self.assert_error("source id 'SRC_OS_001' is used twice")

    def test_resource_can_map_to_several_concepts(self):
        resource = next(r for r in self.load().resources if r.id == "RES_SYNC_VIDEO")
        self.assertEqual(resource.concept_ids, ("os.critical-section", "os.deadlock"))

    def test_resource_for_a_missing_concept_fails(self):
        write_yaml(
            self.root / "resources" / "more.yaml",
            {
                "resources": [
                    {
                        "id": "R",
                        "type": "video",
                        "title": "T",
                        "url": "https://example.com",
                        "concepts": ["os.paging"],
                    }
                ]
            },
        )
        self.assert_error("'os.paging' is not a concept")

    def test_resource_needs_a_target_and_a_web_address(self):
        write_yaml(
            self.root / "resources" / "more.yaml",
            {"resources": [{"id": "R", "type": "video", "title": "T", "url": "ftp://x"}]},
        )
        with self.assertRaisesMessage(ContentError, "url must start with https://"):
            self.load()


class CollectionTests(LibraryTestCase):
    def write_collection(self, concepts, **extra):
        write_yaml(
            self.root / "collections" / "operating-systems" / "revision.yaml",
            {"id": "os.revision", "title": "Revision", "concepts": concepts, **extra},
        )

    def test_collection_keeps_its_order(self):
        self.write_collection(["os.deadlock", "os.process"])
        collection = next(c for c in self.load().collections if c.id == "os.revision")
        self.assertEqual(collection.concept_ids, ("os.deadlock", "os.process"))
        self.assert_valid()

    def test_missing_collection_concept_fails(self):
        self.write_collection(["os.process", "os.paging"])
        self.assert_error("'os.paging' is not a concept")

    def test_duplicate_collection_concept_fails_unless_allowed(self):
        self.write_collection(["os.process", "os.process"])
        self.assert_error("is listed twice")
        self.write_collection(["os.process", "os.process"], allow_duplicates=True)
        self.assert_valid()

    def test_collection_id_must_match_its_file(self):
        write_yaml(
            self.root / "collections" / "operating-systems" / "revision.yaml",
            {"id": "os.other", "title": "Revision", "concepts": ["os.process"]},
        )
        with self.assertRaisesMessage(ContentError, "id must be 'os.revision'"):
            self.load()


class WarningTests(LibraryTestCase):
    def codes_for(self, concept_id, curriculum=()):
        return {
            warning.code
            for warning in self.validate(curriculum).warnings
            if warning.message.startswith(f"{concept_id}:")
        }

    def test_optional_content_only_warns(self):
        codes = self.codes_for("os.process")
        self.assertTrue({"no-example", "no-diagram"} <= codes)
        self.assertNotIn("no-aliases", codes)
        self.assertNotIn("no-resources", self.codes_for("os.deadlock"))

    def test_isolated_concept_warns(self):
        write_concept(self.root, "paging", "## Idea {#idea}\n\nText.\n")
        self.assertIn("isolated", self.codes_for("os.paging"))
        self.assertNotIn("isolated", self.codes_for("os.paging", curriculum={"os.paging"}))

    def test_heading_without_explicit_anchor_warns(self):
        write_concept(self.root, "paging", "## Idea\n\nText.\n")
        self.assertIn("unstable-anchor", self.codes_for("os.paging"))

    def test_large_block_warns(self):
        write_concept(self.root, "paging", "## Idea {#idea}\n\n" + "word " * 700 + "\n")
        self.assertIn("large-block", self.codes_for("os.paging"))
