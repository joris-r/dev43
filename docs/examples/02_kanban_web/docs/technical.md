# Kanban: technical

Architecture:
- A local server and a single web page, which calls it over HTTP and
  updates without a reload.

Runs on:
- /technical/server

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

Role:
- The state, the calls of the page, and its files.

Stack:
- Python 3.12, Flask, SQLite in `kanban.db` in the working directory.

Conventions:
- [!loopback] It listens on `127.0.0.1:8000` alone.

## Page

Role:
- The board, in the browser.

Stack:
- Plain HTML, CSS and JavaScript.
