"""
University overlays: thin maps from a university course's units onto canonical
library concepts.

    content/overlays/<university>/<anything>/<course>.yaml

    id: upes.btech-cse.2023-27.os
    university: upes
    programme: btech-cse
    batch: 2023-2027                 # optional; must match the programme's batch
    course:
      code: CSEG2060
      title: Operating Systems
      semester: 3
    units:
      - number: 2
        title: Process and Thread Management   # optional; must match the catalog
        concepts: [os.process]

An overlay holds ids only, never explanations: unit pages are ordered routes
into the canonical concept pages.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from apps.catalog.models import Course, Overlay, OverlayConcept, Unit
from apps.catalog.services.catalog_loader import CatalogData, CourseData
from apps.core.exceptions import ContentError
from apps.library.ir import LibraryIR
from apps.library.services import documents

OVERLAY_FIELDS = {"id", "university", "programme", "course", "units"}
OPTIONAL_OVERLAY_FIELDS = {"batch"}
COURSE_FIELDS = {"code", "title", "semester"}
UNIT_FIELDS = {"number", "concepts"}
OPTIONAL_UNIT_FIELDS = {"title"}


@dataclass(frozen=True)
class OverlayUnitIR:
    number: int
    title: str
    concept_ids: tuple[str, ...]


@dataclass(frozen=True)
class OverlayIR:
    id: str
    university_slug: str
    programme_slug: str
    batch: str
    course_code: str
    course_title: str
    semester: int
    units: tuple[OverlayUnitIR, ...]
    source_path: str

    @property
    def concept_ids(self) -> set[str]:
        return {concept_id for unit in self.units for concept_id in unit.concept_ids}


class OverlayLoader:
    def __init__(self, content_directory: Path):
        self.content_directory = content_directory
        self.overlay_directory = content_directory / "overlays"

    def load(self) -> tuple[OverlayIR, ...]:
        if not self.overlay_directory.is_dir():
            return ()
        overlays, problems = [], []
        for path in sorted(self.overlay_directory.rglob("*.yaml")):
            label = path.relative_to(self.content_directory).as_posix()
            try:
                overlays.append(self._read(path, label))
            except ContentError as error:
                problems.extend(error.problems)
        if problems:
            raise ContentError(problems)
        return tuple(overlays)

    def _read(self, path: Path, label: str) -> OverlayIR:
        document = documents.read_yaml(path, label)
        documents.check_keys(document, label, OVERLAY_FIELDS, OPTIONAL_OVERLAY_FIELDS)
        university_slug = str(document["university"])
        if path.relative_to(self.overlay_directory).parts[0] != university_slug:
            raise ContentError(
                f"{label}: keep overlays for {university_slug!r} under overlays/{university_slug}/"
            )
        course = document["course"]
        documents.check_keys(course, f"{label}: course", COURSE_FIELDS)
        if not isinstance(document["units"], list):
            raise ContentError(f"{label}: 'units' must be a list")
        units = []
        for index, entry in enumerate(document["units"]):
            unit_label = f"{label}: units[{index}]"
            documents.check_keys(entry, unit_label, UNIT_FIELDS, OPTIONAL_UNIT_FIELDS)
            if not isinstance(entry["number"], int):
                raise ContentError(f"{unit_label}: number must be a whole number")
            units.append(
                OverlayUnitIR(
                    number=entry["number"],
                    title=documents.text(entry.get("title"), unit_label, "title"),
                    concept_ids=documents.string_list(entry["concepts"], unit_label, "concepts"),
                )
            )
        if not isinstance(course["semester"], int):
            raise ContentError(f"{label}: course semester must be a number")
        return OverlayIR(
            id=str(document["id"]),
            university_slug=university_slug,
            programme_slug=str(document["programme"]),
            batch=documents.text(document.get("batch"), label, "batch"),
            course_code=str(course["code"]),
            course_title=documents.text(course["title"], label, "title"),
            semester=course["semester"],
            units=tuple(units),
            source_path=label,
        )


class OverlayValidator:
    """Checks overlays against the loaded catalog and library."""

    def validate(
        self, overlays: tuple[OverlayIR, ...], catalog: CatalogData, library: LibraryIR
    ) -> list[str]:
        concepts = library.concepts_by_id()
        problems = []
        ids = Counter(overlay.id for overlay in overlays)
        courses_seen: dict[tuple, str] = {}
        for overlay in overlays:
            label = overlay.source_path
            if ids[overlay.id] > 1:
                problems.append(f"{label}: overlay id {overlay.id!r} is used twice")
            course = self._course(overlay, catalog, problems)
            if course is None:
                continue
            key = (overlay.university_slug, overlay.programme_slug, course.semester, course.slug)
            if key in courses_seen:
                problems.append(f"{label}: {courses_seen[key]} already maps this course")
            courses_seen[key] = label
            units = {unit.number: unit for unit in course.units}
            numbers = Counter(unit.number for unit in overlay.units)
            for unit in overlay.units:
                unit_label = f"{label}: unit {unit.number}"
                if numbers[unit.number] > 1:
                    problems.append(f"{unit_label} is listed twice")
                catalog_unit = units.get(unit.number)
                if catalog_unit is None:
                    problems.append(f"{unit_label} is not a unit of {course.name}")
                elif unit.title and unit.title != catalog_unit.title:
                    problems.append(
                        f"{unit_label}: title {unit.title!r} does not match the catalog "
                        f"({catalog_unit.title!r})"
                    )
                if not unit.concept_ids:
                    problems.append(f"{unit_label} lists no concepts")
                for concept_id, count in Counter(unit.concept_ids).items():
                    concept = concepts.get(concept_id)
                    if concept is None:
                        problems.append(f"{unit_label}: {concept_id!r} is not a concept")
                    elif not concept.is_published:
                        problems.append(f"{unit_label}: {concept_id!r} is not published yet")
                    if count > 1:
                        problems.append(f"{unit_label}: {concept_id!r} is listed twice")
        return problems

    @staticmethod
    def _course(overlay: OverlayIR, catalog: CatalogData, problems: list[str]):
        label = overlay.source_path
        programme = next(
            (
                programme
                for programme in catalog.programmes
                if programme.university_slug == overlay.university_slug
                and programme.slug == overlay.programme_slug
            ),
            None,
        )
        if programme is None:
            problems.append(
                f"{label}: no programme {overlay.programme_slug!r} at "
                f"university {overlay.university_slug!r} in catalog/"
            )
            return None
        if overlay.batch and overlay.batch != programme.batch:
            problems.append(
                f"{label}: batch {overlay.batch!r} does not match the programme's "
                f"({programme.batch!r})"
            )
        matches: list[CourseData] = [
            course
            for course in programme.courses
            if course.code == overlay.course_code and course.semester == overlay.semester
        ]
        if not matches:
            problems.append(
                f"{label}: no course {overlay.course_code} in semester {overlay.semester} "
                f"of {programme.short_name}"
            )
            return None
        course = matches[0]
        if course.name != overlay.course_title:
            problems.append(
                f"{label}: course title {overlay.course_title!r} does not match the catalog "
                f"({course.name!r})"
            )
        return course


class OverlaySynchronizer:
    """Rebuilds every overlay. Run after the catalog and library syncs."""

    def sync(self, overlays: tuple[OverlayIR, ...]) -> int:
        Overlay.objects.all().delete()
        if not overlays:
            return 0
        courses = {
            (
                course.programme.university.slug,
                course.programme.slug,
                course.semester,
                course.code,
            ): course
            for course in Course.objects.select_related("programme__university")
        }
        units = {
            (unit.course_id, unit.number): unit
            for unit in Unit.objects.filter(course__in=courses.values())
        }
        rows = []
        for overlay in overlays:
            course = courses[
                (
                    overlay.university_slug,
                    overlay.programme_slug,
                    overlay.semester,
                    overlay.course_code,
                )
            ]
            record = Overlay.objects.create(
                id=overlay.id, course=course, source_path=overlay.source_path
            )
            rows.extend(
                OverlayConcept(
                    overlay=record,
                    unit=units[(course.id, unit.number)],
                    concept_id=concept_id,
                    position=position,
                )
                for unit in overlay.units
                for position, concept_id in enumerate(unit.concept_ids)
            )
        OverlayConcept.objects.bulk_create(rows)
        return len(overlays)
