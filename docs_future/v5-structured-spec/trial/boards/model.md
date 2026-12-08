# Model

## Title

The name of a board, column or card: a string.

- [length] 0 to 100 characters.

## Position

A place in an order, as given to a move: an integer.

- [integer] A value denoting an integer: `1.5`, `true` and `null` do
  not.

## Item

A board, column or card.

## Board

- `id: /model/id`.
- `title: /boards/model/title`.
- `user: /accounts/model/user`, its owner.

## Column

- `id: /model/id`.
- `title: /boards/model/title`.
- `board: /boards/model/board`.
- `position: integer`, its place in its board, 1 first.
  - [contiguous] In each board, positions run from 1 to the number of
    its columns.

## Card

- `id: /model/id`.
- `title: /boards/model/title`.
- `column: /boards/model/column`.
- `position: integer`, its place in its column, 1 first.
  - [contiguous] In each column, positions run from 1 to the number of
    its cards.
