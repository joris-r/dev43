# Kanban: technical

Stack:
- Server: Python 3.12, Flask, SQLite in `kanban.db` in the working
  directory.
- [!loopback] The server listens on `127.0.0.1:8000` alone.
- Page: plain HTML, CSS and JavaScript, served by the same server.

Architecture:
- A local server and a single web page, which updates without a
  reload.
- The operations run on the server.

Test levels:
- HTTP: pytest and Flask's test client; it observes the operations,
  their results and the state, and cannot observe the browser.
- Browser: Playwright; it observes the display and the triggers.

Test budget:
- HTTP: at most 30 s.
- Browser: at most 1 min.

Checks:
- Full: `./check`, running the tests and Ruff.
