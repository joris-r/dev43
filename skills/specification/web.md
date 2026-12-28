# Form: a web application

The specification of a small kanban web application, in `docs/`. Match its form and level of detail, not its content. Its `_design/` holds one static HTML page per section of `ui.md` with a look of its own, here `page-board.html` alone, with one frame per look, several shown in one frame when they can occur together, one frame of difficult content, and real content in every frame. `_design/style.css` carries the look, its values as CSS variables at the top.

## `README.md`

````markdown
# Kanban: index

A kanban to-do board, as a local web application. A didactic
project, for a single user on their own machine: cards move from To
do to Done.

Non-goals:
- No accounts, sharing or remote access.
- No custom columns.

Depends on:
- [/common](common/README.md): how the software is built and tested.

Documents:
- [security.md](security.md): what is defended, from whom.
- [_design/](_design/): mockups of the look, checked by eye.
- [model.md](model.md): what is stored, sets the vocabulary.
- [operations.md](operations.md): what each action does to it.
- [api.md](api.md): the HTTP interface the page calls.
- [ui.md](ui.md): the page, its elements and events.
- [scenarios.md](scenarios.md): typical use.
````

## `common/README.md`

````markdown
# Common: index

Documents:
- [technical.md](technical.md): stack and architecture.
````

## `common/technical.md`

````markdown
# Common: technical

Architecture:
- A local server and a single web page, which calls it over HTTP and
  updates without a reload.

Channels:
- [!page-server] Page to Server, over HTTP on the loopback: an answer is
  lost when the server stops; two requests may arrive in another order.

Test levels:
- HTTP: pytest and Flask's test client; it observes the operations,
  their results and the state, and cannot observe the browser.
- Browser: Playwright; it observes the display and the triggers.

Test budget:
- HTTP: at most 30 s.
- Browser: at most 1 min.

Checks:
- Full: `./check`, running the tests and Ruff.

## Server

Carries the cards.

Instances:
- one

Stack:
- Python 3.12, Flask, SQLite in `kanban.db` in the working directory.

Conventions:
- [!loopback] It listens on `127.0.0.1:8000` alone.

## Page

Carries what the board shows, in the browser.

Instances:
- one per page open

Stack:
- Plain HTML, CSS and JavaScript.
````

## `security.md`

````markdown
# Kanban: security

Assets:
- Cards: only the user reads and changes them.

Actors:
- Foreign page: a page of another site, open in the user's browser.
- Local program: any other program on the user's machine.

## The HTTP interface

Exposes:
- Cards, for Foreign page and Local program: the calls of the API.

Threats:
- [foreign-page] A foreign page reads or changes the cards.
  - Mitigated: the server listens on the loopback alone, and refuses
    a foreign `Host` or `Origin`.
    - /common/technical/server/loopback
    - /api/general/origin
- [!local-request] A local program reads or changes the cards through
  the HTTP interface.
  - Accepted: every card, for any program the user runs.

## The database

Exposes:
- Cards, for Local program: the file `kanban.db`.

Threats:
- [!local-db] A local program reads or changes `kanban.db`.
  - Accepted: every card, for any program the user runs.
````

## `model.md`

````markdown
# Kanban: model

## State

Everything the application stores.

Part:
- /common/technical/server

State:
- `cards: set of /model/card`, all the cards.

Invariants:
- [contiguous] In each column, the positions of its cards run from 1
  to their number, each used once.

Definitions:
- [board-order] `board-order(cards: set of /model/card): list of /model/card`:
  `cards` by column, in the order of `column-order()`, then by
  position.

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
- [column-order] `column-order(): list of /model/column`: `todo`,
  `doing`, then `done`.
````

## `operations.md`

````markdown
# Kanban: operations

Part:
- /common/technical/server

Initial state:
- [empty] The board holds no card.

## Show board

Cases:
- [result] Result: `cards: list of /model/card`,
  `board-order(state.cards)`.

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
# Kanban: api

Part:
- /common/technical/server

Format:
- JSON in and out; a card reads `{"id": 1, "title": "write tests",
  "column": "todo", "position": 1}`, with an id no other card has; an
  input typed as a card is its id.
- [error] An answer with a message reads `{"error": "<message>"}`.

Invalid:
1. [origin] When the `Host` is not `127.0.0.1:8000` or
   `localhost:8000`, or the `Origin`, when present, is not
   `http://<its Host>`: 403, `Forbidden.`
2. [malformed] When the body is not JSON, or an input is missing or not
   of its type: 400, `Malformed request.`

## Show board

Call:
- `GET /cards`

Runs:
- /operations/show-board

