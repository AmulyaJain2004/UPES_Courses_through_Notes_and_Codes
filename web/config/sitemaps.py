"""Every sitemap section. The static site builder exports the same pages."""

from apps.catalog.sitemaps import (
    CourseSitemap,
    ProgrammeSitemap,
    SemesterSitemap,
    SpecializationSitemap,
    UnitSitemap,
    UniversitySitemap,
)
from apps.core.sitemaps import StaticPagesSitemap
from apps.library.sitemaps import CollectionSitemap, ConceptSitemap, SubjectSitemap

SITEMAPS = {
    "pages": StaticPagesSitemap,
    "subjects": SubjectSitemap,
    "concepts": ConceptSitemap,
    "collections": CollectionSitemap,
    "universities": UniversitySitemap,
    "programmes": ProgrammeSitemap,
    "semesters": SemesterSitemap,
    "specializations": SpecializationSitemap,
    "courses": CourseSitemap,
    "units": UnitSitemap,
}
