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
- <How the software is laid out, e.g. what serves the pages.>
- <The repository layout.>

Channels:
- [!<tag>] <Part> to <part>, <over what>: <what may happen to a message>.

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

<What data the part carries.>

Instances:
- <one, or one per what>

Stack:
- <Language, framework, storage, main dependency.>

Conventions:
- <A code rule of this part.>
```

That of another domain, or of the top level:

```
# <domain>: technical

Conventions:
- <A code rule of this domain alone.>
```

## Sections

- The anonymous section holds what concerns the whole software:
  `Stack:`, `Architecture:`, `Channels:`, `Conventions:`, `Test levels:`,
  `Test budget:`, `Test rules:`, then `Checks:`.
- `Test levels:`, `Test budget:` and `Checks:` always; `Stack:` too,
  unless every part has its own; `Architecture:` and `Channels:` when the
  software has several parts; the others when one matters.
- Then, when the software has several parts, one section per part:
  its [description](README.md#descriptions), always: the data it carries;
  then `Instances:`, always, `Stack:` and `Conventions:`, each when needed.
- With [one part](#parts), there is no section: how it is made goes in
  `Stack:`, and the repository layout in `Conventions:`.
- Its statements carry no tag, except one another document cites,
  tagged `!`: `[!hashed]`, its path `/common/technical/general/hashed`, or
  `/common/technical/server/hashed` in the part Server. It is a
  [rule of the code](#rules-and-facts), under `Conventions:`, or a fact of
  the environment, under `Stack:` or `Channels:`.

## Parts

Some software is a
[distributed system](https://en.wikipedia.org/wiki/Distributed_computing):
several places, each with its own data, that work together only by messages.
Each acts on its own, they have no common clock, and each may fail alone.
Taken as given: a name, a place, a value, and "at once", for what nothing
can see half done.

- A **part** is a named place that carries values, its data. The name may
  stand for many places of the same kind. The project chooses its parts. A
  guide: two pieces of data that cannot be read or changed together, at
  once, are in two parts.
- An **instance** is one of the places that a part names. A part has one, or
  many, and `Instances:` says what each is for, e.g. `one per browser`.
- Each instance carries its own data and acts on its own: it knows nothing
  of the others but what a message told it. Data is in one instance; what
  another has of it is a copy.
- Programs that work together on the same data are one part, whatever runs
  them: a server and a command line on one database, or a service run in ten
  copies on one database, which is one instance.
- A part is named by its section, and cited by its path:
  `/common/technical/server`.
- Software in one part, whose instances never exchange a message, names no
  part, and has no `Part:` in any document.

Examples:

- a web application: the server, one; the browser, one per browser; the
  tab, one per page open;
- a mobile application used offline: the server, one; the phone, one per
  phone;
- microservices: each service with its own database, one;
- a command line on local files: one part, nothing to write.

## Channels

- A **message** is a value that leaves an instance and may reach another.
- A **channel** is a way for messages from the instances of one part to
  those of another, or of the same, and what may happen to them on it.
- `Channels:` has one tagged item per channel, with a `!`: a
  [fact of the environment](#rules-and-facts), what a library does by
  default included. It says over what the messages go, and what may happen
  to them: lost, late, received twice, or in another order.
- Without a channel, two parts cannot tell each other anything, e.g. two
  tabs. An answer comes back on the channel of its call.
- The first message of an instance may come with its start: a value of
  another instance, received before it does or shows anything. Its channel
  says so, e.g. "[!browser-tab] Browser to Tab, as the page loads: what the
  browser keeps, read at once, before anything is shown". The value is a copy,
  already old, that the [initial state](operations.md#on-one-instance) may
  use.
- An answer may come in the same message as another, so it is never lost
  alone. The calls stay separate in the specification: the server still runs
  one operation, then the other. The channel says when:
  - with the start of an instance, e.g. a page rendered by its server:
    "[!server-page] Server to Page, as the page loads: the answers to the
    calls of its `arrival`, received before anything is shown";
  - with the answer it follows, e.g. "[!page-server] Page to Server, over
    HTTP: ...; the answer to a change brings the one to the refresh that
    follows it".

  What the interface then says is in [ui.md](ui.md#an-answer-that-comes-with-another).
- What the project does about it is a behavior, in the document of its
  interface, e.g. in `ui.md`: "[once] A call is sent once: only a new act of
  the person sends it again."

What a channel may do to a message, for some of them; any may be late,
without limit:

| Channel | Lost | Twice | Another order |
|---|---|---|---|
| TCP, or a WebSocket over it | when the connection breaks | no | no |
| HTTP, one request and its answer | when the connection breaks | if the client sends again | between two requests |
| Queue, delivery at least once | no | yes | often |
| Email | yes, sometimes without notice | rarely | yes |

## Grammar

The notation is the one of [README.md](README.md#grammar), as is `tag`. In
`_technical/`, each section is a file, its title in place of the heading.

```
document    ::= of-common | of-a-domain
of-common   ::= [ stack ] [ architecture ] [ channels ] [ conventions ]
                levels budget [ rules ] checks { part }
