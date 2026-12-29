# Room booking: api-http

Part:
- /common/technical/server

Default inputs:
- `session`: the one whose token is in the cookie `session`; none
  otherwise.
- `now`: the server's clock when the call arrives.

Format:
- The pages call the server: JSON in answer.
- [cookie] An answer that gives a `token` sets the cookie `session` to it,
  `HttpOnly`, `Secure`, `SameSite=Lax`, for 7 days, and its body does not
  hold it. Those of /api-http/log-out/ended and
  /api-http/delete-account/deleted clear it.
- [normal] An input goes through the definition `normal-<type>` of its
  type, `<type>` the name of the type, when it has one, before its
  type is checked.
- [error] An answer naming an error reads `{"error": "<error>"}`.
- [instant] An instant reads `YYYY-MM-DDTHH:MM`, in Europe/Paris.

Invalid:
- [malformed] When a request has an input missing or not of its type:
  422, error `invalid-<input>`, the first such input in the order of the
  operation's inputs.

Default answers:
- [unauthenticated] 401, error `signed-out`.

## Sign up

Call:
- `POST /api/signup` with `{"email": "ana@example.org", "name": "Ana",
  "password": "correct horse"}`

Runs:
- /accounts/operations/sign-up

Answers:
- [outside] 422, error `outside`.
- [taken] 409, error `taken`.
- [created] 201.

## Log in

Call:
- `POST /api/login` with `{"email": "ana@example.org", "password":
  "correct horse"}`

Runs:
- /accounts/operations/log-in

Answers:
- [rejected] 401, error `rejected`.
- [logged-in] 204.

## Show account

Call:
- `GET /api/account`

Runs:
- /accounts/operations/show-account

Answers:
- [shown] 200 with `{"name": "<name>", "email": "<email>"}`.

## Log out

Call:
- `POST /api/logout`

Runs:
- /accounts/operations/log-out

Answers:
- [ended] 204.

## Delete account

Call:
- `DELETE /api/account`

Runs:
- /accounts/operations/delete-account

Answers:
- [deleted] 204.

## Show day

Call:
- `GET /api/days/<date>`

Runs:
- /bookings/operations/show-day

Answers:
- [day] 200 with `{"rooms": [{"id": "<id>", "name": "<name>",
  "capacity": <capacity>}], "own": [{"id": "<id>", "room": "<id>",
  "start": "<start>", "end": "<end>", "title": "<title>",
  "email_failed": <email_failed>}], "busy": [{"room": "<id>",
  "start": "<start>", "end": "<end>"}]}`, one object per item of
  `rooms`, `own` and `busy`, in their order.

## Book

Call:
- `POST /api/bookings` with `{"room": "<id>", "start":
  "2026-12-16T10:00", "end": "2026-12-16T11:00", "title": "Team
  sync"}`

Runs:
- /bookings/operations/book

Answers:
- [unknown-room] 404, error `unknown-room`.
- [invalid] 422, error `invalid-slot`.
- [held] 201 with `{"id": "<id>"}`, the id of `booking`.
- [past] 409, error `past`.
- [taken] 409, error `taken`.
- [booked] 201 with `{"id": "<id>"}`, the id of `booking`.

## Cancel

Call:
- `DELETE /api/bookings/<booking>`

Runs:
- /bookings/operations/cancel

Answers:
- [unknown] 404, error `unknown`.
- [not-owner] 404, error `unknown`.
- [started] 409, error `started`.
- [cancelled] 204.
