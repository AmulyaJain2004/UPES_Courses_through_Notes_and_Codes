from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.catalog.models import Course, Programme, Specialization, Unit


class ProgrammeSitemap(Sitemap):
    def items(self):
        return Programme.objects.all()


class SemesterSitemap(Sitemap):
    def items(self):
        return list(
            Course.objects.values_list("programme__slug", "semester")
            .distinct()
            .order_by("programme__position", "semester")
        )

    def location(self, item):
        programme_slug, semester = item
        return reverse(
            "catalog:semester", kwargs={"programme_slug": programme_slug, "semester": semester}
        )


class CourseSitemap(Sitemap):
    def items(self):
        return Course.objects.select_related("programme")


class UnitSitemap(Sitemap):
    def items(self):
        return Unit.objects.select_related("course__programme").order_by("course", "number")


class SpecializationSitemap(Sitemap):
    def items(self):
        return Specialization.objects.select_related("programme")
