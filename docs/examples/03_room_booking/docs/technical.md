# Technical

## Stack

- Python 3.13, Litestar, SQLAlchemy, SQLite.
- Pages in TypeScript, served as static files, calling the JSON API
  of the server under `/api/`.
- Email through the office SMTP relay.
- One Linux server, behind Caddy; the nightly job by a systemd timer.

## Architecture

- The web server serves the pages and answers the calls of `api.md`
  under `/api/`.
- The command `booking` runs the operations of `api.md` on the same
  database.

## Conventions

- One function per operation, in `<domain>/operations.py`.
- [!atomic] Each operation runs in one SQLite transaction, started
  with `BEGIN IMMEDIATE`.
- Schema changes by Alembic migrations.

## Tests

- Unit: pytest runs the operations on an in-memory database, with
  `now` given.
- Black box: Playwright drives the pages of the running server, and
  calls its API over HTTP, with a fake clock and an SMTP sink; the
  command `booking` runs as a process.
- Schedule: a test reads the systemd timer unit.
- The full check: `make check`, running pytest, ruff, mypy and
  pip-audit.
