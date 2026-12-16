"""Writes small, valid content folders for tests."""

from __future__ import annotations

import datetime
from pathlib import Path

import yaml

from apps.core.exceptions import ContentError

DATABASE_COURSE = {
    "code": "CSEG2046",
    "name": "Database Management Systems",
    "kind": "theory",
    "credits": 3,
    "hours_per_week": {"lecture": 3, "tutorial": 0, "practical": 0},
    "units": [
        {"number": 1, "title": "Introduction to Databases", "hours": 6},
        {"number": 2, "title": "Data Modelling", "hours": 7},
    ],
}
DATABASE_LAB = {
    "code": "CSEG2146",
    "name": "Database Management Systems Lab",
    "kind": "lab",
    "credits": 2,
    "hours_per_week": {"lecture": 0, "tutorial": 0, "practical": 4},
}
OPERATING_SYSTEMS_COURSE = {
    "code": "CSEG2060",
    "name": "Operating Systems",
    "kind": "theory",
    "credits": 3,
    "hours_per_week": {"lecture": 3, "tutorial": 0, "practical": 0},
    "units": [
        {"number": 1, "title": "Processes", "hours": 6},
        {"number": 2, "title": "Synchronization and Deadlock", "hours": 8},
        {"number": 3, "title": "Memory", "hours": 6},
    ],
}
MACHINE_LEARNING_COURSE = {
    "code": "CSAI2016P",
    "name": "Applied Machine Learning",
    "kind": "theory",
    "credits": 4,
    "hours_per_week": {"lecture": 4, "tutorial": 0, "practical": 0},
    "specializations": ["aiml"],
    "units": [{"number": 1, "title": "Regression", "hours": 12}],
}
SPECIALIZATIONS = [{"slug": "aiml", "name": "Artificial Intelligence and Machine Learning"}]
DEFAULT_COURSES = {
    3: [DATABASE_COURSE, DATABASE_LAB, OPERATING_SYSTEMS_COURSE],
    4: [MACHINE_LEARNING_COURSE],
}

PUBLISHED = {
    "status": "published",
    "reviewed_by": "Test Reviewer",
    "reviewed_on": datetime.date(2026, 12, 16),
}

PROCESS_BODY = """# Process

:::summary
A process is a program in execution.
:::

## What a process holds {#what-it-holds}

Code, data, a stack and *registers*.

## Process states {#states}

New, ready, running, waiting and terminated.
"""

CRITICAL_SECTION_BODY = """# Critical section

:::summary
The part of a program that touches shared data.
:::

## The problem {#problem}

Two processes updating a counter can lose an update.

:::example {#lost-update}
Both read 5, both write 6.
:::
"""

DEADLOCK_BODY = """# Deadlock

:::summary
A set of processes each waiting for a resource another one holds.
:::

## Necessary conditions {#necessary-conditions}

All four must hold at once.

### Mutual exclusion {#mutual-exclusion src=SRC_OS_002}

A resource is held by one process at a time.

### Hold and wait {#hold-and-wait}

A process holds one resource while asking for another.

:::confusion
## Deadlock vs starvation {#vs-starvation}

Starvation is waiting forever while others progress.
:::
"""


class FakeDiagramRenderer:
    """Stands in for the d2 tool in tests."""

    def __init__(self):
        self.sources: list[str] = []

    def render(self, source_text: str, label: str) -> str:
        if "syntax error" in source_text:
            raise ContentError(f"{label}: d2 could not render the diagram: syntax error")
        self.sources.append(source_text)
        return '<svg xmlns="http://www.w3.org/2000/svg"><style>.a{}</style></svg>'


def write_yaml(path: Path, data) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def write_content(
    content_directory: Path,
    courses_by_semester=None,
    specializations=SPECIALIZATIONS,
    programme_slug="btech-cse",
    programme_name="B.Tech Computer Science and Engineering",
    short_name="B.Tech CSE",
    semester_count=8,
    position=1,
    university_slug="upes",
    batch="2023-2027",
) -> Path:
    """Writes one programme folder; call again with another slug for a second programme."""
    if courses_by_semester is None:
        courses_by_semester = DEFAULT_COURSES
    university_directory = content_directory / "catalog" / university_slug
    write_yaml(
        university_directory / "university.yaml",
        {"name": f"{university_slug.upper()} University", "short_name": university_slug.upper()},
    )
    programme_directory = university_directory / programme_slug
    write_yaml(
        programme_directory / "programme.yaml",
        {
            "name": programme_name,
            "short_name": short_name,
            "batch": batch,
            "semesters": semester_count,
            "position": position,
            "specializations": specializations,
        },
    )
    for semester in range(1, semester_count + 1):
        write_yaml(
            programme_directory / f"semester-{semester}.yaml",
            {"semester": semester, "courses": courses_by_semester.get(semester, [])},
        )
    return content_directory


