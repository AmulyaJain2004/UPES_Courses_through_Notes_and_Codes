from django.test import SimpleTestCase

from apps.core.exceptions import ContentError
from apps.core.tests.content_fixtures import DEADLOCK_BODY
from apps.library.ir import BlockType
from apps.library.services.block_parser import BlockParser


class BlockParserTests(SimpleTestCase):
    def parse(self, markdown, sources=("SRC_A",)):
        return BlockParser().parse(
            markdown,
            concept_id="os.deadlock",
            title="Deadlock",
            default_source_ids=sources,
            label="deadlock/index.md",
        )

    def test_blocks_follow_authored_structure(self):
        blocks = self.parse(DEADLOCK_BODY)
        self.assertEqual(
            [(block.id, block.block_type) for block in blocks],
            [
                ("os.deadlock#summary", BlockType.SUMMARY),
                ("os.deadlock#necessary-conditions", BlockType.CORE),
                ("os.deadlock#mutual-exclusion", BlockType.CORE),
                ("os.deadlock#hold-and-wait", BlockType.CORE),
                ("os.deadlock#vs-starvation", BlockType.CONFUSION),
            ],
        )

    def test_heading_paths_and_section_text_do_not_overlap(self):
        blocks = {block.anchor: block for block in self.parse(DEADLOCK_BODY)}
        self.assertEqual(
            blocks["mutual-exclusion"].heading_path, ("Necessary conditions", "Mutual exclusion")
        )
        self.assertEqual(blocks["necessary-conditions"].plain_text, "All four must hold at once.")
        self.assertEqual(blocks["vs-starvation"].heading_path, ("Deadlock vs starvation",))
        self.assertNotIn("Mutual exclusion", blocks["mutual-exclusion"].plain_text)

    def test_block_sources_default_to_the_concept_and_can_be_overridden(self):
        blocks = {block.anchor: block for block in self.parse(DEADLOCK_BODY)}
        self.assertEqual(blocks["summary"].source_ids, ("SRC_A",))
        self.assertEqual(blocks["mutual-exclusion"].source_ids, ("SRC_OS_002",))

    def test_text_before_any_heading_is_the_overview(self):
        [overview, why] = self.parse("# Deadlock\n\nIntro text.\n\n## Why {#why}\n\nBecause.\n")
        self.assertEqual((overview.anchor, overview.heading), ("overview", "Deadlock"))
        self.assertIn('<div id="overview">', overview.html)
        self.assertEqual(why.anchor, "why")

    def test_text_after_a_container_continues_its_section(self):
        blocks = self.parse(
            "## Why {#why}\n\nA.\n\n:::example\nB.\n:::\n\nC.\n\n:::warning\nD.\n:::\n\nE.\n"
        )
        self.assertEqual(
            [block.anchor for block in blocks],
            ["why", "example", "why-continued", "warning", "why-continued-2"],
        )

    def test_container_anchor_comes_from_its_heading_or_explicit_id(self):
        blocks = self.parse(
            ":::example\n### Two printers\nX.\n:::\n\n:::intuition {#picture}\nY.\n:::\n"
        )
        self.assertEqual([block.anchor for block in blocks], ["two-printers", "picture"])
        self.assertIn('class="callout callout-intuition" id="picture"', blocks[1].html)
        self.assertNotIn('id="two-printers"><p', blocks[0].html)

    def test_duplicate_anchor_fails(self):
        with self.assertRaisesMessage(ContentError, "two places use the anchor #why"):
            self.parse("## Why {#why}\n\nA.\n\n## Again {#why}\n\nB.\n")

    def test_same_heading_text_twice_needs_explicit_anchors(self):
        with self.assertRaisesMessage(ContentError, "#example"):
            self.parse("## Example\n\nA.\n\n## Example\n\nB.\n")

    def test_unknown_container_fails(self):
        with self.assertRaisesMessage(
            ContentError, "unknown or badly closed container ':::trivia'"
        ):
            self.parse(":::trivia\nX.\n:::\n")

    def test_nested_container_fails(self):
        with self.assertRaisesMessage(ContentError, "cannot be nested"):
            self.parse("::::example\n:::warning\nX.\n:::\n::::\n")

    def test_second_title_fails(self):
        with self.assertRaisesMessage(ContentError, "'# Title' only once"):
            self.parse("# Deadlock\n\nText.\n\n# Again\n")

    def test_empty_body_fails(self):
        with self.assertRaisesMessage(ContentError, "has no text"):
            self.parse("# Deadlock\n")

    def test_hash_is_stable_and_changes_with_content(self):
        first = self.parse(DEADLOCK_BODY)
        again = self.parse(DEADLOCK_BODY)
        edited = self.parse(DEADLOCK_BODY.replace("All four", "Every one of the four"))
        self.assertEqual([b.content_hash for b in first], [b.content_hash for b in again])
        changed = [
            a.anchor for a, b in zip(first, edited, strict=True) if a.content_hash != b.content_hash
        ]
        self.assertEqual(changed, ["necessary-conditions"])

    def test_whitespace_only_edits_keep_the_hash(self):
        first = self.parse("## Why {#why}\n\nA   reason.\n")
        reflowed = self.parse("## Why {#why}\n\nA\nreason.\n")
        self.assertEqual(first[0].content_hash, reflowed[0].content_hash)

    def test_explicit_anchor_flag(self):
        blocks = {
            block.anchor: block for block in self.parse("## Why {#why}\n\nA.\n\n## How\n\nB.\n")
        }
        self.assertTrue(blocks["why"].explicit_anchor)
        self.assertFalse(blocks["how"].explicit_anchor)

    def test_contents_list_headed_blocks_and_containers(self):
        blocks = self.parse(
            ":::summary\nShort.\n:::\n\n## Idea {#idea}\n\nText.\n\n"
            ":::example {#printers}\n## Three printers\n\nText.\n:::\n\n"
            ":::warning\nNo heading here.\n:::\n"
        )
        self.assertEqual(
            [(block.anchor, block.toc_level) for block in blocks],
            [("summary", 0), ("idea", 2), ("printers", 2), ("warning", 0)],
        )
