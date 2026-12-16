"""
Markdown to HTML for concepts, with no JavaScript needed to read the result.

- `$...$` and `$$...$$` LaTeX becomes MathML, which browsers render natively
  and print correctly to PDF.
- Fenced code is highlighted by Pygments into CSS classes (see code.css).
- Raw HTML in the Markdown is not allowed, so content can't inject scripts.
- Headings from h2 to h4 get ids. An author fixes an id by ending the heading
  with `{#the-id}`; otherwise it is made from the heading text.
- `:::name` ... `:::` fences mark semantic containers (summary, example, ...).

`parse()` returns tokens so callers can split a document into blocks and
render each block on its own with `render()`.
"""

from __future__ import annotations

import html
import logging
import re
from dataclasses import dataclass

from django.utils.text import slugify
from latex2mathml.converter import convert as latex_to_mathml
from markdown_it import MarkdownIt
from markdown_it.token import Token
from mdit_py_plugins.container import container_plugin
from mdit_py_plugins.dollarmath import dollarmath_plugin
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

logger = logging.getLogger(__name__)

CONTAINER_TYPES = ("summary", "example", "intuition", "confusion", "warning")
ANCHORED_HEADING_LEVELS = (2, 3, 4)
TABLE_OF_CONTENTS_LEVELS = (2, 3)
TEXT_TOKEN_TYPES = {"text", "code_inline", "math_inline", "math_inline_double"}
LINE_BREAK_TOKEN_TYPES = {"softbreak", "hardbreak"}
BLOCK_TEXT_TOKEN_TYPES = {"fence", "code_block", "math_block", "math_block_label"}

# `{#anchor}` or `{#anchor src=SRC_A,SRC_B}` at the end of a heading or after
# a container name.
ATTRIBUTES_PATTERN = re.compile(r"\s*\{([^{}]*)\}\s*$")
ANCHOR_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


class MarkdownSyntaxError(ValueError):
    """The Markdown uses the site's extensions wrongly (bad `{...}` attributes)."""


@dataclass(frozen=True)
class Attributes:
    anchor: str | None = None
    source_ids: tuple[str, ...] = ()


def parse_attributes(text: str) -> Attributes:
    """Reads `#anchor src=A,B` (the inside of `{...}`)."""
    anchor = None
    source_ids: tuple[str, ...] = ()
    for part in text.split():
        if part.startswith("#"):
            anchor = part[1:]
            if not ANCHOR_PATTERN.match(anchor):
                raise MarkdownSyntaxError(
                    f"anchor {anchor!r} must use lowercase letters, digits and -"
                )
        elif part.startswith("src="):
            source_ids = tuple(source for source in part[4:].split(",") if source)
        else:
            raise MarkdownSyntaxError(f"unknown attribute {part!r} in {{{text}}}")
    return Attributes(anchor=anchor, source_ids=source_ids)


def split_attributes(text: str) -> tuple[str, Attributes]:
    """`Mutual exclusion {#mutual-exclusion}` -> ("Mutual exclusion", Attributes(...))."""
    match = ATTRIBUTES_PATTERN.search(text)
    if not match:
        return text.strip(), Attributes()
    return text[: match.start()].strip(), parse_attributes(match.group(1))


@dataclass(frozen=True)
class Heading:
    level: int
    anchor: str
    text: str


@dataclass(frozen=True)
class RenderedMarkdown:
    html: str
    plain_text: str
    headings: tuple[Heading, ...]


