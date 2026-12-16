# Deployment

Two free hosts, one domain:

| Host | Serves | Why |
| ---- | ------ | --- |
| Vercel | Every subject, concept, collection and university page (and diagram SVGs), as static files built from `web/` | Instant from a CDN, never sleeps |
| Render | Django itself: `/contact/` and `/search/` (and Ask, later) | Needs a server; Vercel forwards these paths |

Visitors only ever see the Vercel address. Render's free tier sleeps after about
15 idle minutes, so the first contact or search after a quiet spell takes 30 to
60 seconds; browsing never does.

## Vercel (project root: `client/`)

`client/build.mjs` installs uv if needed, installs the pinned d2 diagram tool
(`web/scripts/install_d2.sh`, checksum verified) and runs
`manage.py build_static_site --output dist` with `config.settings.build`.
`client/vercel.json` forwards `/contact/` and `/search/` to Render and sets the
security headers. With `trailingSlash` on, Vercel matches rewrite sources
strictly, so each source must end in `/` (`/contact/:path*` would match
nothing, since Vercel first redirects `/contact/x` to `/contact/x/`). It also
redirects (301) the old B.Tech CSE addresses (`/semester-3/...`,
`/specializations/...`, `/btech-cse/...`) to `/u/upes/btech-cse/...`, matching
the Django redirects. Diagram SVGs under `/subjects/` get their own
Content-Security-Policy (inline styles allowed, scripts still blocked), because
D2 styles its SVG with an inline `<style>` element.
Every push to `main` rebuilds the site, including content changes. Project settings: framework "Other", build command `npm run build`,
output directory `dist`, and "Include files outside the root directory" on.

## Render (root directory: `web/`)

`render.yaml` describes the service. To point the existing service at the new
site instead of creating one, set in its dashboard:

- Root directory: `web`
- Build command: `bash scripts/install_d2.sh && pip install uv && uv sync --locked --no-dev && uv run --no-sync python manage.py collectstatic --noinput && uv run --no-sync python manage.py migrate --noinput && uv run --no-sync python manage.py sync_content`
- Start command: `uv run --no-sync gunicorn config.wsgi --bind 0.0.0.0:$PORT --workers 2`
- Health check path: `/health/`
- Environment: `PYTHON_VERSION=3.13`, `DJANGO_SETTINGS_MODULE=config.settings.prod`,
  `SECRET_KEY`, `ALLOWED_HOSTS=<render host>`,
  `CSRF_TRUSTED_ORIGINS=https://<vercel host>`, `NUM_PROXIES=2`, and the
  email settings below.

### Contact form email

Render's free tier blocks outgoing SMTP (ports 25, 465 and 587), so Gmail SMTP
cannot work there. The contact form sends through Resend's HTTPS API instead
(django-anymail). Set:

- `EMAIL_BACKEND=anymail.backends.resend.EmailBackend`
- `RESEND_API_KEY` from resend.com (free plan; API Keys, "Sending access")
- `DEFAULT_FROM_EMAIL=UPES Courses <onboarding@resend.dev>`
- `CONTACT_NOTIFICATION_EMAIL` = the email address you signed up to Resend with.
  Without a verified domain, Resend only delivers to that address, which is
  all the contact form needs.

The old `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` can be removed. To switch
providers, change `EMAIL_BACKEND` (for example `anymail.backends.brevo.EmailBackend`
with `BREVO_API_KEY`).

The service uses Postgres when `DATABASE_URL` is set (it is on Render), and a
SQLite file otherwise. Either way the content tables are rebuilt from
`content/` by `sync_content` on every deploy, so the database holds no data that
is not in git. Migrations must work on Postgres: a migration that deletes rows
and then alters the same table needs `SET CONSTRAINTS ALL IMMEDIATE` between
the two (see `catalog/migrations/0002_programmes.py`).

## If you change a host name

Update `PUBLIC_SITE_URL` (default in `web/config/settings/base.py`), the two
rewrite destinations in `client/vercel.json`, and the Render environment above.
