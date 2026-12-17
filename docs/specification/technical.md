# technical.md

How the software is built and tested: what is checked in review, not
by a test, and the tests themselves.

## Skeleton

```
# <domain>: technical

Stack:
- <Language, framework, storage, main dependency.>
- <Where it runs, and its configuration.>

Architecture:
- <A part, and how it talks to the others.>
- The operations run on <part>.
- <Operation path> runs on <part>.
- <The repository layout.>

Conventions:
- <A code rule the human cares about.>
- [!<tag>] <A rule another document cites, e.g. a mitigation of
  `security.md`.>

Test levels:
- <Level>: <tool>; it observes <what>, and cannot observe <what>.

Test budget:
- <Suite>: at most <duration> on <machine>.

Test rules:
- <A test rule the human cares about.>

Checks:
- Full: `<command>`, running <tests, lint, types, audit>.
- Impacted: `<command>`, running the tests it is given.
- Release: `<command>`, running <what>.
```

## Sections

- `technical.md` has only its anonymous section: `Stack:`,
  `Architecture:`, `Conventions:`, `Test levels:`, `Test budget:`,
  `Test rules:`, then `Checks:`.
- `Stack:`, `Test levels:`, `Test budget:` and `Checks:` always;
  `Architecture:` when the software has more than one part, e.g. a
  server and a single-page application; the others when the human
  cares about one.

- With one part, the item of the operations goes in `Stack:`, and
  the repository layout in `Conventions:`.
- Its statements carry no tag, except a rule another document cites,
  tagged `!`: `[!hashed]`, its path `/technical/general/hashed`.

## Where it lives

- The top level has one `technical.md`, for the whole software.
- A domain may have its own, holding only what holds for that domain
  alone: where its operations run, a convention of its own. Each of
  its clauses is optional.
- It adds to the top-level one and never contradicts it: a statement
  of the top level holds in every domain.

## What it holds

- What is checked in review, not by a test: the stack, the parts,
  the conventions; and the tests.
- A statement a test can observe through an interface goes in that
  interface's document: a refused request in `api.md`, a redirect in
  `ui.md`, what a send answers in `outbound.md`; and a response time
  in `performance.md`, a logo in the design. `technical.md` keeps
  the tool behind it, e.g. the mail server.
- By the silver rule, a choice the human does not care about is left
  to the agent.

## Where the operations run

- One item of `Architecture:`, or of `Stack:` with one part, says
  where operations run: `The operations run on the
  server.` At the top level, it holds for every operation; in a
  domain, for the operations of that domain.
- An item naming an operation says where that operation runs:
  `/accounts/operations/choose-language runs on the frontend.` It holds
  for that operation, in place of the item of its level. It is in the
  top-level `technical.md` or in that of the operation's domain.
- The top-level `technical.md` has the item of the operations when
  it holds for every operation not named. Otherwise, each domain has
  it in its own `technical.md`, and the top level has none.
- Each operation is under exactly one such item.
- A run of `ui.md` crosses a network when its operation runs on
  another part than the page, reached over a network: it has a
  `no-answer` outcome. A command line running its operations in its
  own process has none.

## Tests

- `Test levels:`: one item per level, its tool, what it observes and
  what it cannot. With a `performance.md`, a level observes the
  response times, on data seeded to its sizes.
- `Test budget:`: one item per suite, from its first test: the longest
  its run may take, on a given machine. Each run reports its
  duration and its slowest tests.
- `Test rules:`: the test rules the human cares about, e.g. a real
  database, waiting on a condition, moving time only through the
  clock.
- `Checks:`:
  - `Full`, always: every test, the lint, the types, and the
    dependency audit when the software is exposed. It closes a phase.
  - `Impacted`, optional: it runs the tests the plugin selects from
    the specification, those citing a path the change adds or
    changes, and those the project's own tool selects from the
    changed code, e.g. pytest-testmon. Without it, the selected tests
    run with the test runner.
  - `Release`, optional: what runs only before a release, e.g. other
    browsers.

## Coverage

- The project chooses which level covers what. A statement is covered
  by a test at a level that can observe it, as `Test levels:` says.
- Each scenario is covered by one end-to-end test, citing its path,
  e.g. `/scenarios/first-board`.
- A cited case is covered on each operation that lists it, under that
  operation's path, e.g. `/boards/operations/rename/owner`.
- An event of `ui.md` is covered as each variant of the elements it
  changes.
- A definition is covered through the statements that use it.
- A statement no level can observe is tagged `!` and checked in
  review.

A web application in two parts:

```
# Board: technical

Stack:
- Backend: Python 3.14, FastAPI, SQLite through SQLAlchemy 2; schema
  changes are Alembic migrations, applied at start.
- Frontend: React, TypeScript in strict mode, built by Vite.
- One Docker image, behind the host's reverse proxy; configuration
  by environment variables only.

Architecture:
- The frontend is a single-page application; it calls the backend's
  JSON API under `/api/`, and the backend serves its build for every
  other path.
- The operations run on the backend.
- /accounts/operations/choose-language runs on the frontend.
- `backend/`, `frontend/`, `e2e/` for the browser tests.

Conventions:
- The code reads the current time only from one clock, given to the
  application when it is built.
- [!hashed] Passwords are stored only as Argon2id hashes.

Test levels:
- API: pytest and FastAPI's test client; it observes the results and
  the state, and cannot observe the browser.
- Browser: Playwright on Chromium, through the built image; it
  observes the display and the triggers.

Test budget:
- API: at most 1 min on 8 cores.
- Browser: at most 3 min on 8 cores.

Test rules:
- Tests wait on a condition, never for a fixed time.
- A test moves time only through the application's clock.

Checks:
- Full: `./check`, running the tests, Ruff, mypy, tsc, ESLint,
  pip-audit and npm audit.
- Impacted: `./check --tests`, running the tests it is given, with
  pytest-testmon.
```
