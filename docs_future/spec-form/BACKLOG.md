# Form of the specification

Four changes of the form, in one beta before 5.0.0, so that projects
migrate once. Waiting: the human thinks it over, and Gilda finishes its
current migration first.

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

## A page is a document

- `_ui/` always, also for one page: one document per page, dialog or
  component, and `general.md` for what they share. `ui.md` goes.
- The anonymous section holds `Route:` or `Given:`, `Text:`, `View:` and
  `Rules:`.
- Each event is a section: `On:`, `Does:`, `Invalid:`, `Outcomes:`,
  `No answer:`.
- An outcome is a tag of its section, no longer nested under an event.
- The paths stay: `/ui/page-board/title`, without `general`, and
  `/ui/page-board/save-click/renamed`. An element and an event of a page
  never share a name.
- In `_ui/`, `./` stands for the page, also inside an event.
- Cost: an event of two lines takes about seven; Gilda has about 120
  events.

```
# Board: Page Board

Route:
- `/boards/<id>`

View:
1. [save] Button "Save".

## save-click

On:
- click on ./save

Does:
- runs /boards/operations/rename

Outcomes:
- [renamed]
  - goes to Page Home
```

## To carry

- `docs/specification/`, then the skills, `check.py` and its tests,
  `/dev43:init`, the examples.
- `dev43:migrate`: a script for most of it, the patches of `docs_future/`
  included.
