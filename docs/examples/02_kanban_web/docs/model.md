# Kanban: model

## State

Meaning:
- Everything the application stores.

Fields:
- `cards: set of /model/card`, all the cards.

Invariants:
- [contiguous] In each column, the positions of its cards run from 1
  to their number, each used once.

Definitions:
- [board-order] `board-order(cards: set of /model/card): list of /model/card`:
  `cards` by column, in the order of `column-order()`, then by
  position.

## Card

Meaning:
- Something the user has to do.

Entity:
- `title: string`, what to do.
- `column: /model/column`, the card's stage.
- `position: integer`, the card's place in its column, 1 at the top.

Invariants:
- [trimmed] Its `title` is not empty, with no whitespace at its start
  or end.

## Column

Meaning:
- A stage of work.

One of:
- `todo`
- `doing`
- `done`

Definitions:
- [column-order] `column-order(): list of /model/column`: `todo`,
  `doing`, then `done`.
