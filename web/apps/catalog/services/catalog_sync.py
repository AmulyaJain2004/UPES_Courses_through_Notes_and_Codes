"""Replacing the catalog tables with freshly loaded catalog data."""

from dataclasses import dataclass

from apps.catalog.models import Course, Programme, Specialization, Unit, University
from apps.catalog.services.catalog_loader import CatalogData


@dataclass(frozen=True)
class CatalogSyncSummary:
    university_count: int
    programme_count: int
    specialization_count: int
    course_count: int
    unit_count: int


class CatalogSynchronizer:
    """
    Rebuilds the catalog from scratch. The YAML is the source of truth, so a full
    replace is simpler and safer than diffing. Call inside a transaction.
    """

    def sync(self, catalog: CatalogData) -> CatalogSyncSummary:
        Unit.objects.all().delete()
        Course.objects.all().delete()
        Specialization.objects.all().delete()
        Programme.objects.all().delete()
        University.objects.all().delete()

        universities = University.objects.bulk_create(
            University(
                slug=data.slug, name=data.name, short_name=data.short_name, position=data.position
            )
            for data in catalog.universities
        )
        universities_by_slug = {university.slug: university for university in universities}
        programmes = Programme.objects.bulk_create(
            Programme(
                university=universities_by_slug[data.university_slug],
                slug=data.slug,
                name=data.name,
                short_name=data.short_name,
                batch=data.batch,
                semester_count=data.semester_count,
                position=data.position,
            )
            for data in catalog.programmes
        )
        pairs = list(zip(programmes, catalog.programmes, strict=True))

        specializations = Specialization.objects.bulk_create(
            Specialization(programme=programme, slug=item.slug, name=item.name, position=position)
            for programme, data in pairs
            for position, item in enumerate(data.specializations)
        )
        specializations_by_key = {
            (specialization.programme_id, specialization.slug): specialization
            for specialization in specializations
        }

        course_rows = [(programme, item) for programme, data in pairs for item in data.courses]
        courses = Course.objects.bulk_create(
            Course(
                programme=programme,
                semester=item.semester,
                slug=item.slug,
                code=item.code,
                name=item.name,
                kind=item.kind,
                credits=item.credits,
                lecture_hours=item.lecture_hours,
                tutorial_hours=item.tutorial_hours,
                practical_hours=item.practical_hours,
                position=position,
            )
            for position, (programme, item) in enumerate(course_rows)
        )
        course_specializations = Course.specializations.through
        course_specializations.objects.bulk_create(
            course_specializations(
                course=course,
                specialization=specializations_by_key[(programme.id, specialization_slug)],
            )
            for course, (programme, item) in zip(courses, course_rows, strict=True)
            for specialization_slug in item.specialization_slugs
        )
        units = Unit.objects.bulk_create(
            Unit(course=course, number=unit.number, title=unit.title, hours=unit.hours)
            for course, (_, item) in zip(courses, course_rows, strict=True)
            for unit in item.units
        )
        return CatalogSyncSummary(
            university_count=len(universities),
            programme_count=len(programmes),
            specialization_count=len(specializations),
            course_count=len(courses),
            unit_count=len(units),
        )
