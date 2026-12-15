from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.catalog.models import Course, Specialization, Unit


class SemesterSitemap(Sitemap):
    def items(self):
        return list(Course.objects.values_list("semester", flat=True).distinct().order_by())

    def location(self, semester):
        return reverse("catalog:semester", kwargs={"semester": semester})


class CourseSitemap(Sitemap):
    def items(self):
        return Course.objects.all()


class UnitSitemap(Sitemap):
    def items(self):
        return Unit.objects.select_related("course")


class SpecializationSitemap(Sitemap):
    def items(self):
        return Specialization.objects.all()
