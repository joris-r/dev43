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
- [order] The **board order**: the cards by column, in **column
  order**, then by position.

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
- [order] The **column order**: `todo`, `doing`, then `done`.
