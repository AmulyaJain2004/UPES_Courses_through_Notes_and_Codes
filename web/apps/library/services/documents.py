"""Small helpers for reading YAML files and front matter with errors that name the file."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from apps.core.exceptions import ContentError

FRONT_MATTER_PATTERN = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)", re.DOTALL)
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def read_yaml(path: Path, label: str) -> dict:
    try:
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        raise ContentError(f"{label}: invalid YAML: {error}") from error
    if not isinstance(document, dict):
        raise ContentError(f"{label}: expected a mapping at the top level")
    return document


def split_front_matter(text: str, label: str) -> tuple[dict, str]:
    """`---` YAML header, then Markdown. Returns (header, body)."""
    match = FRONT_MATTER_PATTERN.match(text)
    if not match:
        raise ContentError(f"{label}: missing the --- header block at the top")
    try:
        header = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError as error:
        raise ContentError(f"{label}: invalid header: {error}") from error
    if not isinstance(header, dict):
        raise ContentError(f"{label}: the header must be a mapping of fields")
    return header, text[match.end() :]


def check_keys(
    mapping: dict, label: str, required: set[str], optional: set[str] = frozenset()
) -> None:
    """Fails on a missing required key or a key nobody reads (usually a typo)."""
    if not isinstance(mapping, dict):
        raise ContentError(f"{label}: expected a mapping, got {mapping!r}")
    problems = []
    missing = sorted(key for key in required if mapping.get(key) in (None, ""))
    if missing:
        problems.append(f"{label}: missing {', '.join(missing)}")
    unknown = sorted(set(mapping) - required - set(optional))
    if unknown:
        problems.append(f"{label}: unknown fields {', '.join(unknown)}")
    if problems:
        raise ContentError(problems)


def string_list(value, label: str, field: str) -> tuple[str, ...]:
    if value is None:
        return ()
    if isinstance(value, str) or not isinstance(value, list):
        raise ContentError(f"{label}: '{field}' must be a list")
    if not all(isinstance(item, str) and item.strip() for item in value):
        raise ContentError(f"{label}: every item of '{field}' must be text")
    return tuple(item.strip() for item in value)


def text(value, label: str, field: str) -> str:
    """Text on one line: runs of whitespace, newlines included, become one space."""
    if value is None:
        return ""
    if not isinstance(value, str | int | float) or isinstance(value, bool):
        raise ContentError(f"{label}: '{field}' must be text")
    return " ".join(str(value).split())


def position(value, label: str) -> int:
    if value is None:
        return 100
    if not isinstance(value, int) or isinstance(value, bool):
        raise ContentError(f"{label}: 'position' must be a whole number")
    return value


def is_http_url(value: str) -> bool:
    return value.startswith(("https://", "http://"))
