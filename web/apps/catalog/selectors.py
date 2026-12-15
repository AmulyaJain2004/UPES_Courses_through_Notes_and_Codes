"""
Read-only catalog queries for views. Each function makes a fixed, small number
of queries however big the catalog grows; tests pin those numbers.

Units link to notes through the reverse one-to-one `note` (apps.notes).
"""

from __future__ import annotations

from dataclasses import dataclass

from django.db.models import BooleanField, Count, ExpressionWrapper, Prefetch, Q

from apps.catalog.models import Course, Specialization, Unit, year_of_semester


@dataclass(frozen=True)
class SemesterSummary:
    number: int
    course_count: int
    unit_count: int
    noted_unit_count: int

    @property
    def year(self) -> int:
        return year_of_semester(self.number)


@dataclass(frozen=True)
class SpecializationGroup:
    specialization: Specialization
    courses: list[Course]


@dataclass(frozen=True)
class SemesterCourses:
    number: int
    core_courses: list[Course]
    specialization_groups: list[SpecializationGroup]

    @property
    def year(self) -> int:
        return year_of_semester(self.number)


def _with_unit_counts(courses):
    return courses.annotate(
        unit_count=Count("units", distinct=True),
        noted_unit_count=Count("units__note", distinct=True),
    )


def _units_with_note_flag():
    return Unit.objects.annotate(
        has_note=ExpressionWrapper(Q(note__isnull=False), output_field=BooleanField())
    )


def semester_summaries() -> list[SemesterSummary]:
    rows = (
        Course.objects.values("semester")
        .annotate(
            course_count=Count("id", distinct=True),
            unit_count=Count("units", distinct=True),
            noted_unit_count=Count("units__note", distinct=True),
        )
        .order_by("semester")
    )
    return [
        SemesterSummary(
            number=row["semester"],
            course_count=row["course_count"],
            unit_count=row["unit_count"],
            noted_unit_count=row["noted_unit_count"],
        )
        for row in rows
    ]


def all_specializations() -> list[Specialization]:
    return list(Specialization.objects.all())


def semester_courses(semester: int) -> SemesterCourses | None:
    courses = list(
        _with_unit_counts(Course.objects.filter(semester=semester)).prefetch_related(
            "specializations"
        )
    )
    if not courses:
        return None
    groups: dict[int, SpecializationGroup] = {}
    core_courses = []
    for course in courses:
        specializations = list(course.specializations.all())
        if not specializations:
            core_courses.append(course)
        for specialization in specializations:
            groups.setdefault(
                specialization.id, SpecializationGroup(specialization=specialization, courses=[])
            ).courses.append(course)
    return SemesterCourses(
        number=semester,
        core_courses=core_courses,
        specialization_groups=sorted(
            groups.values(), key=lambda group: group.specialization.position
        ),
    )


def course_with_units(semester: int, course_slug: str) -> Course | None:
    return (
        Course.objects.filter(semester=semester, slug=course_slug)
        .prefetch_related("specializations", Prefetch("units", queryset=_units_with_note_flag()))
        .first()
    )


def course_with_notes(semester: int, course_slug: str) -> Course | None:
    """A course with every unit's note loaded, for the printable course page."""
    return (
        Course.objects.filter(semester=semester, slug=course_slug)
        .prefetch_related(Prefetch("units", queryset=Unit.objects.select_related("note")))
        .first()
    )


def unit_with_note(semester: int, course_slug: str, unit_number: int) -> Unit | None:
    return (
        Unit.objects.select_related("course", "note")
        .filter(course__semester=semester, course__slug=course_slug, number=unit_number)
        .first()
    )


def sibling_units(unit: Unit) -> tuple[Unit | None, Unit | None]:
    """The units before and after `unit` in its course."""
    siblings = list(
        Unit.objects.filter(course=unit.course, number__in=[unit.number - 1, unit.number + 1])
    )
    for sibling in siblings:
        sibling.course = unit.course
    by_number = {sibling.number: sibling for sibling in siblings}
    return by_number.get(unit.number - 1), by_number.get(unit.number + 1)


def specialization_with_courses(specialization_slug: str):
    specialization = Specialization.objects.filter(slug=specialization_slug).first()
    if specialization is None:
        return None, []
    courses = list(_with_unit_counts(specialization.courses.all()))
    return specialization, courses


def courses_with_notes() -> list[Course]:
    return list(Course.objects.filter(units__note__isnull=False).distinct())
