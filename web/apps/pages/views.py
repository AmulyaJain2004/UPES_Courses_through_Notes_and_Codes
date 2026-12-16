"""Pages that are not owned by one content area."""

from django.views.generic import TemplateView

from apps.catalog.selectors import universities_with_programmes
from apps.core.caching import cached_page
from apps.library.selectors import domains_with_subjects


@cached_page
class HomeView(TemplateView):
    """The library's subjects first, then university curricula."""

    template_name = "pages/home.html"

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            domains=domains_with_subjects(),
            universities=universities_with_programmes(),
            **kwargs,
        )


@cached_page
class AboutView(TemplateView):
    template_name = "pages/about.html"
