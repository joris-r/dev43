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