def write_concept(
    content_directory: Path,
    slug: str,
    body: str,
    subject_slug: str = "operating-systems",
    subject_id: str = "os",
    files: dict[str, str] | None = None,
    **front_matter,
) -> Path:
    header = {
        "id": f"{subject_id}.{slug}",
        "title": slug.replace("-", " ").capitalize(),
        "subject": subject_id,
        "sources": ["SRC_OS_001"],
        "review": PUBLISHED,
        **front_matter,
    }
    header = {key: value for key, value in header.items() if value is not None}
    folder = content_directory / "concepts" / subject_slug / slug
    folder.mkdir(parents=True, exist_ok=True)
    text = f"---\n{yaml.safe_dump(header, sort_keys=False)}---\n{body}"
    (folder / "index.md").write_text(text, encoding="utf-8")
    for file_name, file_text in (files or {}).items():
        (folder / file_name).write_text(file_text, encoding="utf-8")
    return folder


def write_library(content_directory: Path) -> Path:
    """A small Operating Systems library: three concepts, sources, resources, a collection."""
    write_yaml(
        content_directory / "domains" / "computer-science.yaml",
        {"title": "Computer Science", "position": 1},
    )
    write_yaml(
        content_directory / "subjects" / "operating-systems.yaml",
        {
            "id": "os",
            "title": "Operating Systems",
            "domain": "computer-science",
            "description": "How an operating system shares a computer.",
            "groups": [
                {"title": "Processes", "concepts": ["os.process"]},
                {"title": "Synchronization", "concepts": ["os.critical-section", "os.deadlock"]},
            ],
        },
    )
    write_yaml(
        content_directory / "sources" / "operating-systems.yaml",
        {
            "sources": [
                {
                    "id": "SRC_OS_001",
                    "title": "Operating Systems: Three Easy Pieces",
                    "type": "book",
                    "authors": ["Remzi H. Arpaci-Dusseau", "Andrea C. Arpaci-Dusseau"],
                    "url": "https://pages.cs.wisc.edu/~remzi/OSTEP/",
                    "access": "free",
                },
                {"id": "SRC_OS_002", "title": "Lecture notes", "type": "course"},
            ]
        },
    )
    write_yaml(
        content_directory / "resources" / "operating-systems.yaml",
        {
            "resources": [
                {
                    "id": "RES_SYNC_VIDEO",
                    "type": "video",
                    "title": "Synchronization explained",
                    "url": "https://example.com/sync",
                    "concepts": ["os.critical-section", "os.deadlock"],
                },
                {
                    "id": "RES_OS_BOOK",
                    "type": "book",
                    "title": "An OS book",
                    "url": "https://example.com/book",
                    "subjects": ["os"],
                },
            ]
        },
    )
    write_concept(content_directory, "process", PROCESS_BODY, aliases=["task"], title="Process")
    write_concept(
        content_directory,
        "critical-section",
        CRITICAL_SECTION_BODY,
        title="Critical section",
        requires=["os.process"],
    )
    write_concept(
        content_directory,
        "deadlock",
        DEADLOCK_BODY,
        title="Deadlock",
        aliases=["process deadlock"],
        requires=["os.process"],
        related=["os.critical-section"],
        artifacts=[
            {
                "file": "wait-for.d2",
                "title": "Wait-for graph",
                "alt": "Two processes each waiting for the other",
                "semantics": "P1 waits for P2 and P2 waits for P1, a cycle.",
                "after": "necessary-conditions",
            },
            {"file": "bankers.py", "title": "Safety check"},
        ],
        files={
            "wait-for.d2": "P1 -> P2\nP2 -> P1\n",
            "bankers.py": "def safe():\n    return True\n",
        },
    )
    write_yaml(
        content_directory / "collections" / "operating-systems" / "fundamentals.yaml",
        {
            "id": "os.fundamentals",
            "title": "OS fundamentals",
            "subject": "os",
            "concepts": ["os.process", "os.critical-section", "os.deadlock"],
        },
    )
    return content_directory


def write_overlay(content_directory: Path, units=None, **overrides) -> Path:
    if units is None:
        units = [
            {"number": 1, "title": "Processes", "concepts": ["os.process"]},
            {"number": 2, "concepts": ["os.critical-section", "os.deadlock"]},
        ]
    return write_yaml(
        content_directory / "overlays" / "upes" / "btech-cse-2023-27" / "operating-systems.yaml",
        {
            "id": "upes.btech-cse.2023-27.os",
            "university": "upes",
            "programme": "btech-cse",
            "batch": "2023-2027",
            "course": {"code": "CSEG2060", "title": "Operating Systems", "semester": 3},
            "units": units,
            **overrides,
        },
    )


def write_everything(content_directory: Path) -> Path:
    write_content(content_directory)
    write_library(content_directory)
    write_overlay(content_directory)
    return content_directory
