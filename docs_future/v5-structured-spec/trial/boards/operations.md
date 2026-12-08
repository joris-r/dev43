# Operations

## General

A board, column or card, alone, reads
`{"id": "01a15a40-c3bc-7392-9c37-5876fc850924", "title": "Roadmap"}`.

## Item request

Abstract.

Extends /accounts/operations/signed-in-request.

Inputs:
- `id: /boards/model/item`, of the kind the operation names.

Cases:
1. [unknown] `id` names no item of that kind: refused, 404,
   `Not Found`.
2. [owner] The item is in a board of another user, or is that board:
   refused as /boards/operations/item-request/unknown.
3. [open] Otherwise: as the operation extending it says.

## List boards

HTTP: `GET /api/boards`.

Extends /accounts/operations/signed-in-request.

Inputs: none.

Cases:
- [result] Answers 200 with the boards of the requesting user only, in
  an order left free.

## Add board

HTTP: `POST /api/boards`.

Extends /accounts/operations/signed-in-request.

Inputs: none.

Cases:
- [added] A new board is stored:
  - with an id nothing has;
  - with an empty title, without columns;
  - owned by the requesting user;

  answers 201 with it.

## Show board

HTTP: `GET /api/boards/<id>`.

Extends /boards/operations/item-request.

Inputs:
- `id`: the board.

Cases:
- [result] Answers 200 with the board, its columns in order, each with
  its cards in order:
  `{"id": "…", "title": "Roadmap", "columns": [{"id": "…", "title":
  "To do", "cards": [{"id": "…", "title": "Write the spec"}]}]}`.

## Add column

HTTP: `POST /api/boards/<id>/columns`.

Extends /boards/operations/item-request.

Inputs:
- `id`: the board.

Cases:
- [added] A new column is stored:
  - with an id nothing has;
  - with an empty title, without cards;
  - in the board, last;

  answers 201 with it.

## Add card

HTTP: `POST /api/columns/<id>/cards`.

Extends /boards/operations/item-request.

Inputs:
- `id`: the column.

Cases:
- [added] A new card is stored:
  - with an id nothing has;
  - with an empty title;
  - in the column, last;

  answers 201 with it.

## Rename

HTTP, by the kind of item, with `{"title": "Doing"}`:
- `PATCH /api/boards/<id>`;
- `PATCH /api/columns/<id>`;
- `PATCH /api/cards/<id>`.

Extends /boards/operations/item-request.

Inputs:
- `id`: the board, column or card, as the route says.
- `title: /boards/model/title`

Cases:
- [renamed] The item has that title; answers 200 with it.

## Delete

HTTP, by the kind of item:
- `DELETE /api/boards/<id>`;
- `DELETE /api/columns/<id>`;
- `DELETE /api/cards/<id>`.

Extends /boards/operations/item-request.

Inputs:
- `id`: the board, column or card, as the route says.

Cases:
- [deleted] The item is no longer stored; answers 204.

Then, after [deleted]:
- [cascade] With it are deleted:
  - for a board: its columns and their cards;
  - for a column: its cards.
- [renumbered] The items that came after it move up one position (not
  testable):
  - for a column: the columns of its board;
  - for a card: the cards of its column.

## Move column

HTTP: `POST /api/columns/<id>/move` with `{"position": 1}`.

Extends /boards/operations/item-request.

Inputs:
- `id`: the column.
- `position: /boards/model/position`

Definitions:
- [target] The target `<target>`, `<count>` being the number of
  columns of the board, the first that holds:
  1. `position` below 1: 1;
  2. `position` above `<count>`: `<count>`;
  3. `position`.

Cases:
- [moved] The column is moved:
  - it is at `<target>` in its board;
  - the other columns keep their relative order;
  - answers 204.

## Move card

HTTP: `POST /api/cards/<id>/move` with
`{"columnId": "01a15a40-c3bc-7392-9c37-587a01327a69", "position": 2}`.

Extends /boards/operations/item-request.

Inputs:
- `id`: the card.
- `columnId: /boards/model/column`, the column it goes to, in any board
  of the requesting user.
- `position: /boards/model/position`

Definitions:
- [target] The target `<target>`, `<count>` being the number of cards
  of the column of `columnId`, the moved card included, the first that
  holds:
  1. `position` below 1: 1;
  2. `position` above `<count>`: `<count>`;
  3. `position`.

Cases:
1. [unknown-column] `columnId` names no column: refused as
   /boards/operations/item-request/unknown.
2. [owner-column] That column is in a board of another user: refused as
   /boards/operations/item-request/unknown.
3. [moved] Otherwise:
   - the card is at `<target>` in that column;
   - the other cards of its former column, and of that column, keep
     their relative order;
   - answers 204.
