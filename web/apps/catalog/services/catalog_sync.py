"""Replacing the catalog tables with freshly loaded catalog data."""

from dataclasses import dataclass

from apps.catalog.models import Course, Specialization, Unit
from apps.catalog.services.catalog_loader import CatalogData


@dataclass(frozen=True)
class CatalogSyncSummary:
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

        specializations_by_slug = {
            specialization.slug: specialization
            for specialization in Specialization.objects.bulk_create(
                Specialization(slug=data.slug, name=data.name, position=position)
                for position, data in enumerate(catalog.specializations)
            )
        }
        courses = Course.objects.bulk_create(
            Course(
                semester=data.semester,
                slug=data.slug,
                code=data.code,
                name=data.name,
                kind=data.kind,
                credits=data.credits,
                lecture_hours=data.lecture_hours,
                tutorial_hours=data.tutorial_hours,
                practical_hours=data.practical_hours,
                position=position,
            )
            for position, data in enumerate(catalog.courses)
        )
        course_specializations = Course.specializations.through
        course_specializations.objects.bulk_create(
            course_specializations(
                course=course, specialization=specializations_by_slug[specialization_slug]
            )
            for course, data in zip(courses, catalog.courses, strict=True)
            for specialization_slug in data.specialization_slugs
        )
        units = Unit.objects.bulk_create(
            Unit(course=course, number=unit.number, title=unit.title, hours=unit.hours)
            for course, data in zip(courses, catalog.courses, strict=True)
            for unit in data.units
        )
        return CatalogSyncSummary(
            specialization_count=len(specializations_by_slug),
            course_count=len(courses),
            unit_count=len(units),
        )
