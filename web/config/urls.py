from django.conf import settings
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from config.sitemaps import SITEMAPS

urlpatterns = [
    path("", include("apps.core.urls")),
    path("", include("apps.pages.urls")),
    path("contact/", include("apps.contact.urls")),
    path("search/", include("apps.search.urls")),
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS}, name="sitemap"),
    path(settings.ADMIN_URL_PATH, admin.site.urls),
    # Last: programme slugs live at the top level (/btech-cse/).
    path("", include("apps.catalog.urls")),
]
