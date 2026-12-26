# Ankommen: your start in Berlin, step by step

Ankommen is a web application that guides international students and employees through their
administrative start in Berlin. After a short profile it shows a **personal roadmap**: only the steps that
apply to the user (Anmeldung, tax ID, health insurance, residence permit and more), **in the order they depend
on each other**, with **calculated deadlines**, **document checklists** and a link to the **official source**
of every step.

Portfolio project for *Project: Software Engineering* (DLMCSPSE01), IU International University of Applied
Sciences, by Rohan Somashekhar Ankad.

| | |
|---|---|
| Live application | Moving from Azure to Render and Neon; the new link follows here |
| Demo login | `demo@ankommen.example` / `Berlin-Demo-2027` (shared demo account, reset on every start) |
| Version | 1.0.0 (see [CHANGELOG](CHANGELOG.md)) |
| Stack | Python 3.12, Django 5.2 LTS, PostgreSQL 17, HTMX, Bootstrap 5, Docker Compose, Caddy, Render, Neon |

![Roadmap of the demo user](docs/screenshots/roadmap.png)

## Contents

1. [Features](#features)
2. [Run it with Docker (recommended)](#run-it-with-docker-recommended)
3. [Use the application](#use-the-application)
4. [Development without Docker](#development-without-docker)
5. [Tests and quality checks](#tests-and-quality-checks)
6. [Architecture in brief](#architecture-in-brief)
7. [Repository structure](#repository-structure)
8. [Deployment on Render and Neon](#deployment-on-render-and-neon)
9. [Third-party software](#third-party-software)
10. [Documentation](#documentation)

## Features

| User story | Feature |
|---|---|
| US01 | Sign-up and login with email and password |
| US02 | Profile: arrival and move-in date, EU or non-EU, study or work, visa end, blocked account, foreign licence |
| US03 | Roadmap with only the steps that apply (14 steps in the catalogue) |
| US04 | Steps ordered by dependencies; blocked steps say which steps come first |
| US05 | Deadlines (legal or recommended), "due soon" and "overdue" in words and colour |
| US06 | Step pages with authority, cost, documents, tips, official source and "last verified" date |
| US07 | Tick off steps and documents (instant update with HTMX) |
| US08 | Dashboard with progress, next actions and upcoming dates |
| US09 | Calendar export of all dates as an `.ics` file |
| US10 | Changing the profile recalculates the roadmap and keeps all ticks |
| US11 | Django admin for steps, rules, dependencies, documents and sources, with a cycle check |
| US12 | Account deletion with all personal data |

## Run it with Docker (recommended)

Requirements: Docker Desktop (Windows, macOS) or Docker Engine with the Compose plugin (Linux), Git.

```bash
git clone https://github.com/RohanSAnkad/ankommen.git
cd ankommen
cp .env.example .env
```

Open `.env` and replace every `change-me` value (secret key, database password, admin and demo passwords).
A secret key can be generated with `python3 -c "import secrets; print(secrets.token_urlsafe(50))"`.

```bash
docker compose up -d --build
```

The first start takes a few minutes. The `web` container then migrates the database, loads the verified
Berlin catalogue, creates the admin and demo users from `.env` and starts Gunicorn.

| URL | What |
|---|---|
| http://localhost/ | Application |
| http://localhost/admin/ | Content administration (admin user from `.env`) |
| http://localhost/health/ | Health check |

If port 80 is taken on your machine, set `HTTP_PORT=8080` in `.env` and open http://localhost:8080/.

Useful commands:

```bash
docker compose ps                      # status of the three containers
docker compose logs -f web             # application log
docker compose exec web python manage.py seed_catalog   # reload the catalogue
docker compose down                    # stop (data is kept)
docker compose down -v                 # stop and delete all data
```

## Use the application

1. Open the start page and click **Create my roadmap**, or log in with the demo account.
2. Answer the profile questions. Non-EU questions only appear for non-EU citizens.
3. The **dashboard** shows your progress, the next three actions and all upcoming dates.
4. **My roadmap** lists your steps in order. Click a step to see what to bring and the official source.
   Tick documents as you collect them and mark the step as done.
5. **Calendar (.ics)** downloads all dates for Google Calendar, Outlook or Apple Calendar.
6. **My profile** changes your situation; **Delete my account** removes all your data.

The demo user is a non-EU master's student who arrived ten days ago and has finished the first two steps.

## Development without Docker

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
export DJANGO_DEBUG=1                  # uses SQLite in db.sqlite3
python manage.py migrate
python manage.py seed_catalog
python manage.py createsuperuser
python manage.py runserver
```

## Tests and quality checks

```bash
pytest --cov              # 49 tests: unit, integration and acceptance
ruff check . && ruff format --check .
```

Load test for NF2 (20 concurrent users, standard library only):

```bash
python scripts/load_test.py --base http://localhost --password <demo password>
```

Tests use SQLite by default and PostgreSQL when `DATABASE_URL` is set. GitHub Actions
([.github/workflows/ci.yml](.github/workflows/ci.yml)) runs on every push:

1. lint, format check, migration check, all tests against PostgreSQL 17 with a coverage gate, Django deployment checks;
2. builds the images, starts the full Docker Compose stack and runs a smoke test through the reverse proxy,
   including a login of the demo user and the calendar export.

The mapping from requirements to tests is in [docs/traceability.md](docs/traceability.md).

## Architecture in brief

Five layers; dependencies point downwards only (details in [docs/architecture.md](docs/architecture.md)):

| Layer | Building blocks |
|---|---|
| Infrastructure | Caddy (HTTPS reverse proxy), Gunicorn, Docker Compose |
| Presentation | Django templates with HTMX and Bootstrap, Django admin |
| Application | Django apps `accounts`, `profiles`, `roadmap`, `catalog`, `calendar_export` |
| Domain | `domain` package: RuleEvaluator, DependencyResolver (Kahn's algorithm), DeadlineCalculator |
| Data | Django ORM, PostgreSQL 17, verified seed data |

The `domain` package has no Django imports, so the core rules are unit-tested in isolation.

![Building block view](docs/diagrams/components.png)

## Repository structure

```
ankommen/
├── config/             Django settings, URLs, WSGI
├── domain/             Pure-Python roadmap engine (rules, dependencies, deadlines)
├── accounts/           Sign-up, account deletion
├── profiles/           Newcomer profile
├── catalog/            Steps, documents, authorities, admin, seed data and seed command
├── roadmap/            Roadmap service, progress, dashboard, step pages, demo user command
├── calendar_export/    iCalendar export
├── templates/ static/  HTML templates, CSS, vendored Bootstrap and HTMX
├── tests/              pytest test suite
├── docker/             Entrypoint and Caddyfile
├── docs/               Architecture, requirements, traceability, deployment, technical debt, diagrams
├── Dockerfile  docker-compose.yml  render.yaml  .env.example
└── .github/workflows/  Continuous integration
```

## Deployment on Render and Neon

Step-by-step guide: [docs/deployment-render-neon.md](docs/deployment-render-neon.md). In short: the PostgreSQL
database runs on [Neon](https://neon.com), the same Docker image runs as a web service on
[Render](https://render.com), and [render.yaml](render.yaml) describes the setup. Both are free plans in
Frankfurt. The service sleeps when nobody uses it, so the first visit can take about a minute.

Release 1.0.0 ran on an Azure virtual machine with Docker Compose. That guide still works for any Linux
server: [docs/deployment-azure.md](docs/deployment-azure.md).

## Third-party software

| Component | Version | Licence | Why |
|---|---|---|---|
| [Django](https://www.djangoproject.com/) | 5.2 LTS | BSD-3-Clause | Web framework with auth, ORM, admin, CSRF protection |
| [psycopg](https://www.psycopg.org/) | 3.2 | LGPL-3.0 | PostgreSQL driver |
| [Gunicorn](https://gunicorn.org/) | 23.0 | MIT | Production WSGI server |
| [WhiteNoise](https://whitenoise.readthedocs.io/) | 6.12 | MIT | Serves compressed static files |
| [dj-database-url](https://github.com/jazzband/dj-database-url) | 2.3 | BSD-3-Clause | Database settings from one URL |
| [Bootstrap](https://getbootstrap.com/) | 5.3.8 | MIT | Responsive, accessible UI components (vendored in `static/vendor`) |
| [htmx](https://htmx.org/) | 2.0.7 | Zero-Clause BSD | Instant ticking without a JavaScript framework (vendored) |
| [Instrument Sans](https://github.com/Instrument/instrument-sans) | Fontsource 6.0.0 | OFL-1.1 | Typeface (self-hosted in `static/fonts`) |
| [PostgreSQL](https://www.postgresql.org/) | 17 | PostgreSQL Licence | Database (Docker image) |
| [Caddy](https://caddyserver.com/) | 2.10 | Apache-2.0 | Reverse proxy with automatic HTTPS (Docker image) |
| [pytest](https://pytest.org/), pytest-django, pytest-cov | 9.2 / 4.14 / 7.1 | MIT | Tests and coverage |
| [Ruff](https://docs.astral.sh/ruff/) | 0.17 | MIT | Linter and formatter |

The step content is based on official public sources, linked on every step page.

## Documentation

| Document | Content |
|---|---|
| [docs/requirements.md](docs/requirements.md) | User stories with acceptance criteria and status, non-functional requirements |
| [docs/architecture.md](docs/architecture.md) | Architecture documentation (arc42 structure) and design decisions |
| [docs/traceability.md](docs/traceability.md) | Requirement → test → result |
| [docs/deployment-render-neon.md](docs/deployment-render-neon.md) | Deployment on Render with a Neon database |
| [docs/deployment-azure.md](docs/deployment-azure.md) | Installation on a virtual machine (Microsoft Azure, release 1.0.0) |
| [docs/technical-debt.md](docs/technical-debt.md) | Known limitations and technical debt |
| [docs/installation-manual.pdf](docs/installation-manual.pdf) | Installation and user manual (PDF) |

Ankommen gives orientation, not legal advice. Please check the official source before every appointment.