class MarkdownRenderer:
    def __init__(self):
        self.markdown = (
            MarkdownIt("commonmark", {"html": False, "highlight": self._highlight_code})
            .enable(["table", "strikethrough"])
            .use(dollarmath_plugin, double_inline=True, renderer=self._render_math)
        )
        for container_type in CONTAINER_TYPES:
            self.markdown.use(
                container_plugin,
                name=container_type,
                validate=self._container_validator(container_type),
            )
        self.code_formatter = HtmlFormatter(nowrap=True)

    def parse(self, markdown_text: str) -> list[Token]:
        """Tokens with heading ids set and `{...}` attributes removed from heading text."""
        tokens = self.markdown.parse(markdown_text)
        self._apply_heading_attributes(tokens)
        return tokens

    def render_tokens(self, tokens: list[Token]) -> str:
        return self.markdown.renderer.render(tokens, self.markdown.options, {})

    def render(self, markdown_text: str) -> RenderedMarkdown:
        tokens = self.parse(markdown_text)
        return RenderedMarkdown(
            html=self.render_tokens(tokens),
            plain_text=plain_text_of(tokens),
            headings=headings_of(tokens),
        )

    @staticmethod
    def _container_validator(container_type: str):
        def validate(params: str, *args) -> bool:
            # Accept "example" and "example {#id}" but not "examples".
            name, _ = split_attributes(params)
            return name == container_type

        return validate

    @staticmethod
    def _apply_heading_attributes(tokens: list[Token]) -> None:
        for index, token in enumerate(tokens):
            if token.type != "heading_open":
                continue
            inline = tokens[index + 1]
            text, attributes = split_attributes(inline.content)
            if attributes.anchor or attributes.source_ids or text != inline.content:
                inline.content = text
                last_text = next(
                    (child for child in reversed(inline.children or []) if child.type == "text"),
                    None,
                )
                if last_text is not None:
                    last_text.content = ATTRIBUTES_PATTERN.sub("", last_text.content).rstrip()
            token.meta = {**(token.meta or {}), "source_ids": attributes.source_ids}
            level = int(token.tag[1])
            if level in ANCHORED_HEADING_LEVELS:
                anchor = attributes.anchor or slugify(text)
                token.attrSet("id", anchor)
                token.meta["explicit_anchor"] = attributes.anchor is not None

    def _highlight_code(self, code: str, language: str, _attributes) -> str:
        try:
            lexer = get_lexer_by_name(language or "text")
        except ClassNotFound:
            return html.escape(code)
        return highlight(code, lexer, self.code_formatter)

    @staticmethod
    def _render_math(latex: str, options: dict) -> str:
        display = "block" if options.get("display_mode") else "inline"
        try:
            return latex_to_mathml(latex, display=display)
        except Exception:
            # latex2mathml raises many exception types; show the source instead.
            logger.warning("Could not convert LaTeX to MathML: %s", latex)
            return f'<code class="math-error">{html.escape(latex)}</code>'


def headings_of(tokens: list[Token]) -> tuple[Heading, ...]:
    headings = []
    for index, token in enumerate(tokens):
        level = int(token.tag[1]) if token.type == "heading_open" else 0
        if level in TABLE_OF_CONTENTS_LEVELS:
            headings.append(
                Heading(level=level, anchor=token.attrs["id"], text=tokens[index + 1].content)
            )
    return tuple(headings)


def plain_text_of(tokens: list[Token]) -> str:
    parts = []
    for token in tokens:
        if token.type in BLOCK_TEXT_TOKEN_TYPES:
            parts.append(token.content)
        elif token.type == "inline":
            parts.append(
                "".join(
                    " " if child.type in LINE_BREAK_TOKEN_TYPES else child.content
                    for child in token.children or ()
                    if child.type in TEXT_TOKEN_TYPES or child.type in LINE_BREAK_TOKEN_TYPES
                )
            )
    return "\n".join(part.strip() for part in parts if part.strip())


def highlight_source(code: str, language: str) -> str:
    """Highlighted HTML for a whole source file (code artifacts)."""
    try:
        lexer = get_lexer_by_name(language or "text")
    except ClassNotFound:
        return f"<pre>{html.escape(code)}</pre>"
    return f"<pre>{highlight(code, lexer, HtmlFormatter(nowrap=True))}</pre>"


def code_stylesheet() -> str:
    """The CSS for highlighted code, written to static/css/code.css."""
    return HtmlFormatter(style="default").get_style_defs("pre")
