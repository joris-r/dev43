# Form: a web application

The specification of a small kanban web application, in `docs/`. Match its form and level of detail, not its content. Its `_design/` holds one static HTML page per section of `ui.md` with a look of its own, with one frame per state and real content in every frame; the page mockup shows each component once. `_design/style.css` carries the look, its values as CSS variables at the top.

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
- [ui.md](ui.md): the page, its elements and events.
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

## Stack

- Server: Python 3.12, Flask, SQLite in `kanban.db` in the working
  directory.
- [!loopback] The server listens on `127.0.0.1:8000` alone.
- Page: plain HTML, CSS and JavaScript, served by the same server.

## Architecture

- A local server and a single web page, which updates without a
  reload.
- The operations run on the server.

## Tests

### Levels

- HTTP: pytest and Flask's test client; it observes the operations,
  their results and the state, and cannot observe the browser.
- Browser: Playwright; it observes the display and the triggers.

### Budget

- HTTP: at most 30 s.
- Browser: at most 1 min.

### Checks

- Full: `./check`, running the tests and Ruff.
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

- The HTTP interface: the cards, for the user's page, foreign pages
  and local programs.
- The database: `kanban.db`, for local programs.

## Threats

### The HTTP interface

- [foreign-page] A foreign page reads or changes the cards.
  - Mitigated: the server listens on the loopback alone, and refuses
    a foreign `Host` or `Origin`.
    - /technical/stack/loopback
    - /api/general/origin
- [!local-request] A local program reads or changes the cards through
  the HTTP interface.
  - Accepted: every card, for any program the user runs.

### The database

- [!local-db] A local program reads or changes `kanban.db`.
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

- [origin] A call whose `Host` is not `127.0.0.1:8000` or
  `localhost:8000`, or whose `Origin`, when present, is not
  `http://<its Host>`: 403, `Forbidden.`; no operation runs.
- [malformed] Any other call whose body is not JSON, or with an
  input missing or not of its type: 400, `Malformed request.`; no
  operation runs.
- [error] An answer with a message reads `{"error": "<message>"}`.

## Show board

`GET /cards` runs /operations/show-board.

- [result] 200 with `cards`.

## Add card

`POST /cards` with `{"title": "write tests"}` runs
/operations/add-card.

- [empty] 400, `Title is empty.`
- [accepted] 201 with `card`.

## Move card

`PATCH /cards/<card>` with `{"direction": "up"}` runs
/operations/move-card.

- [missing] 404, `No card <card>.`
- [up] 200 with `card`.
- [down] 200 with `card`.
- [left] 200 with `card`.
- [right] 200 with `card`.
- [edge] 400, `Cannot move <direction>.`

## Delete card

`DELETE /cards/<card>` runs /operations/delete-card.

- [missing] 404, `No card <card>.`
- [removed] 204.
````

## `ui.md`

````markdown
# UI

## Page Board

At `/`.

### View

1. [banner] Error banner; initially hidden.
2. [columns] The three columns, side by side, in **column order**.
   1. [name] Its name: "To do" for `todo`, "Doing" for `doing`,
      "Done" for `done`.
   2. [title] In To do only: a text field, with the placeholder
      `New card`; initially empty.
   3. [cards] Its cards in the last ./events/show/result, by
      position.
      1. [card] A card: its title.
         1. [delete] Button "×".
3. [pad] Move pad, next to the card it is open on; initially hidden.
   1. [direction] Four arrows in a cross, a choice of a direction:
      "↑" for `up` above, "↓" for `down` below, "←" for `left` on
      the left, "→" for `right` on the right.
   2. [close] Button "Close".

- [edge] An arrow is disabled when its move would be the case
  /operations/move-card/edge.

### Events

- [show] On any of:
  - arrival
  - ./events/title-change/accepted
  - ./events/delete/missing
  - ./events/delete/removed
  - ./events/direction/missing
  - ./events/direction/up
  - ./events/direction/down
  - ./events/direction/left
  - ./events/direction/right

  Does:
  - runs /operations/show-board

  Outcomes:
  - [result]
    - ./view/cards show its cards
  - [no-answer]
    - ./view/banner shows "Server unreachable."

- [title-change] On change of ./view/title:
  - runs /operations/add-card

  Outcomes:
  - [empty]
    - ./view/banner shows "Title is empty."
  - [accepted]
    - ./view/title empty
    - ./view/banner hidden
  - [no-answer]
    - ./view/banner shows "Server unreachable."

- [title-escape] On escape on ./view/title:
  - ./view/title empty

- [card] On click on a ./view/card:
  - ./view/pad is open on the card, also when open on another

- [delete] On click on a ./view/delete:
  - runs /operations/delete-card with `card` from the card of
    ./view/delete

  Outcomes:
  - [missing]
    - ./view/banner shows "This card no longer exists."
  - [removed]
    - ./view/banner hidden
    - ./view/pad hidden, if open on that card
  - [no-answer]
    - ./view/banner shows "Server unreachable."

- [direction] On change of ./view/direction:
  - runs /operations/move-card with `card` from the card ./view/pad
    is open on

  Outcomes:
  - [missing]
    - ./view/banner shows "This card no longer exists."
    - ./view/pad hidden
  - [up]
    - ./view/banner hidden
    - ./view/pad hidden
  - [down]
    - ./view/banner hidden
    - ./view/pad hidden
  - [left]
    - ./view/banner hidden
    - ./view/pad hidden
  - [right]
    - ./view/banner hidden
    - ./view/pad hidden
  - [edge]
    - ./view/banner shows "Cannot move there."
  - [no-answer]
    - ./view/banner shows "Server unreachable."

- [close] On click on ./view/close:
  - ./view/pad hidden

- [pad] On escape on ./view/pad:
  - ./view/pad hidden
````

## `scenarios.md`

````markdown
# Scenarios

## First card

The board is empty.

1. The user types "write tests" and presses Enter.
2. The card appears in To do, and the field is empty again.
3. They click the card, then "→", twice: the card is in Done.
4. They click the card: its Move pad has only "←" enabled.

## Clearing done work

The board holds "write tests" in Done.

1. The user clicks "×" on it.
2. The board is empty.
3. They reload the page: the board is still empty.

## Prioritizing

To do holds "write tests", then "fix bug".

1. The user clicks "fix bug", then "↑".
2. To do shows "fix bug", then "write tests".
3. They reload the page: the order is kept.

## Foreign page

Plays: /security/threats/the-http-interface/foreign-page.

The board holds "write tests" in To do.

1. A foreign page sends `POST /cards` with `{"title": "spam"}` as plain
   text.
2. It is refused, 403.
3. The user reloads the page: the board holds only "write tests".
````
