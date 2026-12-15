"""Local development: debug on, emails printed to the console."""

from .base import *

DEBUG = True
SECRET_KEY = env("SECRET_KEY", default="dev-only-insecure-key-never-use-in-production")
ALLOWED_HOSTS = [*ALLOWED_HOSTS, "localhost", "127.0.0.1"]
EMAIL_BACKEND = env("EMAIL_BACKEND", default="django.core.mail.backends.console.EmailBackend")
PAGE_CACHE_SECONDS = env.int("PAGE_CACHE_SECONDS", default=0)
