# Form: a web application

The specification of a small kanban web application, in `docs/`. Match its form and level of detail, not its content. Its `_design/` holds one static HTML page per element of `ui.md` with a look of its own, with one frame per state and real content in every frame; the page mockup shows each component once. `_design/style.css` carries the look, its values as CSS variables at the top.

## `README.md`

````markdown
# Kanban documentation

- [overview.md](overview.md): what the app is for.
- [technical.md](technical.md): stack and architecture.
- [security.md](security.md): what is defended, from whom.
- [_design/](_design/): mockups of the look, checked by eye.
- [model.md](model.md): what is stored, sets the vocabulary.
- [operations.md](operations.md): what each action does to it.
- [api.md](api.md): the HTTP interface the page calls.
- [ui.md](ui.md): the page and its actions.
- [scenarios.md](scenarios.md): typical use.
````

## `overview.md`

````markdown
# Overview

A kanban to-do board, as a local web application. A didactic project,
for a single user on their own machine: cards move from To do to Done.

## Non-goals

- No accounts, sharing or remote access.
- No custom columns.
````

## `technical.md`

````markdown
# Technical

- A local server and a single web page.
- Server: Python 3.12, Flask, SQLite in `kanban.db` in the working
  directory. Listens on `127.0.0.1:8000`.
- Page: plain HTML, CSS and JavaScript, served by the same server.
  It updates without a reload.
- Test levels:
  - HTTP: the operations, their results and the state.
  - Browser: the display and the triggers.
````

## `security.md`

````markdown
# Security

## Assets

- The cards, which only the user reads and changes.

## Actors

- A foreign page: a page of another site, open in the user's browser.
- A local program: any other program on the user's machine.

## Boundaries

- The HTTP interface: the user's page, foreign pages and local
  programs.
- The database, `kanban.db`: local programs.

## Threats

### The HTTP interface

- [foreign-page] A foreign page reads or changes the cards.
  - Mitigated: the server listens on the loopback alone, and refuses
    a foreign `Host` or `Origin`.
    - /technical
    - /api/general/origin
- [local-request] A local program reads or changes the cards through
  the HTTP interface.
  - Accepted: every card, for any program the user runs.

### The database

- [local-db] A local program reads or changes `kanban.db`.
  - Accepted: every card, for any program the user runs.
````

## `model.md`

````markdown
# Model

## State

Everything the application stores.

- `cards: set of /model/card`, all the cards.

Invariants:
- [contiguous] In each column, the positions of its cards run from 1
  to their number, each used once.

Definitions:
- [order] The **board order**: the cards by column, in **column
  order**, then by position.

## Card

Something the user has to do.

Entity:
- `title: string`, what to do.
- `column: /model/column`, the card's stage.
- `position: integer`, the card's place in its column, 1 at the top.

Invariants:
- [trimmed] Its `title` is not empty, with no whitespace at its start
  or end.

## Column

A stage of work.

One of:
- `todo`
- `doing`
- `done`

Definitions:
- [order] The **column order**: `todo`, `doing`, then `done`.
````

## `operations.md`

````markdown
# Operations

## Initial state

- [empty] The board holds no card.

## Show board

Cases:
- [result] Result: `cards: list of /model/card`, all cards, in
  **board order**.

## Add card

Inputs:
- `title: string`

Cases:
1. [empty] When `title` is empty once trimmed.
2. [accepted] Otherwise:
   - Effect: a new card `<card>`: `title` trimmed, in `todo`, at the
     position after its last card.
   - Result: `card: /model/card`, `<card>`.

## Move card

Records the progress or the priority of a card.

Inputs:
- `card: /model/card`
- `direction: one of up, down, left, right`

Cases:
1. [missing] When `card` names no card.
2. [up]
   - When all of:
     - `direction` is `up`;
     - `card` is not at the top of its column.
   - Effect: `card` swaps positions with the card above it.
   - Result: `card: /model/card`, `card`.
3. [down]
   - When all of:
     - `direction` is `down`;
     - `card` is not at the bottom of its column.
   - Effect: `card` swaps positions with the card below it.
   - Result: `card: /model/card`, `card`.
4. [left]
   - When all of:
     - `direction` is `left`;
     - `card` is not in `todo`.
   - Effect:
     - `card` is in the previous column, at the position after its
       last card;
     - in the column it left, the cards below it move up one
       position.
   - Result: `card: /model/card`, `card`.
5. [right]
   - When all of:
     - `direction` is `right`;
     - `card` is not in `done`.
   - Effect:
     - `card` is in the next column, at the position after its last
       card;
     - in the column it left, the cards below it move up one
       position.
   - Result: `card: /model/card`, `card`.
