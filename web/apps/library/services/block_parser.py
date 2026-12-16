"""
Splitting a concept's Markdown into semantic blocks.

Blocks come from the structure the author wrote, never from token counts:

- Text before the first heading or container is the `overview` block.
- Each `##` and `###` heading starts a `core` block. A `##` block holds only the
  text before its first `###`, so no text belongs to two blocks.
- Each `:::summary`, `:::example`, `:::intuition`, `:::confusion` and
  `:::warning` container is one block of that type.
- Text that follows a container under the same heading is a continuation block
  (`<section-anchor>-continued`).

A block's anchor is the id of its heading. Authors fix ids with `{#anchor}` so
links and retrieval ids survive a reworded heading. A container takes `{#id}`
after its name, else the id of its first heading, else its type (`summary`).
Every block id is `<concept-id>#<anchor>`.

Sources: `{#anchor src=SRC_A,SRC_B}` on a heading or container sets the block's
sources; a `###` block inherits from its `##`, and everything else falls back to
the concept's `sources`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from html import escape

from markdown_it.token import Token

from apps.core.exceptions import ContentError
from apps.library.ir import BlockIR, BlockType
from apps.library.services.content_hash import content_hash
from apps.library.services.markdown_renderer import (
    MarkdownRenderer,
    MarkdownSyntaxError,
    plain_text_of,
    split_attributes,
)

OVERVIEW_ANCHOR = "overview"
CONTAINER_LABELS = {
    BlockType.SUMMARY: "Summary",
    BlockType.EXAMPLE: "Example",
    BlockType.INTUITION: "Intuition",
    BlockType.CONFUSION: "Common confusion",
    BlockType.WARNING: "Warning",
}
CONTAINER_PREFIX = "container_"


@dataclass
class _Section:
    anchor: str
    heading: str
    heading_path: tuple[str, ...]
    source_ids: tuple[str, ...]
    explicit_anchor: bool


@dataclass
class _DraftBlock:
    anchor: str
    block_type: BlockType
    heading: str
    heading_path: tuple[str, ...]
    source_ids: tuple[str, ...]
    explicit_anchor: bool
    # True when the block has no heading carrying its id, so a wrapper does.
    wraps_anchor: bool
    toc_level: int = 0
    tokens: list[Token] = field(default_factory=list)
    # The inline token holding the block's own heading, left out of its text.
    heading_inline: Token | None = None


class BlockParser:
    def __init__(self, renderer: MarkdownRenderer | None = None):
        self.renderer = renderer or MarkdownRenderer()

    def parse(
        self,
        markdown_text: str,
        *,
        concept_id: str,
        title: str,
        default_source_ids: tuple[str, ...],
        label: str,
    ) -> tuple[BlockIR, ...]:
        try:
            tokens = self.renderer.parse(markdown_text)
        except MarkdownSyntaxError as error:
            raise ContentError(f"{label}: {error}") from error
        drafts, problems = _Splitter(tokens, title, default_source_ids, label).split()
        problems.extend(self._anchor_problems(drafts, label))
        blocks = tuple(
            self._finish(draft, concept_id, position) for position, draft in enumerate(drafts)
        )
        if not any(block.plain_text for block in blocks):
            problems.append(f"{label}: the concept has no text")
        if problems:
            raise ContentError(problems)
        return blocks

    @staticmethod
    def _anchor_problems(drafts: list[_DraftBlock], label: str) -> list[str]:
        """Every id on the page (block wrappers and h2 to h4 headings) must be unique."""
        seen: set[str] = set()
        duplicates: list[str] = []
        for draft in drafts:
            ids = [draft.anchor] if draft.wraps_anchor else []
            ids.extend(
                token.attrs["id"]
                for token in draft.tokens
                if token.type == "heading_open" and "id" in token.attrs
            )
            for anchor in ids:
                if anchor in seen and anchor not in duplicates:
                    duplicates.append(anchor)
                seen.add(anchor)
        return [
            f"{label}: two places use the anchor #{anchor}; give one an explicit {{#other-anchor}}"
            for anchor in duplicates
        ]

    def _finish(self, draft: _DraftBlock, concept_id: str, position: int) -> BlockIR:
        inner_html = self.renderer.render_tokens(draft.tokens)
        id_attribute = f' id="{escape(draft.anchor)}"' if draft.wraps_anchor else ""
        if draft.block_type == BlockType.CORE:
            html = f"<div{id_attribute}>\n{inner_html}</div>\n" if id_attribute else inner_html
        else:
            label = CONTAINER_LABELS[draft.block_type]
            html = (
                f'<div class="callout callout-{draft.block_type}"{id_attribute}>\n'
                f'<p class="callout-label">{label}</p>\n{inner_html}</div>\n'
            )
        plain_text = plain_text_of(
            [token for token in draft.tokens if token is not draft.heading_inline]
        )
        return BlockIR(
            id=f"{concept_id}#{draft.anchor}",
            concept_id=concept_id,
            anchor=draft.anchor,
            block_type=draft.block_type,
            heading=draft.heading,
            heading_path=draft.heading_path,
            plain_text=plain_text,
            html=html,
            source_ids=draft.source_ids,
            content_hash=content_hash(
                concept_id=concept_id,
                heading_path=draft.heading_path,
                block_type=draft.block_type,
                source_ids=draft.source_ids,
                text=plain_text,
            ),
            position=position,
            explicit_anchor=draft.explicit_anchor,
            toc_level=draft.toc_level,
        )


class _Splitter:
    """Walks the top-level tokens once, cutting them into draft blocks."""

    def __init__(self, tokens, title, default_source_ids, label):
        self.tokens = tokens
        self.title = title
        self.default_source_ids = default_source_ids
        self.label = label
        self.drafts: list[_DraftBlock] = []
        self.problems: list[str] = []
        self.current: _DraftBlock | None = None
        self.section: _Section | None = None
        self.level_two: _Section | None = None
        self.seen_title = False

    def split(self) -> tuple[list[_DraftBlock], list[str]]:
        index = 0
        while index < len(self.tokens):
            token = self.tokens[index]
            if token.level == 0 and token.type == "heading_open":
                index = self._heading(index)
            elif token.level == 0 and _is_container_open(token):
                index = self._container(index)
            else:
                if token.type == "inline" and token.content.lstrip().startswith(":::"):
                    self.problems.append(
                        f"{self.label}: unknown or badly closed container "
                        f"{token.content.split()[0]!r}; use one of "
                        f"{', '.join(':::' + kind for kind in CONTAINER_LABELS)}"
                    )
                self._content_block().tokens.append(token)
                index += 1
        self._close()
        return self.drafts, self.problems

    def _heading(self, index: int) -> int:
        token, inline = self.tokens[index], self.tokens[index + 1]
        level = int(token.tag[1])
        if level == 1:
            if self.drafts or self.current or self.seen_title:
                self.problems.append(f"{self.label}: use '# Title' only once, as the first line")
            self.seen_title = True
            return index + 3
        if level > 3:
            self._content_block().tokens.extend(self.tokens[index : index + 3])
            return index + 3

        self._close()
        own_sources = token.meta.get("source_ids", ())
        if level == 2:
            heading_path = (inline.content,)
            source_ids = own_sources or self.default_source_ids
        else:
            parent = self.level_two
            heading_path = (parent.heading, inline.content) if parent else (inline.content,)
            source_ids = own_sources or (parent.source_ids if parent else self.default_source_ids)
        section = _Section(
            anchor=token.attrs["id"],
            heading=inline.content,
            heading_path=heading_path,
            source_ids=source_ids,
            explicit_anchor=token.meta.get("explicit_anchor", False),
        )
        if level == 2:
            self.level_two = section
        self.section = section
        self.current = _DraftBlock(
            anchor=section.anchor,
            block_type=BlockType.CORE,
            heading=section.heading,
            heading_path=section.heading_path,
            source_ids=section.source_ids,
            explicit_anchor=section.explicit_anchor,
            wraps_anchor=False,
            toc_level=level,
            tokens=list(self.tokens[index : index + 3]),
            heading_inline=inline,
        )
        return index + 3

    def _container(self, index: int) -> int:
        self._close()
        opening = self.tokens[index]
        block_type = BlockType(opening.type[len(CONTAINER_PREFIX) : -len("_open")])
        closing_type = f"{CONTAINER_PREFIX}{block_type}_close"
        end = next(
            position
            for position in range(index + 1, len(self.tokens))
            if self.tokens[position].type == closing_type and self.tokens[position].level == 0
        )
        inner = self.tokens[index + 1 : end]
        if any(_is_container_open(token) for token in inner):
            self.problems.append(f"{self.label}: containers cannot be nested")

        try:
            _, attributes = split_attributes(opening.info)
        except ValueError as error:
            self.problems.append(f"{self.label}: {error}")
            return end + 1
        heading_index = next(
            (position for position, token in enumerate(inner) if token.type == "heading_open"),
            None,
        )
        heading_token = inner[heading_index] if heading_index is not None else None
        heading_inline = inner[heading_index + 1] if heading_index is not None else None
        heading = heading_inline.content if heading_inline else CONTAINER_LABELS[block_type]

        if attributes.anchor:
            anchor, wraps_anchor, explicit = attributes.anchor, True, True
        elif block_type == BlockType.SUMMARY:
            anchor, wraps_anchor, explicit = "summary", True, True
        elif heading_token is not None and "id" in heading_token.attrs:
            anchor, wraps_anchor = heading_token.attrs["id"], False
            explicit = heading_token.meta.get("explicit_anchor", False)
        else:
            anchor, wraps_anchor, explicit = str(block_type), True, False

        heading_level = int(heading_token.tag[1]) if heading_token is not None else 0
        if heading_level == 2:
            base_path: tuple[str, ...] = ()
        elif heading_level == 3:
            base_path = (self.level_two.heading,) if self.level_two else ()
        else:
            base_path = self.section.heading_path if self.section else ()
        source_ids = (
            attributes.source_ids
            or (heading_token.meta.get("source_ids", ()) if heading_token else ())
            or (self.section.source_ids if self.section else self.default_source_ids)
        )
        self.drafts.append(
            _DraftBlock(
                anchor=anchor,
                block_type=block_type,
                heading=heading,
                heading_path=(*base_path, heading),
                source_ids=source_ids,
                explicit_anchor=explicit,
                wraps_anchor=wraps_anchor,
                toc_level=heading_level if heading_token is not None and heading_level <= 3 else 0,
                tokens=list(inner),
                heading_inline=heading_inline if not wraps_anchor else None,
            )
        )
        return end + 1

    def _content_block(self) -> _DraftBlock:
        """The open block, or a new overview or continuation block for loose text."""
        if self.current is not None:
            return self.current
        if self.section is None:
            self.current = _DraftBlock(
                anchor=OVERVIEW_ANCHOR,
                block_type=BlockType.CORE,
                heading=self.title,
                heading_path=(),
                source_ids=self.default_source_ids,
                explicit_anchor=True,
                wraps_anchor=True,
            )
        else:
            anchor = f"{self.section.anchor}-continued"
            taken = {draft.anchor for draft in self.drafts}
            number = 2
            while anchor in taken:
                anchor = f"{self.section.anchor}-continued-{number}"
                number += 1
            self.current = _DraftBlock(
                anchor=anchor,
                block_type=BlockType.CORE,
                heading=self.section.heading,
                heading_path=self.section.heading_path,
                source_ids=self.section.source_ids,
                explicit_anchor=self.section.explicit_anchor,
                wraps_anchor=True,
            )
        return self.current

    def _close(self) -> None:
        if self.current is not None:
            self.drafts.append(self.current)
            self.current = None


def _is_container_open(token: Token) -> bool:
    return token.type.startswith(CONTAINER_PREFIX) and token.type.endswith("_open")
