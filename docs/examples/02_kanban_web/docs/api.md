# Kanban: api

Statements:
- JSON in and out; a card reads `{"id": 1, "title": "write tests",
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
