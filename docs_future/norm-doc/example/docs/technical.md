# Recipe box: technical

Stack:
- Server: Python 3.12, Flask, SQLite.
- Page: plain HTML, CSS and JavaScript, served by the server.

Conventions:
- Python formatted by `ruff format`.

Test levels:
- HTTP: the operations, their results and the state.
- Browser: the display and the triggers.

Messages:
- Specified: each refusal states its message.

## Server

Statements:
- Listens on `127.0.0.1:8000`.
- Stores in `recipes.db`, in the working directory.

## Page

Statements:
- Updates without a reload.
