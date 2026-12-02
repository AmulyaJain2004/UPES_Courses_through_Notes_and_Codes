# UPES Courses API (Django)

Backend for the UPES Courses website. It browses this repository's folders
through the GitHub API (with caching) and delivers contact-form messages.

## Layout

```
server/
├── core/                    # project settings, root URLs, WSGI
└── api/
    ├── views.py             # HTTP only: parse request → call service → respond
    ├── serializers.py       # request validation
    ├── services/            # business logic, no HTTP/DRF code
    │   ├── repository_contents.py   # RepositoryPath, GitHubContentsClient, RepositoryContentsService
    │   └── contact_notifier.py      # ContactSubmission, ContactNotifier
    ├── exceptions.py        # domain errors raised by services
    ├── exception_handler.py # maps every error to {"error": "..."} JSON
    └── tests/
```

## Endpoints

| Method | Path                                 | Purpose                                     |
| ------ | ------------------------------------ | ------------------------------------------- |
| GET    | `/api/health/`                       | Liveness check (Render health check)        |
| GET    | `/api/github-contents/?dir_path=...` | List one repository folder (cached 1 hour)  |
| POST   | `/api/contact/`                      | Send a contact message (rate limited)       |

Errors always look like `{"error": "message"}`, plus `"fields"` for validation errors.

## Local development (uv)

```bash
cd server
uv sync                      # creates .venv and installs locked dependencies
cp .env.example .env         # then set SECRET_KEY; DEBUG=True for local work
uv run python manage.py runserver
```

With `DEBUG=True` the API allows `localhost:5173` (Vite), uses SQLite when
`DATABASE_URL` is unset, and prints emails to the console instead of sending them.

```bash
uv run python manage.py test       # tests
uv run ruff check . && uv run ruff format .   # lint + format
uv add <package>                   # add a dependency, then:
uv export --frozen --no-dev --no-emit-project --no-hashes -o requirements.txt
```

`uv.lock` is the source of truth. `requirements.txt` is generated from it for
platforms that install with pip; CI fails if the two drift apart.

## Deploying on Render

| Setting           | Value                                                                    |
| ----------------- | ------------------------------------------------------------------------ |
| Root directory    | `server`                                                                 |
| Build command     | `pip install -r requirements.txt && python manage.py collectstatic --noinput` |
| Start command     | `gunicorn core.wsgi:application`                                         |
| Health check path | `/api/health/`                                                           |
| Auto-Deploy       | After CI Checks Pass                                                     |

Python version comes from `.python-version`. Environment variables are listed
in `.env.example`; only `SECRET_KEY` is strictly required.
