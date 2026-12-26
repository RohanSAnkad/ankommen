# Architecture documentation (arc42 structure)

Version 1.0.0 · Author: Rohan Somashekhar Ankad · Kept in Git next to the code, so every release has a
matching architecture description.

## 1. Introduction and goals

Ankommen gives international newcomers in Berlin a personal, ordered roadmap of administrative steps with
deadlines, documents and official sources. Top quality goals:

| Priority | Quality goal | Scenario |
|---|---|---|
| 1 | Correctness | A change in a rule or dependency never produces a wrong order silently (tests, cycle check). |
| 2 | Usability | A first-time user sees a roadmap after five questions, on a phone or a laptop. |
| 3 | Maintainability | An admin updates content without a release; a developer changes rules in one place. |
| 4 | Security and privacy | Only data needed for the roadmap is stored; HTTPS, hashed passwords, account deletion. |

Stakeholders: newcomers (users), content admin, tutor (reviewer), developer.

## 2. Constraints

- Web application with a browser UI, delivered as a Docker Compose configuration and hosted in a public cloud.
- Source code public on GitHub; one developer; about ten weeks.
- No public APIs of Berlin authorities for registrations or appointments; integration is by link only.
- GDPR applies: personal data must be minimal and deletable.

## 3. Context and scope

![Context](diagrams/context.png)

| Neighbour | Interface |
|---|---|
| Newcomer | Browser over HTTPS: profile, roadmap, ticks, calendar download |
| Content admin | Browser over HTTPS: Django admin |
| Official portals | Hyperlinks to source pages (no data exchange) |
| Calendar apps | `.ics` file (RFC 5545) |
| GitHub, Render, Neon | Source code and CI, web hosting, database hosting |

## 4. Solution strategy

| Goal | Approach |
|---|---|
| Correctness of the plan | Rules, ordering and deadlines in a framework-free **domain layer** with 100% unit-test coverage; Kahn's topological sort with cycle detection. |
| Little code, robust features | **Django** "batteries" (auth, ORM, migrations, admin, CSRF) instead of building them. |
| Simple, fast, accessible UI | **Server-rendered templates** with **HTMX** for instant ticks; no separate SPA and API. |
| Same system everywhere | **Docker Compose** with three containers; configuration only through environment variables (12-factor). |
| HTTPS without manual certificates | **Caddy** reverse proxy with automatic Let's Encrypt certificates. |
| Content changes without releases | Catalogue in the database, edited in the admin; verified seed data loaded idempotently on start. |

## 5. Building block view

### Level 1: layers and components

![Building blocks](diagrams/components.png)

| Building block | Responsibility | Depends on |
|---|---|---|
| `domain` | `StepSpec`, `NewcomerProfile`; `applicable_steps` (RuleEvaluator), `order_steps` (DependencyResolver), `compute_deadline` (DeadlineCalculator), `build_roadmap` | nothing |
| `catalog` | Models `Step`, `Document`, `Authority`; admin with cycle warning; `seed_catalog` command and verified seed data | `domain`, ORM |
| `profiles` | `Profile` model and form; translates itself into a `NewcomerProfile` | `domain`, ORM |
| `roadmap` | `services.build_user_roadmap` joins catalogue, profile and progress with the domain result; views for dashboard, roadmap, step pages, toggles; `StepProgress`, `DocumentCheck`; `create_demo_user` | `catalog`, `profiles`, `domain`, ORM |
| `calendar_export` | Builds the `.ics` file from the roadmap | `roadmap` |
| `accounts` | Sign-up with email, account deletion | Django auth |
| `config` | Settings from environment, URL routing, WSGI | all apps |

### Level 2: the domain layer

| Function | Algorithm |
|---|---|
| `is_applicable` | Step matches if citizenship and purpose are `any` or equal to the profile, and all required flags are set. |
| `order_steps` | Kahn's algorithm. Dependencies on steps outside the user's plan are ignored. Ready steps are taken from a min-heap by `position`, so equal-rank steps keep a stable, readable order. Remaining steps with in-degree > 0 raise `CycleError`. Runtime O((V + E) log V). |
| `compute_deadline` | Anchor date (arrival, move-in or visa expiry) plus offset in days; `None` if the anchor date is unknown. |
| `build_roadmap` | For each ordered step: deadline, kind (legal or recommended) and status, in this order: done, blocked (an applicable dependency is open), overdue, due soon (≤ 7 days), open. |

### Data model

![Data model](diagrams/datamodel.png)

The roadmap itself is **not stored**. It is computed from profile, catalogue and progress on each request, so
a profile change or a content update is reflected immediately while ticks are kept (US10).

## 6. Runtime view: "Show my roadmap"

1. The browser sends `GET /roadmap/` over HTTPS to Caddy, which forwards it to Gunicorn.
2. `roadmap_list` checks login and profile, then calls `build_user_roadmap(user)`.
3. The service loads all steps with dependencies (`load_specs`, two queries), the user's progress and document
   checks, and converts the profile with `Profile.to_domain()`.
4. `domain.build_roadmap` filters, orders and dates the steps and returns `PlannedStep` objects.
5. The service joins them with the rows and documents; the template renders the page.

