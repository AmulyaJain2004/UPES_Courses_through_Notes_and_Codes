# Web: the UPES Courses website

One Django project that renders plain HTML pages. No JavaScript, one small
stylesheet, and a Content Security Policy that blocks scripts entirely.

## Run it locally

```sh
cd web
uv sync
uv run python manage.py migrate
uv run python manage.py runserver
```

Open http://127.0.0.1:8000. Settings default to `config.settings.dev`: debug on,
contact emails printed to the terminal, SQLite. Copy `.env.example` to `.env`
to change anything.

```sh
uv run python manage.py test       # uses config.settings.test automatically
uv run ruff check . && uv run ruff format .
```

## Layout

```
config/settings/  base.py (shared), dev.py, test.py, prod.py
config/urls.py    one include per app
apps/core/        health check, robots.txt, sitemap, client IP, rate limiter
apps/pages/       home and about pages (cached)
apps/contact/     contact form -> ContactNotifier service -> email to the owner
templates/        base.html, 404.html, 500.html
static/css/       site.css, the only stylesheet
```

Each app keeps the same layers: `views.py` handles HTTP only, `services/` holds
the logic, `exceptions.py` names the failures services raise. Views never send
email or touch the cache directly; services never build responses.

## Performance rules

Tests enforce these, so a change that breaks one fails CI:

- Pages without content make no database queries.
- Each page is under 8 KB of HTML and has no `<script>`.
- Repeat visits get `304 Not Modified` (ETag via ConditionalGetMiddleware).
- Responses are gzipped; static files are hashed and cached for a year.

## Production

Use `config.settings.prod` (the default for `wsgi.py`). It needs `SECRET_KEY`
and `ALLOWED_HOSTS`, and `DATABASE_URL` for Postgres. Build steps:

```sh
uv sync --locked --no-dev
uv run python manage.py collectstatic --noinput
uv run python manage.py migrate
uv run gunicorn config.wsgi
```