6. [edge] Otherwise.

## Delete card

Inputs:
- `card: /model/card`

Cases:
1. [missing] When `card` names no card.
2. [removed] Otherwise:
   - Effect:
     - `card` is no longer stored;
     - in its column, the cards below it move up one position.
````

## `api.md`

````markdown
# API

## General

JSON in and out; a card reads `{"id": 1, "title": "write tests",
"column": "todo", "position": 1}`, with an id no other card has; an
input typed as a card is its id.

- [origin] A request whose `Host` is not `127.0.0.1:8000` or
  `localhost:8000`, or whose `Origin`, when present, is not
  `http://<its Host>`: 403, `Forbidden.`; no operation runs.
- [malformed] Any other request whose body is not JSON, or with an
  input missing or not of its type: 400, `Malformed request.`; no
  operation runs.
- [error] An answer with a message reads `{"error": "<message>"}`.

## Show board

`GET /cards` runs /operations/show-board.

- [result] 200 with the cards.

## Add card

`POST /cards` with `{"title": "write tests"}` runs
/operations/add-card.

Answers, by case:
- [accepted] 201 with the new card.
- [empty] 400, `Title is empty.`

## Move card

`PATCH /cards/<id>` with `{"direction": "up"}` runs
/operations/move-card.

Answers, by case:
- [up] 200 with the card.
- [down] 200 with the card.
- [left] 200 with the card.
- [right] 200 with the card.
- [edge] 400, `Cannot move <direction>.`
- [missing] 404, `No card <id>.`, `<id>` the id given.

## Delete card

`DELETE /cards/<id>` runs /operations/delete-card.

Answers, by case:
- [removed] 204.
- [missing] 404, `No card <id>.`, `<id>` the id given.
````

## `ui.md`

````markdown
# UI

## General

- [current] The page shows the board as stored: it runs
  /operations/show-board when opened, and follows each operation it
  runs, through the API.

## Board page

At `/`.

Shows, top to bottom:
- [banner] the Error banner;
- [columns] the three Columns, side by side, in **column order**.

## Error banner

Shows, by state:
- [hidden] Page opened, or an operation succeeds: hidden.
- [message] An answer with a message: that message.
- [unreachable] An operation gets no answer: `Server unreachable.`

## Column

Shows, top to bottom:
- [name] its name: "To do" for `todo`, "Doing" for `doing`, "Done"
  for `done`;
- [add] the Add form, in To do only;
- [cards] its Cards, in **board order**.

## Add form

Shows:
- [field] a text field, empty when the page opens, with the
  placeholder `New card`.

Actions:
- [add] Enter, or focus leaving the field, with text in it: runs
  /operations/add-card with the text as title; once it succeeds, the
  field is empty.
- [cancel] Esc in the field: the field is empty; nothing runs.

## Card

Shows:
- [title] its title, then a "×" button.

Actions:
- [delete] "×" clicked: runs /operations/delete-card with the card,
  without confirmation.
- [pad] Clicked elsewhere: opens the Move pad on it.

## Move pad

Shows, by state:
- [closed] Page opened: hidden.
- [open] Opened on a card, also when open on another: next to that
  card, four arrows in a cross, "↑" above, "↓" below, "←" left, "→"
  right; an arrow is disabled when its move would be the case
  /operations/move-card/edge.
- [dismissed] An arrow clicked, Esc, its card deleted, or a click
  outside the pad and the cards: hidden.

Actions:
- [move] An arrow clicked: runs /operations/move-card with the card
  and the arrow's direction: `up` for "↑", `down` for "↓", `left`
  for "←", `right` for "→".
````

## `scenarios.md`

````markdown
# Scenarios

## First card

The board is empty.

- The user types "write tests" and presses Enter.
- The card appears in To do, and the field is empty again.
- They click the card, then "→", twice: the card is in Done.
- They click the card: its Move pad has only "←" enabled.

## Clearing done work

The board holds "write tests" in Done.

- The user clicks "×" on it.
- The board is empty.
- They reload the page: the board is still empty.

## Prioritizing

To do holds "write tests", then "fix bug".

- The user clicks "fix bug", then "↑".
- To do shows "fix bug", then "write tests".
- They reload the page: the order is kept.

## Foreign page

Plays /security/threats/the-http-interface/foreign-page. The board holds "write tests" in
To do.

- A foreign page sends `POST /cards` with `{"title": "spam"}` as plain
  text.
- It is refused, 403.
- The user reloads the page: the board holds only "write tests".
````
