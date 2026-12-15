"""Test runs: fast, isolated, no network."""

from .base import *

SECRET_KEY = "test-only-secret-key"
ALLOWED_HOSTS = ["testserver"]
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
DEFAULT_FROM_EMAIL = "site@example.com"
CONTACT_NOTIFICATION_EMAIL = "owner@example.com"
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
NUM_PROXIES = 1

# Serve static files straight from the app folders; no collectstatic needed.
WHITENOISE_USE_FINDERS = True
WHITENOISE_AUTOREFRESH = True

# Tests trigger errors on purpose; keep their log lines out of the output.
LOGGING = {**LOGGING, "root": {**LOGGING["root"], "level": "CRITICAL"}}
