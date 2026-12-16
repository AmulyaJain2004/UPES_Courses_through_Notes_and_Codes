"""
Read-only catalog queries for views. Each function makes a fixed, small number
of queries however big the catalog grows; tests pin those numbers.

Every course URL contains its university and programme slugs, so courses are
always loaded with both joined in. A unit is "mapped" when an overlay routes it
to library concepts.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from django.db.models import Count, Prefetch, Q

from apps.catalog.models import (
    Course,
    OverlayConcept,
    Programme,
    Specialization,
    Unit,
    University,
    year_of_semester,
)

PROGRAMME_JOIN = "programme__university"
COURSE_JOIN = "course__programme__university"


@dataclass(frozen=True)
class SemesterSummary:
    number: int
    course_count: int
    unit_count: int
    mapped_unit_count: int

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
    def mapped_unit_count(self) -> int:
        return sum(semester.mapped_unit_count for semester in self.semesters)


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


@dataclass(frozen=True)
class UnitRoute:
    """A unit and the ordered canonical concepts its overlay routes to."""

    unit: Unit
    concepts: list = field(default_factory=list)


MAPPED_UNITS = Count("units", filter=Q(units__overlay_concepts__isnull=False), distinct=True)


def _with_unit_counts(courses):
    return courses.annotate(
        unit_count=Count("units", distinct=True), mapped_unit_count=MAPPED_UNITS
    )


def _specializations_with_programme():
    return Prefetch(
        "specializations", queryset=Specialization.objects.select_related(PROGRAMME_JOIN)
    )


def _overlay_entries():
    return Prefetch(
        "overlay_concepts", queryset=OverlayConcept.objects.select_related("concept__subject")
    )


def _semester_summaries_by_programme(courses) -> dict[int, list[SemesterSummary]]:
    rows = (
        courses.values("programme_id", "semester")
        .annotate(
            course_count=Count("id", distinct=True),
            unit_count=Count("units", distinct=True),
            mapped_unit_count=MAPPED_UNITS,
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
                mapped_unit_count=row["mapped_unit_count"],
            )
        )
    return summaries


def universities_with_programmes() -> list[University]:
    return list(University.objects.prefetch_related("programmes"))


def university_overview(university_slug: str):
    """A university and the overview of each of its programmes."""
    university = University.objects.filter(slug=university_slug).first()
    if university is None:
        return None, []
    programmes = list(university.programmes.all())
    for programme in programmes:
        programme.university = university
    summaries = _semester_summaries_by_programme(Course.objects.filter(programme__in=programmes))
    return university, [
        ProgrammeOverview(programme=programme, semesters=summaries.get(programme.id, []))
        for programme in programmes
    ]


def programme_overview(university_slug: str, programme_slug: str) -> ProgrammeOverview | None:
    """One programme with its semesters and specializations."""
    programme = (
        Programme.objects.select_related("university")
        .filter(university__slug=university_slug, slug=programme_slug)
        .prefetch_related("specializations")
        .first()
    )
    if programme is None:
        return None
    for specialization in programme.specializations.all():
        specialization.programme = programme
    summaries = _semester_summaries_by_programme(Course.objects.filter(programme=programme))
    return ProgrammeOverview(programme=programme, semesters=summaries.get(programme.id, []))


def _programme_courses(university_slug: str, programme_slug: str):
    return Course.objects.select_related(PROGRAMME_JOIN).filter(
        programme__university__slug=university_slug, programme__slug=programme_slug
    )


def semester_courses(university_slug: str, programme_slug: str, semester: int):
    courses = list(
        _with_unit_counts(
            _programme_courses(university_slug, programme_slug).filter(semester=semester)
        ).prefetch_related(_specializations_with_programme())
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


def _course(university_slug, programme_slug, semester, course_slug):
    return _programme_courses(university_slug, programme_slug).filter(
        semester=semester, slug=course_slug
    )


def course_with_routes(university_slug, programme_slug, semester, course_slug):
    """A course and each unit's concept route."""
    course = (
        _course(university_slug, programme_slug, semester, course_slug)
        .prefetch_related(
            _specializations_with_programme(),
            Prefetch("units", queryset=Unit.objects.prefetch_related(_overlay_entries())),
        )
        .first()
    )
    if course is None:
        return None, []
    routes = []
    for unit in course.units.all():
        unit.course = course
        routes.append(
            UnitRoute(unit=unit, concepts=[entry.concept for entry in unit.overlay_concepts.all()])
        )
    return course, routes


def unit_route(university_slug, programme_slug, semester, course_slug, unit_number):
    unit = (
        Unit.objects.select_related(COURSE_JOIN)
        .prefetch_related(_overlay_entries())
        .filter(
            course__programme__university__slug=university_slug,
            course__programme__slug=programme_slug,
            course__semester=semester,
            course__slug=course_slug,
            number=unit_number,
        )
        .first()
    )
    if unit is None:
        return None
    return UnitRoute(unit=unit, concepts=[entry.concept for entry in unit.overlay_concepts.all()])


def sibling_units(unit: Unit) -> tuple[Unit | None, Unit | None]:
    """The units before and after `unit` in its course."""
    siblings = list(
        Unit.objects.filter(course=unit.course, number__in=[unit.number - 1, unit.number + 1])
    )
    for sibling in siblings:
        sibling.course = unit.course
    by_number = {sibling.number: sibling for sibling in siblings}
    return by_number.get(unit.number - 1), by_number.get(unit.number + 1)


def specialization_with_courses(university_slug, programme_slug, specialization_slug):
    specialization = (
        Specialization.objects.select_related(PROGRAMME_JOIN)
        .filter(
            programme__university__slug=university_slug,
            programme__slug=programme_slug,
            slug=specialization_slug,
        )
        .first()
    )
    if specialization is None:
        return None, []
    courses = list(_with_unit_counts(specialization.courses.select_related(PROGRAMME_JOIN)))
    return specialization, courses


def mapped_courses() -> list[Course]:
    """Courses with an overlay, which get a printable page."""
    return list(Course.objects.select_related(PROGRAMME_JOIN).filter(overlay__isnull=False))


def curricula_for_concept(concept_id: str) -> list[OverlayConcept]:
    """Where a concept appears in university curricula, for its concept page."""
    return list(
        OverlayConcept.objects.filter(concept_id=concept_id)
        .select_related(f"unit__{COURSE_JOIN}")
        .order_by("unit__course__programme__university__position", "unit__course__semester")
    )
