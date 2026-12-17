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
