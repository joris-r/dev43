# Form: a web application

The specification of a small kanban web application, in `docs/`. Match its form and level of detail, not its content. Its `_design/` holds one static HTML page per element of `ui.md` with a look of its own, with one frame per state and real content in every frame; the page mockup shows each component once. `_design/style.css` carries the look, its values as CSS variables at the top.

## `README.md`

````markdown
# Kanban: index

Documents:
- [overview.md](overview.md): what the app is for.
- [technical.md](technical.md): stack and architecture.
- [security.md](security.md): what is defended, from whom.
- [_design/](_design/): mockups of the look, checked by eye.
- [model.md](model.md): what is stored, sets the vocabulary.
- [operations.md](operations.md): what each action does to it, and
  its HTTP interface.
- [ui.md](ui.md): the page and its actions.
- [scenarios.md](scenarios.md): typical use.
````

## `overview.md`

````markdown
# Kanban: overview

Purpose:
- A kanban to-do board, as a local web application. A didactic
  project, for a single user on their own machine: cards move from To
  do to Done.

Non-goals:
- No accounts, sharing or remote access.
- No custom columns.
````

## `technical.md`

````markdown
# Kanban: technical

Stack:
- A local server and a single web page.
- Server: Python 3.12, Flask, SQLite.
- Page: plain HTML, CSS and JavaScript, served by the same server.

Test levels:
- HTTP: the operations, their results and the state.
- Browser: the display and the triggers.

Messages:
- Specified: each refusal states its message.

## Server

Statements:
- [!loopback] Listens on `127.0.0.1:8000`.
- Stores in `kanban.db`, in the working directory.

## Page

Statements:
- Updates without a reload.
````

## `security.md`

````markdown
# Kanban: security

Assets:
- The cards, which only the user reads and changes.

## The HTTP interface

Actors:
- A foreign page: a page of another site, open in the user's browser.
- A local program: any other program on the user's machine.

Threats:
- [foreign-page] A foreign page reads or changes the cards.
  - Mitigated: the server listens on the loopback alone, and refuses
    a foreign `Host` or `Origin`.
    - /technical/server/loopback
    - /operations/general/origin
- [local-request] A local program reads or changes the cards through
  the HTTP interface.
  - Accepted: every card, for any program the user runs.

## The database

Actors:
- A local program.

Threats:
- [local-db] A local program reads or changes `kanban.db`.
  - Accepted: every card, for any program the user runs.
````

## `model.md`

````markdown
# Kanban: model

## Column

Meaning:
- One of three fixed stages of work.

Values:
1. `todo`
2. `doing`
3. `done`

## Card

Meaning:
- Something the user has to do.

Fields:
- `id: integer`, identifies the card.
  - [unique] No two cards share it.
- `title: string`, what to do.
  - [trimmed] Not empty, with no whitespace at its start or end.
- `column: /model/column`, the card's stage.
- `position: integer`, the card's place in its column, 1 at the top.
  - [contiguous] In each column, the positions run from 1 to the
    number of cards in it, each used once.

## Board

Meaning:
- The state: everything the application stores.

Fields:
- `cards: set of /model/card`, all the cards.

Definitions:
- Board order: the cards by column, in column order, then by
  position.
````

## `operations.md`

````markdown
# Kanban: operations

Statements:
- The page runs every operation on the server. JSON in and out; a
  card reads `{"id": 1, "title": "write tests", "column": "todo",
  "position": 1}`.

All operations:
- [origin] A request whose `Host` is not `127.0.0.1:8000` or
  `localhost:8000`, or whose `Origin`, when present, is not
  `http://<its Host>`: refused, 403, `Forbidden.`
- [malformed] Any other request whose body is not JSON, or with an
  input missing or not of its type: refused, 400, `Malformed request.`
- [refused] A refused operation changes nothing and answers
  `{"error": "<message>"}`.

Shared rules:
- [missing] An `id` no card has: refused, 404, `No card <id>.`

Initial state:
- [empty] The board holds no card.

## Show board

HTTP:
- `GET /cards`

Cases:
- [result] Always: answers 200 with all cards, in board order.

## Add card

HTTP:
- `POST /cards` with `{"title": "write tests"}`

Inputs:
- `title: string`

Cases:
- [accepted] Title not empty once trimmed:
  - a new card is stored: an id no card has, the trimmed title, in
    `todo`, at the position after its last card;
  - answers 201 with the new card.