Answers:
- [result] 200 with `cards`.

## Add card

Call:
- `POST /cards` with `{"title": "write tests"}`

Runs:
- /operations/add-card

Answers:
- [empty] 400, `Title is empty.`
- [accepted] 201 with `card`.

## Move card

Call:
- `PATCH /cards/<card>` with `{"direction": "up"}`

Runs:
- /operations/move-card

Answers:
- [missing] 404, `No card <card>.`
- [up] 200 with `card`.
- [down] 200 with `card`.
- [left] 200 with `card`.
- [right] 200 with `card`.
- [edge] 400, `Cannot move <direction>.`

## Delete card

Call:
- `DELETE /cards/<card>`

Runs:
- /operations/delete-card

Answers:
- [missing] 404, `No card <card>.`
- [removed] 204.
````

## `ui.md`

````markdown
# Kanban: ui

Part:
- /common/technical/page

## Page Board

Route:
- `/`

View:
1. [banner] Error banner; initially hidden.
2. [columns] The three columns, side by side, in the order of
   `column-order()`.
   1. [name] Its name: "To do" for `todo`, "Doing" for `doing`,
      "Done" for `done`.
   2. [title] In To do only: a text field, with the placeholder
      `New card`; initially empty.
   3. [cards] Its cards in the last ./show/result, by position.
      1. [card] A card: its title.
         1. [delete] Button "×".
3. [pad] Move pad, next to the card it is open on; initially hidden.
   1. [direction] Four arrows in a cross, a choice of a direction:
      "↑" for `up` above, "↓" for `down` below, "←" for `left` on
      the left, "→" for `right` on the right.
   2. [close] Button "Close".

Rules:
- [edge] An arrow is disabled when its move would be the case
  /operations/move-card/edge.

### show

On:
- arrival
- /api/add-card: accepted
- /api/delete-card: missing, removed
- /api/move-card: missing, up, down, left, right

Does:
- calls /api/show-board

Outcomes:
- [result]
  - ./cards show its cards

No answer:
- [unreachable]
  - ./banner shows "Server unreachable."

### title-change

On:
- change of ./title

Does:
- calls /api/add-card

Outcomes:
- [empty]
  - ./banner shows "Title is empty."
- [accepted]
  - ./title empty
  - ./banner hidden

No answer:
- [unreachable]
  - ./banner shows "Server unreachable."

### title-escape

On:
- escape on ./title

Does:
- ./title empty

### card-click

On:
- click on a ./card

Does:
- ./pad shown, open on the card, also when open on another

### delete-click

On:
- click on a ./delete

Does:
- calls /api/delete-card with `card` from the card of
  ./delete

Outcomes:
- [missing]
  - ./banner shows "This card no longer exists."
- [removed]
  - ./banner hidden
  - ./pad hidden, if open on that card

No answer:
- [unreachable]
  - ./banner shows "Server unreachable."

### direction-change

On:
- change of ./direction

Does:
- calls /api/move-card with `card` from the card ./pad is
  open on

Outcomes:
- [missing]
  - ./banner shows "This card no longer exists."
  - ./pad hidden
- [up], [down], [left], [right]
  - ./banner hidden
  - ./pad hidden
- [edge]
  - ./banner shows "Cannot move there."

No answer:
- [unreachable]
  - ./banner shows "Server unreachable."

### close-click

On:
- click on ./close

Does:
- ./pad hidden

### pad-escape

On:
- escape on ./pad

Does:
- ./pad hidden
````

## `scenarios.md`

````markdown
# Kanban: scenarios

## First card

Start:
- The board is empty, open in the user's browser.

Steps:
1. The user types "write tests" and presses Enter.
2. The card appears in To do, and the field is empty again.
3. They click the card, then "→", twice: the card is in Done.
4. They click the card: its Move pad has only "←" enabled.

## Clearing done work

Start:
- The board, open in the user's browser, holds "write tests" in Done.

Steps:
1. The user clicks "×" on it.
2. The board is empty.
3. They reload the page: the board is still empty.

## Prioritizing

Start:
- The board is open in the user's browser.
- To do holds "write tests", then "fix bug".

Steps:
1. The user clicks "fix bug", then "↑".
2. To do shows "fix bug", then "write tests".
3. They reload the page: the order is kept.

## Foreign page

Plays:
- /security/the-http-interface/foreign-page

Start:
- The board, open in the user's browser, holds only "write tests".
- A Foreign page is open in the same browser.

Steps:
1. The foreign page sends `POST /cards` with `{"title": "spam"}` as
   plain text.
2. It is refused, 403.
3. The user reloads the page: the board holds only "write tests".
````
