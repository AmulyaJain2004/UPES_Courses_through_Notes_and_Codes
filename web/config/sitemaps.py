"""Every sitemap section. The static site builder exports the same pages."""

from apps.catalog.sitemaps import (
    CourseSitemap,
    ProgrammeSitemap,
    SemesterSitemap,
    SpecializationSitemap,
    UnitSitemap,
)
from apps.core.sitemaps import StaticPagesSitemap

SITEMAPS = {
    "pages": StaticPagesSitemap,
    "programmes": ProgrammeSitemap,
    "semesters": SemesterSitemap,
    "specializations": SpecializationSitemap,
    "courses": CourseSitemap,
    "units": UnitSitemap,
}
