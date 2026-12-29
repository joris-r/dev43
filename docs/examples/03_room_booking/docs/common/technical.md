# Common: technical

Stack:
- Python 3.13, SQLAlchemy, SQLite.
- Email through the office SMTP relay.
- One Linux server, behind Caddy; the nightly job by a systemd timer.

Architecture:
- The server serves the pages as static files, and they call its JSON
  API under `/api/`.
- The command `booking` shares the code and the database of the server, on
  the same machine; neither calls the other.

Channels:
- [!tab-server] Tab to Server, over HTTP, through Browser, which adds its
  `token`: a request or its answer may be lost, or late without limit; two
  requests may arrive in another order.
- [!server-browser] Server to Browser, by the cookies of its answers: lost
  or late as they are.

Conventions:
- One function per operation, in `<domain>/operations.py`.
- [!atomic] Each operation runs in one SQLite transaction, started
  with `BEGIN IMMEDIATE`.
- Schema changes by Alembic migrations.

Test levels:
- Unit: pytest on an in-memory database, with `now` given; it
  observes the results and the state, and cannot observe the pages,
  the emails or the timer.
- Schedule: a test reads the systemd timer unit; it observes when the
  nightly job runs.
- Black box: Playwright on Chromium, driving the pages of the running
  server and calling its API over HTTP, with a fake clock and an SMTP
  sink that can refuse an email; the command `booking` runs as a process.
  It observes the display, the answers, the emails and the exit codes.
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

Carries the accounts and the bookings.

Instances:
- one

Stack:
- Litestar for the calls of the pages, and their files.

## Browser

Carries the token of the session, shared by its tabs.

Instances:
- one per browser

## Tab

Carries what a page shows, and what is typed in it.

Instances:
- one per page open

Stack:
- TypeScript.
