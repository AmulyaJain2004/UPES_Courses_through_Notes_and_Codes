"""
Static site builds (`manage.py build_static_site`): a throwaway SQLite file,
no caching, hashed static files, and the public host as the only allowed host.
"""

from urllib.parse import urlsplit

from .base import *

SECRET_KEY = env("SECRET_KEY", default="static-site-build-only-never-serves-requests")
ALLOWED_HOSTS = [urlsplit(PUBLIC_SITE_URL).hostname]
DATABASES = {
    "default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "build.sqlite3"}
}
CACHES = {"default": {"BACKEND": "django.core.cache.backends.dummy.DummyCache"}}
STORAGES = {
    **STORAGES,
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