of-a-domain ::= conventions
part        ::= "## " <name> description instances
                [ stack ] [ conventions ]
channels    ::= "Channels:"     { "- [!" tag "] " <part> " to " <part> ", "
                                  <over what, and what may happen> "." }
instances   ::= "Instances:"    "- " <one, or one per what>

stack       ::= "Stack:"        { "- " [ "[!" tag "] " ] <choice, or fact
                                  of the environment> "." }
architecture
            ::= "Architecture:" { "- " <choice> "." }
conventions ::= "Conventions:"  { "- " [ "[!" tag "] " ] <rule> "." }
description ::= <the data the part carries>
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
- One `part` alone is there only when its instances exchange messages. With
  a `part`, `architecture` and `channels` are there.
- `of-a-domain` is also the form of the one of the top level.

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
- **A fact of the environment,** under `Stack:` or `Channels:`: nothing in
  the repository
  shows it, e.g. `The carrier's gateway limits requests per address.` It
  names who provides it, but for a channel. The human guarantees it, when it is added and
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
  repository; each tagged fact of `Stack:` names who provides it.
- **Agreement:** the statements of a part or of a domain hold with those of
  the whole software.

## Where it lives

- The `technical.md` of [`common`](README.md#what-common-gives) is for the
  whole software. It alone names the parts. Every domain depends on
  `common`, so every domain may cite it, e.g. a part, or a rule that
  mitigates a threat. It cites no other domain.
- Another domain may have its own, with only `Conventions:`, those that
  hold for that domain alone.
- So may the top level, for the `Conventions:` that cite a domain.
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

A web application in three parts:

```
# Common: technical

Stack:
- One Docker image, behind the host's reverse proxy; configuration
  by environment variables only.

Architecture:
- The backend answers its JSON API under `/api/`, and serves the build of
  the frontend for every other path.
- `backend/`, `frontend/`, `e2e/` for the browser tests.

Channels:
- [!tab-backend] Tab to Backend, over HTTP, through Browser, which adds its
  token: a request or its answer may be lost, or late without limit; two
  requests may arrive in another order.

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

Carries the accounts and the boards.

Instances:
- one

Stack:
- Python 3.14, FastAPI, SQLite through SQLAlchemy 2; schema changes
  are Alembic migrations, applied at start.

Conventions:
- The code reads the current time only from one clock, given to the
  application when it is built.
- [!hashed] Passwords are stored only as Argon2id hashes.

## Browser

Carries the token of the session, shared by its tabs.

Instances:
- one per browser

## Tab

Carries what a page shows, and what is typed in it: a single-page
application.

Instances:
- one per page open

Stack:
- React, TypeScript in strict mode, built by Vite.
```
