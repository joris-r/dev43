# Technical

## Stack

- Python 3.13, Litestar, SQLAlchemy, SQLite.
- Pages rendered on the server with Jinja, updated with htmx.
- Email through the office SMTP relay.
- One Linux server, behind Caddy; the nightly job by a systemd timer.

## Architecture

- The web server renders the pages and runs the operations their
  forms post.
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
- Black box: Playwright drives the pages of the running server, with a
  fake clock and an SMTP sink; the command `booking` runs as a process.
- Schedule: a test reads the systemd timer unit.
- The full check: `make check`, running pytest, ruff, mypy and
  pip-audit.
