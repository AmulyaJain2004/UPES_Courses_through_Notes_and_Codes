"""
Read-only catalog queries for views. Each function makes a fixed, small number
of queries however big the catalog grows; tests pin those numbers.

Every course URL contains its programme's slug, so courses are always loaded
with their programme joined in. Units link to notes through the reverse
one-to-one `note` (apps.notes).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from django.db.models import BooleanField, Count, ExpressionWrapper, Prefetch, Q

from apps.catalog.models import Course, Programme, Specialization, Unit, year_of_semester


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
class ProgrammeOverview:
    programme: Programme
    semesters: list[SemesterSummary] = field(default_factory=list)

    @property
    def years(self) -> list[tuple[int, list[SemesterSummary]]]:
        years: dict[int, list[SemesterSummary]] = {}
        for semester in self.semesters:
            years.setdefault(semester.year, []).append(semester)
        return sorted(years.items())

    @property
    def unit_count(self) -> int:
        return sum(semester.unit_count for semester in self.semesters)

    @property
    def noted_unit_count(self) -> int:
        return sum(semester.noted_unit_count for semester in self.semesters)


@dataclass(frozen=True)
class SpecializationGroup:
    specialization: Specialization
    courses: list[Course]


@dataclass(frozen=True)
class SemesterCourses:
    programme: Programme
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


def _specializations_with_programme():
    return Prefetch("specializations", queryset=Specialization.objects.select_related("programme"))


def _semester_summaries_by_programme(courses) -> dict[int, list[SemesterSummary]]:
    rows = (
        courses.values("programme_id", "semester")
        .annotate(
            course_count=Count("id", distinct=True),
            unit_count=Count("units", distinct=True),
            noted_unit_count=Count("units__note", distinct=True),
        )
        .order_by("programme_id", "semester")
    )
    summaries: dict[int, list[SemesterSummary]] = {}
    for row in rows:
        summaries.setdefault(row["programme_id"], []).append(
            SemesterSummary(
                number=row["semester"],
                course_count=row["course_count"],
                unit_count=row["unit_count"],
                noted_unit_count=row["noted_unit_count"],
            )
        )
    return summaries


def programme_overviews() -> list[ProgrammeOverview]:
    """Every programme with its semesters, for the home page."""
    summaries = _semester_summaries_by_programme(Course.objects.all())
    return [
        ProgrammeOverview(programme=programme, semesters=summaries.get(programme.id, []))
        for programme in Programme.objects.all()
    ]


def programme_overview(programme_slug: str) -> ProgrammeOverview | None:
    """One programme with its semesters and specializations."""
    programme = (
        Programme.objects.filter(slug=programme_slug).prefetch_related("specializations").first()
    )
    if programme is None:
        return None
    summaries = _semester_summaries_by_programme(Course.objects.filter(programme=programme))
    return ProgrammeOverview(programme=programme, semesters=summaries.get(programme.id, []))


def semester_courses(programme_slug: str, semester: int) -> SemesterCourses | None:
    courses = list(
        _with_unit_counts(Course.objects.filter(programme__slug=programme_slug, semester=semester))
        .select_related("programme")
        .prefetch_related(_specializations_with_programme())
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
        programme=courses[0].programme,
        number=semester,
        core_courses=core_courses,
        specialization_groups=sorted(
            groups.values(), key=lambda group: group.specialization.position
        ),
    )


def _course(programme_slug: str, semester: int, course_slug: str):
    return Course.objects.select_related("programme").filter(
        programme__slug=programme_slug, semester=semester, slug=course_slug
    )


def course_with_units(programme_slug: str, semester: int, course_slug: str) -> Course | None:
    return (
        _course(programme_slug, semester, course_slug)
        .prefetch_related(
            _specializations_with_programme(),
            Prefetch("units", queryset=_units_with_note_flag()),
        )
        .first()
    )


def course_with_notes(programme_slug: str, semester: int, course_slug: str) -> Course | None:
    """A course with every unit's note loaded, for the printable course page."""
    return (
        _course(programme_slug, semester, course_slug)
        .prefetch_related(Prefetch("units", queryset=Unit.objects.select_related("note")))
        .first()
    )


def unit_with_note(
    programme_slug: str, semester: int, course_slug: str, unit_number: int
) -> Unit | None:
    return (
        Unit.objects.select_related("course__programme", "note")
        .filter(
            course__programme__slug=programme_slug,
            course__semester=semester,
            course__slug=course_slug,
            number=unit_number,
        )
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


def specialization_with_courses(programme_slug: str, specialization_slug: str):
    specialization = (
        Specialization.objects.select_related("programme")
        .filter(programme__slug=programme_slug, slug=specialization_slug)
        .first()
    )
    if specialization is None:
        return None, []
    courses = list(_with_unit_counts(specialization.courses.select_related("programme")))
    return specialization, courses


def courses_with_notes() -> list[Course]:
    return list(
        Course.objects.select_related("programme").filter(units__note__isnull=False).distinct()
    )
