from django.conf import settings
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page


def cached_page(view_class):
    """Cache a class-based view's whole response for PAGE_CACHE_SECONDS."""
    return method_decorator(cache_page(settings.PAGE_CACHE_SECONDS), name="dispatch")(view_class)
