"""
D2 diagram source to SVG, at content load time.

Diagrams are written as text (`.d2` files next to a concept) and rendered by the
`d2` command-line tool, so the source stays reviewable in git. Builds install a
pinned d2 with `scripts/install_d2.sh`; settings.D2_BINARY points at it.

Retrieval never looks at the picture: each diagram carries a `semantics` text
description in the concept's front matter, and that is what gets indexed.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from django.conf import settings

from apps.core.exceptions import ContentError

RENDER_TIMEOUT_SECONDS = 60
# Theme 0 is D2's neutral default; pad keeps the picture tight.
D2_ARGUMENTS = ("--theme=0", "--pad=16")
FORBIDDEN_SVG_FRAGMENTS = ("<script", "javascript:", "<foreignobject")


class DiagramRenderer:
    def __init__(self, binary: str | None = None):
        self.binary = binary or settings.D2_BINARY

    def render(self, source_text: str, label: str) -> str:
        executable = shutil.which(self.binary)
        if executable is None:
            raise ContentError(
                f"{label}: diagrams need the d2 tool. Run web/scripts/install_d2.sh "
                "or set D2_BINARY to its path."
            )
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "diagram.d2"
            output_path = Path(directory) / "diagram.svg"
            input_path.write_text(source_text, encoding="utf-8")
            try:
                result = subprocess.run(
                    [executable, *D2_ARGUMENTS, str(input_path), str(output_path)],
                    capture_output=True,
                    text=True,
                    timeout=RENDER_TIMEOUT_SECONDS,
                    check=False,
                )
            except subprocess.TimeoutExpired as error:
                raise ContentError(f"{label}: d2 took too long") from error
            if result.returncode != 0 or not output_path.exists():
                message = " ".join((result.stderr or result.stdout).split())[:300]
                raise ContentError(f"{label}: d2 could not render the diagram: {message}")
            svg = output_path.read_text(encoding="utf-8")
        return self.checked_svg(svg, label)

    @staticmethod
    def checked_svg(svg: str, label: str) -> str:
        lowered = svg.lower()
        if "<svg" not in lowered:
            raise ContentError(f"{label}: d2 did not produce an SVG")
        if any(fragment in lowered for fragment in FORBIDDEN_SVG_FRAGMENTS):
            raise ContentError(f"{label}: the rendered SVG contains active content")
        return svg
