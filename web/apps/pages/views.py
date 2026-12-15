"""Pages whose content lives in their templates."""

from django.views.generic import TemplateView

from apps.core.caching import cached_page


@cached_page
class AboutView(TemplateView):
    template_name = "pages/about.html"
