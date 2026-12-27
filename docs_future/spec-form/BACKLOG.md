# Form of the specification

Six changes of the form, in one beta before 5.0.0, so that projects
migrate once. Under way: `docs/` is written, the skills and the scripts
follow.

Settled on 2026-12-27:

- A domain without a `model.md` stores nothing and defines no type.
- `Inputs:` of an anonymous section becomes `Default inputs:`.
- The free paragraph is one paragraph, named a description, also allowed
  under the title; only when the name is not enough.
- [migrate_beta.py](migrate_beta.py) moves to `scripts/` for the two
  projects on a beta, Gilda and tool-lending, and is deleted at 5.0.0. The
  step To 5.0 of `dev43:migrate` gives the new form directly. No patch of
  `docs_future/` to convert: neither project has one.

## State always written

- The first section of `model.md` is always the state.
- A domain that stores nothing says so: "Stores nothing."
- Today, a missing state is either none or forgotten.

## Free paragraph in place of `Meaning:`

- Any section may start with one, before its clauses.
- It says what the thing is. A behavior found only there is a missing
  statement.
- `Purpose:` of the index and `Role:` of a part become this paragraph,
  required where they are today: the top-level index, each part.

## `technical.md` in `common`

- It moves to `docs/common/`: the last exception to the dependency rule
  goes.
- `/dev43:init` creates `common`, which always exists. Every domain and
  the top level still list it under `Depends on:`, so that a reader who
  does not know Dev43 sees it.
- The top level keeps a `technical.md` like the one of a domain:
  `Runs on:` for its operations, and the conventions that cite a domain.
- `/technical/backend` becomes `/common/technical/backend`.

## An event is a sub-section

- In `ui.md`, each event is a `###` under its page, dialog or component,
  after the clauses of the page: `Route:` or `Given:`, `Text:`, `View:`,
  `Rules:`.
- Its clauses: `On:`, `Does:`, `Invalid:`, `Outcomes:`, `No answer:`.
  `Events:` goes, and `On:` is the one form of a trigger.
- `###` is only for the events of `ui.md`: the one sub-section with
  clauses of its own.
- `ui.md` or `_ui/`, as today. In `_ui/page-board.md`, the title stands for
  the `##`, so an event is a `##`: still a sub-section of the page.
- The paths and `./` stay as they are: `/ui/page-board/title`,
  `/ui/page-board/save-click/renamed`, `./title` inside an event.
- The heading of an event is the segment of its path, in place of its tag:
  - its path needs a test, as its tag does today, also when it has no
    outcome;
  - it differs from the tags of the elements of its page;
  - it takes no `!`: only its outcomes can.
- Cost: an event of two lines takes about seven; Gilda has about 120
  events.

```
# Board: ui

## Page Board

Route:
- `/boards/<id>`

View:
1. [save] Button "Save".

### save-click

On:
- click on ./save

Does:
- runs /boards/operations/rename

Outcomes:
- [renamed]
  - goes to Page Home
```

## A trigger by operation

- A trigger may be a run of an operation, sent from anywhere in the same
  UI, by the outcomes it lists:

```
On:
- arrival
- /operations/register-member: signed-out, not-managed, registered
- /operations/remove-member: any answer, none included
```

- It suits the refresh of a page: a new dialog running the same operation
  is covered without a change of the page.
- The trigger by the path of an outcome stays, to react to one event.
- `dev43:soundness` checks that a page refreshes after each operation that
  changes what it shows.

## A shared answer is a default

- In the anonymous section of an interface, the clauses a run, a call or a
  send may replace say so by their name:
  - `ui.md`: `Default outcomes:`, `Default no answer:`;
  - `api.md`: `Default answers:`, `Default failure:`;
  - `outbound.md`: `Default failure:`, `Default delivery:`.
- The closest answer still applies, `common` last. No statement overrides
  another: the exception is announced where the default is read.
- `Rules:`, `Format:` and `Invalid:` keep their names: they add up.

## To carry

- `docs/specification/`, then the skills, `check.py` and its tests,
  `/dev43:init`, the examples.
- In each file of `skills/specification/` the change touches, remove the
  lines that `core` already says, or that the skeleton shows and
  `check.py` checks.
- `dev43:migrate`: a script for most of it, the patches of `docs_future/`
  included.
