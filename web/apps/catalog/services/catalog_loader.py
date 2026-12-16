"""
Reading `content/catalog/` into plain data, with errors that name the file.

Each university has its own folder, and each of its programmes a folder inside
it; folder names are the addresses on the site (/u/<university>/<programme>/):

    <university>/university.yaml                 name and short name
    <university>/<programme>/programme.yaml      name, semesters and specializations
    <university>/<programme>/semester-<n>.yaml   the courses of semester n, with units
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml
from django.utils.text import slugify

from apps.catalog.exceptions import CatalogError
from apps.catalog.models import Course

UNIVERSITY_FILE_NAME = "university.yaml"
PROGRAMME_FILE_NAME = "programme.yaml"
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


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
class ProgrammeData:
    university_slug: str
    slug: str
    name: str
    short_name: str
    batch: str
    semester_count: int
    position: int
    specializations: tuple[SpecializationData, ...]
    courses: tuple[CourseData, ...]


@dataclass(frozen=True)
class UniversityData:
    slug: str
    name: str
    short_name: str
    position: int
    programmes: tuple[ProgrammeData, ...]


@dataclass(frozen=True)
class CatalogData:
    universities: tuple[UniversityData, ...]

    @property
    def programmes(self) -> tuple[ProgrammeData, ...]:
        return tuple(
            programme for university in self.universities for programme in university.programmes
        )

    @property
    def course_count(self) -> int:
        return sum(len(programme.courses) for programme in self.programmes)


class CatalogLoader:
    def __init__(self, catalog_directory: Path):
        self.catalog_directory = catalog_directory

    def load(self) -> CatalogData:
        if not self.catalog_directory.is_dir():
            raise CatalogError(f"{self.catalog_directory}: catalog folder not found")
        universities = [
            self._load_university(folder)
            for folder in sorted(self.catalog_directory.iterdir())
            if folder.is_dir()
        ]
        if not universities:
            raise CatalogError(f"{self.catalog_directory}: no university folders found")
        universities.sort(key=lambda university: (university.position, university.slug))
        return CatalogData(universities=tuple(universities))

    def _load_university(self, folder: Path) -> UniversityData:
        slug = folder.name
        if not SLUG_PATTERN.match(slug):
            raise CatalogError(f"{folder}: folder names use lowercase letters, digits and -")
        path = folder / UNIVERSITY_FILE_NAME
        document = self._read_yaml(path)
        try:
            name = document["name"]
        except KeyError as error:
            raise CatalogError(f"{path}: needs 'name'") from error
        programmes = [
            self._load_programme(programme_folder, slug)
            for programme_folder in sorted(folder.iterdir())
            if programme_folder.is_dir()
        ]
        if not programmes:
            raise CatalogError(f"{folder}: no programme folders found")
        programmes.sort(key=lambda programme: (programme.position, programme.slug))
        return UniversityData(
            slug=slug,
            name=name,
            short_name=document.get("short_name") or name,
            position=int(document.get("position") or 100),
            programmes=tuple(programmes),
        )

    def _load_programme(self, folder: Path, university_slug: str) -> ProgrammeData:
        slug = folder.name
        if not SLUG_PATTERN.match(slug):
            raise CatalogError(f"{folder}: folder names use lowercase letters, digits and -")
        path = folder / PROGRAMME_FILE_NAME
        document = self._read_yaml(path)
        try:
            semester_count = int(document["semesters"])
            name = document["name"]
            short_name = document.get("short_name") or name
            specializations = tuple(
                SpecializationData(slug=entry["slug"], name=entry["name"])
                for entry in document.get("specializations") or ()
            )
        except (KeyError, TypeError, ValueError) as error:
            raise CatalogError(
                f"{path}: needs 'name' and 'semesters', and every specialization "
                "needs a slug and a name"
            ) from error
        known_specialization_slugs = {specialization.slug for specialization in specializations}
        if len(known_specialization_slugs) != len(specializations):
            raise CatalogError(f"{path}: two specializations share a slug")
        courses = []
        for semester in range(1, semester_count + 1):
            courses.extend(self._load_semester(folder, semester, known_specialization_slugs))
        return ProgrammeData(
            university_slug=university_slug,
            slug=slug,
            name=name,
            short_name=short_name,
            batch=str(document.get("batch") or ""),
            semester_count=semester_count,
            position=int(document.get("position") or 100),
            specializations=specializations,
            courses=tuple(courses),
        )

    def _load_semester(self, folder: Path, semester: int, known_specialization_slugs: set[str]):
        path = folder / f"semester-{semester}.yaml"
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
