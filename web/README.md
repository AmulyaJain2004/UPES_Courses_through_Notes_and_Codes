# Web: the UPES Courses website

One Django project that renders plain HTML pages. No JavaScript, one small
stylesheet, and a Content Security Policy that blocks scripts entirely.

## Run it locally

```sh
cd web
uv sync
uv run python manage.py migrate
uv run python manage.py sync_content     # compile ../content into the database
uv run python manage.py runserver
uv run python manage.py content_report   # content quality per subject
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
config/settings/  base.py (shared), dev.py, test.py, prod.py, build.py (static export)
config/urls.py    one include per app; config/sitemaps.py lists every public page
apps/core/        health check, robots.txt, client IP, rate limiter, page caching
apps/library/     the concept library: knowledge IR, Markdown/D2 compiler, validation,
                  subject/concept/collection pages, content_report, export_retrieval_records
apps/catalog/     universities, programmes, courses, units, and overlays mapping units to concepts
apps/content/     sync_content (content/ -> database) and build_static_site (-> HTML files)
apps/search/      keyword search over concepts, concept sections, courses and units
apps/pages/       home and about pages
scripts/          install_d2.sh: pinned diagram tool for builds
apps/contact/     contact form -> ContactNotifier service -> email to the owner
templates/        base.html, 404.html, 500.html, partials/
static/css/       site.css (everything) and code.css (concept pages only)
```

Data flows one way: `content/` files -> loaders (parse into the knowledge IR,
errors name the file) -> validators -> synchronizers (replace the tables in one
transaction) -> selectors (fixed number of queries per page) -> views ->
templates. See [`../docs/CONTENT_ARCHITECTURE.md`](../docs/CONTENT_ARCHITECTURE.md).

Diagrams in content need the `d2` tool: builds run `scripts/install_d2.sh`
(Linux); locally, install d2 v0.11.0 and set `D2_BINARY` if it is not on PATH.

Each app keeps the same layers: `views.py` handles HTTP only, `services/` holds
the logic, `exceptions.py` names the failures services raise. Views never send
email or touch the cache directly; services never build responses.

## Performance rules

Tests enforce these, so a change that breaks one fails CI:

- Pages without content make no database queries; content pages make a small fixed number.
- Each page has no `<script>`; static pages stay under 8 KB, catalog pages under 30 KB.
- Repeat visits get `304 Not Modified` (ETag via ConditionalGetMiddleware).
- Responses are gzipped; static files are hashed and cached for a year.

## Static build

`DJANGO_SETTINGS_MODULE=config.settings.build uv run python manage.py build_static_site --output ../client/dist`
renders every page in the sitemaps to HTML files. Vercel runs this; see
[`../docs/DEPLOYMENT.md`](../docs/DEPLOYMENT.md).

## Production

Use `config.settings.prod` (the default for `wsgi.py`). It needs `SECRET_KEY`
and `ALLOWED_HOSTS`, and `DATABASE_URL` for Postgres. Build steps:

```sh
uv sync --locked --no-dev
uv run python manage.py collectstatic --noinput
uv run python manage.py migrate
uv run gunicorn config.wsgi
```
