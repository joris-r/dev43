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
