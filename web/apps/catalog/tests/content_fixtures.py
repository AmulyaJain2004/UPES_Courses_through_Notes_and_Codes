"""Writes small, valid content folders for tests."""

from pathlib import Path

import yaml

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


def write_content(
    content_directory: Path,
    courses_by_semester=None,
    specializations=SPECIALIZATIONS,
    programme_slug="btech-cse",
    programme_name="B.Tech Computer Science and Engineering",
    short_name="B.Tech CSE",
    semester_count=8,
    position=1,
) -> Path:
    """Writes one programme folder; call again with another slug for a second programme."""
    if courses_by_semester is None:
        courses_by_semester = {3: [DATABASE_COURSE, DATABASE_LAB], 4: [MACHINE_LEARNING_COURSE]}
    programme_directory = content_directory / "catalog" / programme_slug
    programme_directory.mkdir(parents=True, exist_ok=True)
    _write_yaml(
        programme_directory / "programme.yaml",
        {
            "name": programme_name,
            "short_name": short_name,
            "semesters": semester_count,
            "position": position,
            "specializations": specializations,
        },
    )
    for semester in range(1, semester_count + 1):
        _write_yaml(
            programme_directory / f"semester-{semester}.yaml",
            {"semester": semester, "courses": courses_by_semester.get(semester, [])},
        )
    return content_directory


def write_note(content_directory: Path, relative_path: str, body: str, header: str = None):
    header = header if header is not None else "authors: [Test Author]\nupdated: 2026-12-15\n"
    note_path = content_directory / "notes" / relative_path
    note_path.parent.mkdir(parents=True, exist_ok=True)
    note_path.write_text(f"---\n{header}---\n{body}", encoding="utf-8")
    return note_path


def _write_yaml(path: Path, data) -> None:
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
