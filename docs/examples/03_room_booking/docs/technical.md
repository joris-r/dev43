# Room booking: technical

Stack:
- Python 3.13, SQLAlchemy, SQLite.
- Email through the office SMTP relay.
- One Linux server, behind Caddy; the nightly job by a systemd timer.

Architecture:
- The server serves the pages as static files, and they call its JSON
  API under `/api/`.
- The command shares the code and the database of the server, on the same
  machine; neither calls the other.

Conventions:
- One function per operation, in `<domain>/operations.py`.
- [!atomic] Each operation runs in one SQLite transaction, started
  with `BEGIN IMMEDIATE`.
- Schema changes by Alembic migrations.

Test levels:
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
  `performance.md`; it observes the response times of the pages and
  the calls, and cannot observe the browser.

Test budget:
- Unit: at most 30 s on 4 cores.
- Black box: at most 3 min on 4 cores.
- Performance: at most 2 min on 4 cores.

Checks:
- Full: `make check`, running the tests, Ruff, mypy and pip-audit.

## Server

Role:
- The calls of the pages, and their files.

Stack:
- Litestar.

## Command

Role:
- `booking`, for the admin and the nightly job.

## Pages

Role:
- What a visitor sees, in the browser.

Stack:
- TypeScript.