- [empty] Title empty once trimmed: refused, 400, `Title is empty.`

## Move card

Purpose:
- Records the progress or the priority of a card.

HTTP:
- `PATCH /cards/<id>` with `{"direction": "up"}`

Inputs:
- `id: integer`
- `direction: one of up, down, left, right`

Cases:
1. [missing] /operations/general/missing applies.
2. [up] `up`, card not at the top of its column: it swaps positions
   with the card above it.
3. [down] `down`, card not at the bottom of its column: it swaps
   positions with the card below it.
4. [left] `left`, card not in `todo`:
   - the card is in the previous column, at the position after its
     last card;
   - in the column it left, the cards below it move up one position.
5. [right] `right`, card not in `done`:
   - the card is in the next column, at the position after its last
     card;
   - in the column it left, the cards below it move up one position.
6. [edge] Otherwise: refused, 400, `Cannot move <direction>.`

Then:
- [answer] After no refusal: answers 200 with the card.

## Delete card

HTTP:
- `DELETE /cards/<id>`

Inputs:
- `id: integer`

Cases:
- [missing] /operations/general/missing applies.
- [removed] Known id:
  - the card is no longer stored;
  - in its column, the cards below it move up one position;
  - answers 204.
````

## `ui.md`

````markdown
# Kanban: UI

Statements:
- [current] The page shows the board as stored: it runs
  /operations/show-board when opened, and follows each operation it
  runs.

## Board page

Route:
- `/`

Mockup:
- `_design/board-page.html`

Reads:
- /operations/show-board

Shows:
1. [banner] The Error banner.
2. [columns] The three Columns, side by side, in column order.

## Error banner

Mockup:
- `_design/error-banner.html`

Shows:
- [hidden] Page opened, or an operation succeeds: hidden.
- [message] An operation is refused: its message.
- [unreachable] An operation gets no answer: `Server unreachable.`

## Column

Mockup:
- `_design/column.html`

Shows:
1. [name] Its name: "To do" for `todo`, "Doing" for `doing`, "Done"
   for `done`.
2. [add] The Add form, in To do only.
3. [cards] Its Cards, in board order.

## Add form

Mockup:
- `_design/add-form.html`

Shows:
- [field] A text field, empty when the page opens, with the
  placeholder `New card`.

Actions:
- [add] Enter, or focus leaving the field, with text in it: runs
  /operations/add-card with the text as title.
  - [emptied] Accepted: the field is empty.
- [cancel] Esc in the field: the field is empty; nothing runs.

## Card

Mockup:
- `_design/card.html`

Shows:
1. [title] Its title.
2. [delete] A "×" button.

Actions:
- [delete-click] "×" clicked: runs /operations/delete-card with its
  id, without confirmation.
- [pad] Clicked elsewhere: opens the Move pad on it.

## Move pad

Mockup:
- `_design/move-pad.html`

Shows:
- [closed] Page opened: hidden.
- [open] Opened on a card, also when open on another: next to that
  card, four arrows in a cross, "↑" above, "↓" below, "←" left, "→"
  right; an arrow is disabled when its move would be refused.
- [dismissed] An arrow clicked, Esc, its card deleted, or a click
  outside the pad and the cards: hidden.

Actions:
- [move] An arrow clicked: runs /operations/move-card with the card's
  id and the arrow's direction: `up` for "↑", `down` for "↓", `left`
  for "←", `right` for "→".
````

## `scenarios.md`

````markdown
# Kanban: scenarios

## First card

Start:
- The board is empty.

Steps:
1. The user types "write tests" and presses Enter.
2. The card appears in To do, and the field is empty again.
3. They click the card, then "→", twice: the card is in Done.
4. They click the card: its Move pad has only "←" enabled.

## Clearing done work

Start:
- The board holds "write tests" in Done.

Steps:
1. The user clicks "×" on it.
2. The board is empty.
3. They reload the page: the board is still empty.

## Prioritizing

Start:
- To do holds "write tests", then "fix bug".

Steps:
1. The user clicks "fix bug", then "↑".
2. To do shows "fix bug", then "write tests".
3. They reload the page: the order is kept.

## Foreign page

Threat:
- /security/the-http-interface/foreign-page

Start:
- The board holds "write tests" in To do.
- A foreign page is open in the user's browser.

Steps:
1. The foreign page sends `POST /cards` with `{"title": "spam"}` as
   plain text.
2. It is refused, 403.
3. The user reloads the page: the board holds only "write tests".
````
