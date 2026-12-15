"""
Reading `content/catalog/` into plain data, with errors that name the file.

    programme.yaml       the programme and its specializations
    semester-<n>.yaml    the courses of semester n, each with its units
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml
from django.utils.text import slugify

from apps.catalog.exceptions import CatalogError
from apps.catalog.models import SEMESTER_COUNT, Course

PROGRAMME_FILE_NAME = "programme.yaml"


@dataclass(frozen=True)
class SpecializationData:
    slug: str
    name: str


@dataclass(frozen=True)
class UnitData:
    number: int
    title: str
    hours: int


@dataclass(frozen=True)
class CourseData:
    semester: int
    slug: str
    code: str
    name: str
    kind: str
    credits: int
    lecture_hours: int
    tutorial_hours: int
    practical_hours: int
    specialization_slugs: tuple[str, ...]
    units: tuple[UnitData, ...]


@dataclass(frozen=True)
class CatalogData:
    specializations: tuple[SpecializationData, ...]
    courses: tuple[CourseData, ...]


class CatalogLoader:
    def __init__(self, catalog_directory: Path):
        self.catalog_directory = catalog_directory

    def load(self) -> CatalogData:
        specializations = self._load_specializations()
        known_specialization_slugs = {specialization.slug for specialization in specializations}
        courses = []
        for semester in range(1, SEMESTER_COUNT + 1):
            courses.extend(self._load_semester(semester, known_specialization_slugs))
        return CatalogData(specializations=tuple(specializations), courses=tuple(courses))

    def _load_specializations(self) -> list[SpecializationData]:
        path = self.catalog_directory / PROGRAMME_FILE_NAME
        document = self._read_yaml(path)
        try:
            return [
                SpecializationData(slug=entry["slug"], name=entry["name"])
                for entry in document["specializations"]
            ]
        except (KeyError, TypeError) as error:
            raise CatalogError(f"{path}: every specialization needs a slug and a name") from error

    def _load_semester(self, semester: int, known_specialization_slugs: set[str]):
        path = self.catalog_directory / f"semester-{semester}.yaml"
        document = self._read_yaml(path)
        if document.get("semester") != semester:
            raise CatalogError(f"{path}: expected 'semester: {semester}'")
        seen_slugs = set()
        for entry in document.get("courses") or []:
            course = self._parse_course(path, semester, entry, known_specialization_slugs)
            if course.slug in seen_slugs:
                raise CatalogError(f"{path}: two courses are both named {course.name!r}")
            seen_slugs.add(course.slug)
            yield course

    @staticmethod
    def _parse_course(path, semester, entry, known_specialization_slugs) -> CourseData:
        try:
            weekly_hours = entry["hours_per_week"]
            course = CourseData(
                semester=semester,
                slug=slugify(entry["name"]),
                code=str(entry["code"]),
                name=entry["name"],
                kind=entry["kind"],
                credits=int(entry["credits"]),
                lecture_hours=int(weekly_hours["lecture"]),
                tutorial_hours=int(weekly_hours["tutorial"]),
                practical_hours=int(weekly_hours["practical"]),
                specialization_slugs=tuple(entry.get("specializations") or ()),
                units=tuple(
                    UnitData(
                        number=int(unit["number"]), title=unit["title"], hours=int(unit["hours"])
                    )
                    for unit in entry.get("units") or ()
                ),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise CatalogError(f"{path}: course {entry!r} is missing or has a bad field") from error

        if course.kind not in Course.Kind.values:
            raise CatalogError(f"{path}: {course.name}: unknown kind {course.kind!r}")
        unknown_slugs = set(course.specialization_slugs) - known_specialization_slugs
        if unknown_slugs:
            raise CatalogError(f"{path}: {course.name}: unknown specializations {unknown_slugs}")
        unit_numbers = [unit.number for unit in course.units]
        if unit_numbers != list(range(1, len(unit_numbers) + 1)):
            raise CatalogError(f"{path}: {course.name}: units must be numbered 1, 2, 3, ...")
        return course

    @staticmethod
    def _read_yaml(path: Path) -> dict:
        try:
            document = yaml.safe_load(path.read_text(encoding="utf-8"))
        except FileNotFoundError as error:
            raise CatalogError(f"{path}: file not found") from error
        except yaml.YAMLError as error:
            raise CatalogError(f"{path}: invalid YAML: {error}") from error
        if not isinstance(document, dict):
            raise CatalogError(f"{path}: expected a mapping at the top level")
        return document
