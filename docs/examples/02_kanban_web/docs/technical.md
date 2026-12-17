# Kanban: technical

Stack:
- A local server and a single web page.
- Server: Python 3.12, Flask, SQLite.
- Page: plain HTML, CSS and JavaScript, served by the same server.

Test levels:
- HTTP: the operations, their results and the state.
- Browser: the display and the triggers.

Messages:
- Specified: each refusal states its message.

## Server

Statements:
- [!loopback] Listens on `127.0.0.1:8000`.
- Stores in `kanban.db`, in the working directory.

## Page

Statements:
- Updates without a reload.
