from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class StaticPagesSitemap(Sitemap):
    """Pages that exist regardless of content."""

    changefreq = "monthly"

    def items(self):
        return [
            "pages:home",
            "library:subjects",
            "catalog:universities",
            "pages:about",
            "contact:form",
        ]

    def location(self, url_name):
        return reverse(url_name)
