"""
Markdown to HTML for notes, with no JavaScript needed to read the result.

- `$...$` and `$$...$$` LaTeX becomes MathML, which browsers render natively
  and print correctly to PDF.
- Fenced code is highlighted by Pygments into CSS classes (see code.css).
- Raw HTML in the Markdown is not allowed, so a note can't inject scripts.
- h2 and h3 headings get ids, collected into a table of contents.
"""

from __future__ import annotations

import html
import logging
from dataclasses import dataclass

from latex2mathml.converter import convert as latex_to_mathml
from markdown_it import MarkdownIt
from mdit_py_plugins.anchors import anchors_plugin
from mdit_py_plugins.dollarmath import dollarmath_plugin
from mdit_py_plugins.footnote import footnote_plugin
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

logger = logging.getLogger(__name__)

TABLE_OF_CONTENTS_LEVELS = (2, 3)
TEXT_TOKEN_TYPES = {"text", "code_inline", "math_inline", "math_inline_double"}
BLOCK_TEXT_TOKEN_TYPES = {"fence", "code_block", "math_block", "math_block_label"}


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
            .use(footnote_plugin)
            .use(anchors_plugin, min_level=2, max_level=3)
        )
        self.code_formatter = HtmlFormatter(nowrap=True)

    def render(self, markdown_text: str) -> RenderedMarkdown:
        tokens = self.markdown.parse(markdown_text)
        return RenderedMarkdown(
            html=self.markdown.renderer.render(tokens, self.markdown.options, {}),
            plain_text=self._plain_text(tokens),
            headings=self._headings(tokens),
        )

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

    @staticmethod
    def _headings(tokens) -> tuple[Heading, ...]:
        headings = []
        for index, token in enumerate(tokens):
            level = int(token.tag[1]) if token.type == "heading_open" else 0
            if level in TABLE_OF_CONTENTS_LEVELS:
                headings.append(
                    Heading(level=level, anchor=token.attrs["id"], text=tokens[index + 1].content)
                )
        return tuple(headings)

    @staticmethod
    def _plain_text(tokens) -> str:
        parts = []
        for token in tokens:
            if token.type in BLOCK_TEXT_TOKEN_TYPES:
                parts.append(token.content)
            elif token.type == "inline":
                parts.append(
                    " ".join(
                        child.content
                        for child in token.children or ()
                        if child.type in TEXT_TOKEN_TYPES
                    )
                )
        return "\n".join(part.strip() for part in parts if part.strip())


def code_stylesheet() -> str:
    """The CSS for highlighted code, written to static/css/code.css."""
    return HtmlFormatter(style="default").get_style_defs("pre")
