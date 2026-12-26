# technical.md

How the software is built and tested: its parts, what is checked in
review, not by a test, and the tests themselves.

## Skeleton

```
# <domain>: technical

Stack:
- <Language, framework, storage, main dependency.>
- <Where it runs, and its configuration.>

Architecture:
- <How the parts talk to each other.>
- <The repository layout.>

Runs on:
- <part>
- <operation>: <part>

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

## <Part>

Role:
- <What the part is for.>

Stack:
- <Language, framework, storage, main dependency.>

Conventions:
- <A code rule of this part.>
```

## Sections

- The anonymous section holds what concerns the whole software:
  `Stack:`, `Architecture:`, `Runs on:`, `Conventions:`,
  `Test levels:`, `Test budget:`, `Test rules:`, then `Checks:`.
- `Test levels:`, `Test budget:` and `Checks:` always; `Stack:` too,
  unless every part has its own; `Architecture:` when the software has
  several parts; the others when the human cares about one.
- Then, when the software has several parts, one section per part:
  `Role:`, always, then `Stack:` and `Conventions:`, each when needed.
- With one part, there is no section: how it is made goes in `Stack:`,
  and the repository layout in `Conventions:`.
- Its statements carry no tag, except a rule another document cites,
  tagged `!`: `[!hashed]`, its path `/technical/general/hashed`, or
  `/technical/server/hashed` in the part Server.

## Parts

- A part is something that runs on its own, and that the others reach
  only through an interface: a server, a single-page application, a
  worker, a mobile application, a command line. A module or
  a library inside one is no part.
- Two parts may share code and storage, e.g. a server and a command line
  that runs the operations on the same database.
- A part is named by its section, and cited by its path:
  `/technical/server`.
- All the parts share one state, the one of the model.

## Where the operations run

- With several parts, the `technical.md` of each domain that has
  operations says where they run, under `Runs on:`; the top-level one,
  for the operations of the top level.
- An item is a part, for every operation of the domain:
  `/technical/backend`. An item naming an operation gives its parts
  instead: `/accounts/operations/choose-language: /technical/frontend`.
- An operation may run on several parts: one item each for the domain, or
  a list after the operation, `<part>, <part>`.
- An interface runs an operation on its own part when that part runs it,
  else on another. When several others do, `Architecture:` says which one
  it calls.
- Operations that make one transition run on the same parts: a refinement
  with the operation it refines, an operation run by an effect with the
  one that runs it.
- With one part, every operation runs on it, and nothing says it.
- Each document of an interface names the part it belongs to, under
  `Part:`, as [the interfaces](README.md#parts-and-interfaces) say. When
  its part does not run the operation, the call may get no answer.

## Where it lives

- The top level has one `technical.md`, for the whole software. It alone
  names the parts.
- It is the root of the specification: it holds in every domain, so
  every domain may cite it, without declaring it, e.g. a part, or a rule
  that mitigates a threat. It cites no domain.
- A domain may have its own, with only `Runs on:`, for its operations,
  and `Conventions:`, those that hold for that domain alone.
- It adds to the top-level one and never contradicts it: a statement
  of the top level holds in every domain.
- `_technical/`, for a large one, has one file per part.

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
- One Docker image, behind the host's reverse proxy; configuration
  by environment variables only.

Architecture:
- The frontend calls the backend's JSON API under `/api/`, and the
  backend serves its build for every other path.
- `backend/`, `frontend/`, `e2e/` for the browser tests.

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

## Backend

Role:
- The JSON API, and the state.

Stack:
- Python 3.14, FastAPI, SQLite through SQLAlchemy 2; schema changes
  are Alembic migrations, applied at start.

Conventions:
- The code reads the current time only from one clock, given to the
  application when it is built.
- [!hashed] Passwords are stored only as Argon2id hashes.

## Frontend

Role:
- The pages, a single-page application in the browser.

Stack:
- React, TypeScript in strict mode, built by Vite.
```

The one of its domain Accounts:

```
# Accounts: technical

Runs on:
- /technical/backend
- /accounts/operations/choose-language: /technical/frontend
```
