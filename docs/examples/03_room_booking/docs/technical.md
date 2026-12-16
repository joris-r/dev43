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
- The operations run on the server.

## Conventions

- One function per operation, in `<domain>/operations.py`.
- [!atomic] Each operation runs in one SQLite transaction, started
  with `BEGIN IMMEDIATE`.
- Schema changes by Alembic migrations.

## Tests

### Levels

- Unit: pytest on an in-memory database, with `now` given; it
  observes the results and the state, and cannot observe the pages,
  the emails or the timer.
- Black box: Playwright on Chromium, driving the pages of the running
  server and calling its API over HTTP, with a fake clock and an SMTP
  sink; the command `booking` runs as a process. It observes the
  display, the answers, the emails and the exit codes.
- Schedule: a test reads the systemd timer unit; it observes when the
  nightly job runs.
- Performance: pytest against SQLite seeded to the sizes of
  `performance.md`; it observes the response times of the pages and the calls, and
  cannot observe the browser.

### Budget

- Unit: at most 30 s on 4 cores.
- Black box: at most 3 min on 4 cores.
- Performance: at most 2 min on 4 cores.

### Checks

- Full: `make check`, running the tests, Ruff, mypy and pip-audit.
