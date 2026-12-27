# technical.md

How the software is built and tested: its parts, what is checked in
review, not by a test, and the tests themselves.

The [grammar](#grammar) gives the form, the [semantics](#semantics) what a
statement binds, and what is left open.

## Skeleton

```
# Common: technical

Stack:
- <Language, framework, storage, main dependency.>
- <Where it runs, and its configuration.>
- [!<tag>] <A fact of the environment another document cites, and who
  provides it.>

Architecture:
- <How the parts talk to each other.>
- <The repository layout.>

Conventions:
- <A code rule that matters.>
- [!<tag>] <A rule of the code another document cites, e.g. a mitigation
  of `security.md`.>

Test levels:
- <Level>: <tool>; it observes <what>, and cannot observe <what>.

Test budget:
- <Suite>: at most <duration> on <machine>.

Test rules:
- <A test rule that matters.>

Checks:
- Full: `<command>`, running <tests, lint, types, audit>.
- Impacted: `<command>`, running the tests it is given.
- Release: `<command>`, running <what>.

## <Part>

<What the part is for.>

Stack:
- <Language, framework, storage, main dependency.>

Conventions:
- <A code rule of this part.>
```

That of another domain, or of the top level:

```
# <domain>: technical

Runs on:
- <part>
- <operation>: <part>

Conventions:
- <A code rule of this domain alone.>
```

## Sections

- The anonymous section holds what concerns the whole software:
  `Stack:`, `Architecture:`, `Conventions:`, `Test levels:`,
  `Test budget:`, `Test rules:`, then `Checks:`.
- `Test levels:`, `Test budget:` and `Checks:` always; `Stack:` too,
  unless every part has its own; `Architecture:` when the software has
  several parts; the others when one matters.
- Then, when the software has several parts, one section per part:
  its [description](README.md#descriptions), always: what it is for; then
  `Stack:` and `Conventions:`, each when needed.
- With one part, there is no section: how it is made goes in `Stack:`,
  and the repository layout in `Conventions:`.
- Its statements carry no tag, except one another document cites,
  tagged `!`: `[!hashed]`, its path `/common/technical/general/hashed`, or
  `/common/technical/server/hashed` in the part Server. It is a
  [rule of the code](#rules-and-facts), under `Conventions:`, or a fact of
  the environment, under `Stack:`.

## Parts

- A part is something that runs on its own, and that the others reach
  only through an interface: a server, a single-page application, a
  worker, a mobile application, a command line. A module or
  a library inside one is no part.
- Two parts may share code and storage, e.g. a server and a command line
  that runs the operations on the same database.
- A part is named by its section, and cited by its path:
  `/common/technical/server`.
- All the parts share one state, the one of the model.

## Grammar

The notation is the one of [README.md](README.md#grammar), as is `tag`;
`operation-path` is the path of an operation. In `_technical/`, each
section is a file, its title in place of the heading.

```
document    ::= of-common | of-a-domain
of-common   ::= [ stack ] [ architecture ] [ runs-on ] [ conventions ]
                levels budget [ rules ] checks { part }
of-a-domain ::= [ runs-on ] [ conventions ]
part        ::= "## " <name> description [ stack ] [ conventions ]

stack       ::= "Stack:"        { "- " [ "[!" tag "] " ] <choice, or fact
                                  of the environment> "." }
architecture
            ::= "Architecture:" { "- " <choice> "." }
runs-on     ::= "Runs on:"      { "- " ( part-path
                                | operation-path ": " part-path
                                  { ", " part-path } ) }
conventions ::= "Conventions:"  { "- " [ "[!" tag "] " ] <rule> "." }
description ::= <what the part is for>
levels      ::= "Test levels:"  level { level }
level       ::= "- " <level> ": " <tool> "; it observes " <what>
                [ ", and cannot observe " <what> ] "."
budget      ::= "Test budget:"  { "- " <suite> ": at most " <duration>
                                  " on " <machine> "." }
rules       ::= "Test rules:"   { "- " <rule> "." }
checks      ::= "Checks:"       check { check }
check       ::= "- " ( "Full" | "Impacted" | "Release" ) ": `" <command>
                "`" [ ", " <what it runs> ] "."
part-path   ::= "/common/technical/" <part>
```

- `checks` has `Full`, and each at most once.
- `stack` is in the anonymous section or in every part.
- There are no `part`, or two and more. With them, `architecture` is
  there, and each domain with operations has a document with `runs-on`, as
  has the top level for its own.
- `of-a-domain` is also the form of the one of the top level. The `runs-on`
  of `common` is for its own operations.

## Semantics

### What is written, and what is not

- **Written:** it binds. The code follows it everywhere, in the part or the
  domain of its section, or in the whole software. Changing it is a change
  of the specification.
- **Not written, and easy to undo:** it is free, e.g. a routine library of
  the stack, a file name, a pattern of the code.
- **Not written, and costly to undo:** it goes to the human, who approves
  it as an addition, e.g. a new service, a new storage, a structuring
  dependency, an outside service that receives data.

### Rules and facts

A tagged statement may carry a mitigation of `security.md` alone, so
someone answers for it:

- **A rule of the code,** under `Conventions:`: reading the repository is
  enough to answer yes or no, e.g. `Passwords are stored only as Argon2id
  hashes.` An agent checks it at each change that touches what it covers.
- **A fact of the environment,** under `Stack:`: nothing in the repository
  shows it, e.g. `The carrier's gateway limits requests per address.` It
  names who provides it. The human guarantees it, when it is added and
  each time the hosting changes. A wrong one makes the mitigation false,
  without any alert.

What a test can observe at a reasonable cost is neither: it goes in the
document of its interface, with its test.

### Levels and budgets

- Together, the levels observe all that is tested. A new kind of statement,
  e.g. the first email, adds to a level in the same change.
- A budget is a limit, on its machine; on another, an overrun is a hint.
  An overrun is a failure: the tests get faster, or move to a cheaper
  level that observes the same. Raising the budget is a decision of the
  human, or in a supervised run of the orchestrator, which logs it.

### Obligations

- **Observable:** each statement of the specification without `!` is
  observed by at least one level.
- **Decidable:** each tagged rule can be answered by reading the
  repository; each tagged fact names who provides it.
- **Agreement:** the statements of a part or of a domain hold with those of
  the whole software.

## Where the operations run

- With several parts, the `technical.md` of each domain that has
  operations says where they run, under `Runs on:`; so does that of the
  top level, for its own operations.
- An item is a part, for every operation of the domain:
  `/common/technical/backend`. An item naming an operation gives its parts
  instead:
  `/accounts/operations/choose-language: /common/technical/frontend`.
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

- The `technical.md` of [`common`](README.md#what-common-gives) is for the
  whole software. It alone names the parts. Every domain depends on
  `common`, so every domain may cite it, e.g. a part, or a rule that
  mitigates a threat. It cites no other domain.
- Another domain may have its own, with only `Runs on:`, for its
  operations, and `Conventions:`, those that hold for that domain alone.
- So may the top level: `Runs on:` for its own operations, and the
  `Conventions:` that cite a domain.
- These add to that of `common` and never contradict it: it holds in every
  domain.
- `_technical/`, for a large one, has one file per part.

## What it holds

- What is checked in review, not by a test: the stack, the parts,
  the conventions; and the tests.
- A statement a test can observe through an interface goes in that
  interface's document: a refused request in `api.md`, a redirect in
  `ui.md`, what a send answers in `outbound.md`; and a response time
  in `performance.md`, a logo in the design. `technical.md` keeps
  the tool behind it, e.g. the mail server.
- By the silver rule, a choice that does not matter is left open.

## Tests

- `Test levels:`: one item per level, from the cheapest to the most
  expensive: its tool, what it observes and what it cannot. With a `performance.md`, a level observes the
  response times, on data seeded to its sizes.
- `Test budget:`: one item per suite, from its first test: the longest
  its run may take, on a given machine. Each run reports its
  duration and its slowest tests.
- `Test rules:`: the test rules that matter, e.g. a real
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

- A statement is covered by a test at the cheapest level that can observe
  it, as `Test levels:` says.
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
# Common: technical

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

The JSON API, and the state.

Stack:
- Python 3.14, FastAPI, SQLite through SQLAlchemy 2; schema changes
  are Alembic migrations, applied at start.

Conventions:
- The code reads the current time only from one clock, given to the
  application when it is built.
- [!hashed] Passwords are stored only as Argon2id hashes.

## Frontend

The pages, a single-page application in the browser.

Stack:
- React, TypeScript in strict mode, built by Vite.
```

The one of its domain Accounts:

```
# Accounts: technical

Runs on:
- /common/technical/backend
- /accounts/operations/choose-language: /common/technical/frontend
```
