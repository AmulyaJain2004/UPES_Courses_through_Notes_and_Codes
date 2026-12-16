from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.catalog.models import Course, Programme, Specialization, Unit, University


class UniversitySitemap(Sitemap):
    def items(self):
        return University.objects.all()


class ProgrammeSitemap(Sitemap):
    def items(self):
        return Programme.objects.select_related("university")


class SemesterSitemap(Sitemap):
    def items(self):
        return list(
            Course.objects.values_list("programme__university__slug", "programme__slug", "semester")
            .distinct()
            .order_by("programme__university__position", "programme__position", "semester")
        )

    def location(self, item):
        university_slug, programme_slug, semester = item
        return reverse(
            "catalog:semester",
            kwargs={
                "university_slug": university_slug,
                "programme_slug": programme_slug,
                "semester": semester,
            },
        )


class CourseSitemap(Sitemap):
    def items(self):
        return Course.objects.select_related("programme__university")


class UnitSitemap(Sitemap):
    def items(self):
        return Unit.objects.select_related("course__programme__university").order_by(
            "course", "number"
        )


class SpecializationSitemap(Sitemap):
    def items(self):
        return Specialization.objects.select_related("programme__university")
