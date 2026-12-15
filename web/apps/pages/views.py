"""Pages whose content lives in their templates. Cached, since they never vary per visitor."""

from django.conf import settings
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.generic import TemplateView


def cached_page(view_class):
    return method_decorator(cache_page(settings.PAGE_CACHE_SECONDS), name="dispatch")(view_class)


@cached_page
class HomeView(TemplateView):
    template_name = "pages/home.html"


@cached_page
class AboutView(TemplateView):
    template_name = "pages/about.html"
