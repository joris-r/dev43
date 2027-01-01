# Kanban: technical

Architecture:
- A local server and a single web page, which calls it over HTTP and
  updates without a reload.

Channels:
- [!page-server] Page to Server, over HTTP on the loopback: an answer is
  lost when the server stops; two requests may arrive in another order.

Test levels:
- HTTP: pytest and Flask's test client; it observes the operations,
  their results and the state, and cannot observe the browser.
- Browser: Playwright; it observes the display and the triggers.

Test budget:
- HTTP: at most 30 s.
- Browser: at most 1 min.

Checks:
- Full: `./check`, running the tests and Ruff.

## Server

Carries the cards.

Instances:
- one

Stack:
- Python 3.12, Flask, SQLite in `kanban.db` in the working directory.

Conventions:
- [!loopback] It listens on `127.0.0.1:8000` alone.

## Page

Carries what the board shows, in the browser.

Instances:
- one per page open

Stack:
- Plain HTML, CSS and JavaScript.
