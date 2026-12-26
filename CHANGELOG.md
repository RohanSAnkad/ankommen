# Changelog

All notable changes are documented here. Versions follow [Semantic Versioning](https://semver.org/);
each release is a Git tag (`v1.0.0`).

## [Unreleased]

### Changed
- New visual design on every page: self-hosted Instrument Sans, one brand colour, status colours used only for
  status, larger form controls and a segmented progress bar with one segment per step.
- The start page shows an example plan calculated by the roadmap engine and lists every step.
- Ticking a step on the roadmap keeps the keyboard focus on its button.
- The public site moves from an Azure virtual machine to Render (web) and Neon (PostgreSQL), described in
  `render.yaml` and `docs/deployment-render-neon.md`.
- Database connections are checked before reuse, because Neon closes them when it scales to zero.
- The number of Gunicorn workers is set with `WEB_CONCURRENCY` (default 3).

## [1.0.0] – Release for the portfolio submission

### Added
- Accounts: sign-up with email, login, logout, account deletion with all data (US01, US12).
- Newcomer profile with arrival and move-in date, citizenship, purpose, visa end, blocked account and
  foreign licence (US02, US10).
- Domain layer: rule evaluation, dependency ordering with cycle detection, deadline calculation (US03–US05).
- Roadmap, dashboard and step pages with documents, cost, official source and "last verified" date (US06–US08).
- Instant ticking of steps and documents with HTMX (US07).
- Calendar export as `.ics` (US09).
- Django admin for the catalogue with cycle warning (US11); verified Berlin catalogue with 14 steps.
- Docker Compose stack (PostgreSQL 17, Django/Gunicorn, Caddy with automatic HTTPS), demo user, health check.
- GitHub Actions: lint, tests against PostgreSQL, deployment checks, end-to-end test of the Compose stack.
- Documentation: requirements, architecture (arc42), traceability, Azure deployment, technical debt.
