"""
Settings shared by every environment.

dev.py, test.py and prod.py extend this file. Deploy-specific values are read
from the environment (see `.env.example`).
"""

from pathlib import Path

import dj_database_url
import environ
from django.utils.csp import CSP

BASE_DIR = Path(__file__).resolve().parent.parent.parent

env = environ.Env()
environ.Env.read_env(BASE_DIR / ".env")

# ---------------------------------------------------------------------------
# Site identity (exposed to templates by apps.core.context_processors)
# ---------------------------------------------------------------------------

SITE_NAME = "UPES Courses"
SITE_FULL_NAME = "UPES Courses through Notes and Codes"
SITE_DESCRIPTION = (
    "A library of concepts, each explained once, with university courses mapped onto it."
)
SOURCE_REPOSITORY_URL = "https://github.com/AmulyaJain2004/UPES_Courses_through_Notes_and_Codes"

# Where visitors reach the site. Static pages are built for this address.
PUBLIC_SITE_URL = env(
    "PUBLIC_SITE_URL", default="https://upes-courses-through-notes-and-code.vercel.app"
)

# The content repository folder: library, catalog and overlays.
CONTENT_DIR = Path(env("CONTENT_DIR", default=str(BASE_DIR.parent / "content")))

# The d2 diagram tool. scripts/install_d2.sh puts a pinned copy in .tools/.
_INSTALLED_D2 = BASE_DIR / ".tools" / "d2" / "bin" / "d2"
D2_BINARY = env("D2_BINARY", default=str(_INSTALLED_D2) if _INSTALLED_D2.exists() else "d2")

# ---------------------------------------------------------------------------
# Core
# ---------------------------------------------------------------------------

DEBUG = False
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=[])
ADMIN_URL_PATH = env("ADMIN_URL_PATH", default="admin/")
# The static site host forwards form posts here, so trust its origin for CSRF.
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "anymail",
    "apps.core",
    "apps.library",
    "apps.catalog",
    "apps.content",
    "apps.search",
    "apps.pages",
    "apps.contact",
]

# Order matters: GZip compresses what ConditionalGet has already tagged with an
# ETag, so a repeat visit gets a tiny 304 instead of the whole page.
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.gzip.GZipMiddleware",
    "django.middleware.http.ConditionalGetMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context_processors.site_identity",
            ],
        },
    },
]

# ---------------------------------------------------------------------------
# Database: Postgres in production, SQLite file when DATABASE_URL is unset
# ---------------------------------------------------------------------------

DATABASE_URL = env("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}")
DATABASES = {
    "default": dj_database_url.parse(
        DATABASE_URL,
        conn_max_age=600,
        conn_health_checks=True,
        ssl_require=DATABASE_URL.startswith("postgres"),
    )
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------------------
# Static files (served by WhiteNoise)
# ---------------------------------------------------------------------------

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

# ---------------------------------------------------------------------------
# Cache: page cache and rate limiting. Per-process memory for now.
# ---------------------------------------------------------------------------

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "upes-courses-web",
        "OPTIONS": {"MAX_ENTRIES": 5000},
    }
}
PAGE_CACHE_SECONDS = env.int("PAGE_CACHE_SECONDS", default=60 * 15)

# Reverse proxies in front of the app (Render: 1). Used to find the client IP.
NUM_PROXIES = env.int("NUM_PROXIES", default=1)

# ---------------------------------------------------------------------------
# Content Security Policy: the site runs no JavaScript at all.
# ---------------------------------------------------------------------------

SECURE_CSP = {
    "default-src": [CSP.SELF],
    "script-src": [CSP.NONE],
    "object-src": [CSP.NONE],
    "base-uri": [CSP.NONE],
    "frame-ancestors": [CSP.NONE],
    "form-action": [CSP.SELF],
}

# ---------------------------------------------------------------------------
# Email (contact form)
#
# Render's free tier blocks outgoing SMTP (ports 25, 465, 587), so production
# sends through an email provider's HTTPS API with django-anymail, e.g.
#   EMAIL_BACKEND=anymail.backends.resend.EmailBackend  + RESEND_API_KEY
#   EMAIL_BACKEND=anymail.backends.brevo.EmailBackend   + BREVO_API_KEY
# SMTP (the default) still works locally and on hosts that allow it.
# ---------------------------------------------------------------------------

EMAIL_BACKEND = env("EMAIL_BACKEND", default="django.core.mail.backends.smtp.EmailBackend")
EMAIL_HOST = env("EMAIL_HOST", default="smtp.gmail.com")
EMAIL_PORT = env.int("EMAIL_PORT", default=587)
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS", default=True)
EMAIL_HOST_USER = env("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", default="")
EMAIL_TIMEOUT = env.int("EMAIL_TIMEOUT", default=10)
ANYMAIL = {
    "RESEND_API_KEY": env("RESEND_API_KEY", default=""),
    "BREVO_API_KEY": env("BREVO_API_KEY", default=""),
    "REQUESTS_TIMEOUT": EMAIL_TIMEOUT,
}
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default=EMAIL_HOST_USER)
CONTACT_NOTIFICATION_EMAIL = env("CONTACT_NOTIFICATION_EMAIL", default=EMAIL_HOST_USER)
CONTACT_SUBMISSION_RATE = env("CONTACT_SUBMISSION_RATE", default="5/hour")

# ---------------------------------------------------------------------------
# Logging: everything to stdout so the host captures it
# ---------------------------------------------------------------------------

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {"format": "%(asctime)s %(levelname)s %(name)s: %(message)s"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "standard"},
    },
    "root": {"handlers": ["console"], "level": env("LOG_LEVEL", default="INFO")},
}
