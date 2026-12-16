from django.contrib.sitemaps import Sitemap

from apps.library.models import Collection, Concept, Subject


class SubjectSitemap(Sitemap):
    def items(self):
        return Subject.objects.all()


class ConceptSitemap(Sitemap):
    def items(self):
        return Concept.objects.select_related("subject").order_by("subject__position", "position")


class CollectionSitemap(Sitemap):
    def items(self):
        return Collection.objects.select_related("subject")