Ticking a step: the button sends `POST /roadmap/steps/<slug>/toggle/` with the `HX-Request` header. The view
refuses blocked steps (409) and steps outside the plan (400), stores or deletes the `StepProgress` row and
returns only the roadmap fragment, which HTMX swaps into the page. Without JavaScript the same form posts
normally and redirects.

## 7. Deployment view

**Public site.** Render runs the `web` image in Frankfurt and terminates HTTPS. The database is a Neon PostgreSQL
project in the same city, reached over TLS with the connection string in `DATABASE_URL`. `render.yaml` describes
the service. Guide: [deployment-render-neon.md](deployment-render-neon.md).

**Docker Compose** (laptop, CI or any Linux server) runs everything on one host:

![Deployment](diagrams/deployment.png)

| Container | Image | Networks | Notes |
|---|---|---|---|
| `db` | `postgres:17-alpine` | backend (internal) | Volume `db-data`; health check `pg_isready` |
| `web` | built from `Dockerfile` (`python:3.12-slim`) | backend, frontend | Runs as non-root user; entrypoint migrates, seeds, creates admin and demo user; health check `/health/` |
| `caddy` | `caddy:2.10-alpine` | frontend | Ports 80 and 443; certificate for `SITE_ADDRESS` |

In the Compose setup the backend network is internal, so the database has no route to the internet and is not published on the host.
Installation on a server: [deployment-azure.md](deployment-azure.md).

## 8. Cross-cutting concepts

- **Configuration:** all secrets and host names from `.env`; the app refuses to start without a secret key in production.
- **Security:** HTTPS redirect, HSTS, secure cookies (session cookie HTTP-only), CSRF tokens (also sent by HTMX), `X-Frame-Options: DENY`,
  `nosniff`, password validators (min. 10 characters), PBKDF2 hashing, login required for all personal pages,
  object access always filtered by `request.user`. `manage.py check --deploy` runs in CI.
- **Privacy:** no passport, visa or ID numbers; EU users' non-EU fields are cleared; deleting the account cascades to profile and progress.
- **Accessibility:** semantic HTML, skip link, labels and legends, visible focus outline, status always written in words,
  contrast checked, responsive layout from 360 px, works without JavaScript.
- **Content quality:** every step carries `source_url` and `last_verified`; a test fails if one is missing.
- **Testing:** pytest with unit (domain), integration (views, database) and acceptance tests (Given/When/Then);
  CI also starts the full Compose stack. See [traceability.md](traceability.md).
- **Version control:** Git with `main` as release branch, CI on every push, semantic versioning with tags and a changelog.

## 9. Architecture decisions

| ADR | Decision | Alternatives | Rationale |
|---|---|---|---|
| 1 | Django 5.2 LTS monolith | Flask, FastAPI + React | Auth, admin and ORM out of the box; LTS support until April 2028; one codebase for one developer. |
| 2 | Server-rendered pages + HTMX | React or Vue SPA | Faster first load, works without JS, no JSON API to secure and version. |
| 3 | Separate pure-Python domain layer | Logic in models or views | Core rules testable without a database; protects the most important quality goal (correctness). |
| 4 | Roadmap computed, not stored | Store a plan per user | No stale plans after profile or content changes; progress kept separately. |
| 5 | PostgreSQL 17 | SQLite | Concurrent users, constraints, same engine in CI and production. |
| 6 | Caddy as reverse proxy | Nginx + Certbot | Automatic certificates and renewal in a two-line configuration. |
| 7 | Azure VM with Docker Compose | Azure App Service, Render | Task requires a docker-compose deployment; Azure for Students credit; always on. |
| 8 | Vendored Bootstrap and HTMX | CDN links | No third-party requests (privacy), works offline in development, versions pinned. |
| 9 | Render and Neon for the public site (replaces 7 for hosting) | Azure VM, Render's own PostgreSQL | Free without an expiring credit, no server to maintain; Render's free database expires, Neon's does not. Accepted drawback: slow first request after a sleep. Compose stays the local and self-hosted setup. |

## 10. Quality requirements

See [requirements.md](requirements.md#non-functional-requirements) (NF1–NF8) with verification and results.

## 11. Risks and technical debt

Project risks R1–R6 are in the Phase 1 project profile. Technical debt: [technical-debt.md](technical-debt.md).

## 12. Glossary

| Term | Meaning |
|---|---|
| Anmeldung | Registration of a new address at the Bürgeramt, due within 14 days of moving in |
| Wohnungsgeberbestätigung | Landlord's written confirmation of the move-in, needed for the Anmeldung |
| Meldebestätigung | Registration certificate issued after the Anmeldung |
| LEA | Landesamt für Einwanderung, Berlin's immigration office |
| Steuer-ID | Personal tax ID, sent by post after the first Anmeldung |
| Rundfunkbeitrag | Broadcasting fee, due once per flat |
| Step | One administrative task in the catalogue |
| Rule | Condition on the profile that decides whether a step applies |
| Dependency | Step B can only start after step A is done |
| Roadmap | A user's ordered list of applicable steps with deadlines and status |
| Anchor | Profile date from which a deadline is counted (arrival, move-in, visa expiry) |
