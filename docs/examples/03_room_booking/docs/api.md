# API

## General

The pages call the server: JSON in answer. The admin runs commands
on the server as `booking <command>`: messages to standard output,
errors to standard error.

- `visitor`: the visitor of the browser, its session the one whose
  token its cookie `session` holds.
- `now`: the server's clock when the call arrives.
- [cookie] The cookie `session` holds the token of the visitor's
  session, or is cleared when it has none; `HttpOnly`, `Secure`,
  `SameSite=Lax`, for 7 days.
- [normal] An input is put in the **normal form** of its type, when it
  has one, before its type is checked.
- [malformed] A call with an input missing or not of its type: 422,
  error `invalid-<input>`, the first such input in the order of the
  operation's inputs; no operation runs.
- [usage] A command with an argument missing or not of its type
  prints its usage, exit code 2; no operation runs.
- [error] An answer naming an error reads `{"error": "<error>"}`.
- [unauthenticated] 401, error `signed-out`.
- [instant] An instant reads `YYYY-MM-DDTHH:MM`, in Europe/Paris.

## Sign up

`POST /api/signup` with `{"email": "ana@example.org", "name": "Ana",
"password": "correct horse"}` runs /accounts/operations/sign-up.

- [outside] 422, error `outside`.
- [taken] 409, error `taken`.
- [created] 201.

## Log in

`POST /api/login` with `{"email": "ana@example.org", "password":
"correct horse"}` runs /accounts/operations/log-in.

- [rejected] 401, error `rejected`.
- [logged-in] 204.

## Show account

`GET /api/account` runs /accounts/operations/show-account.

- [shown] 200 with `{"name": "<name>", "email": "<email>"}`.

## Log out

`POST /api/logout` runs /accounts/operations/log-out.

- [ended] 204.

## Delete account

`DELETE /api/account` runs /accounts/operations/delete-account.

- [deleted] 204.

## Show day

`GET /api/days/<date>` runs /bookings/operations/show-day.

- [day] 200 with `{"rooms": [{"id": "<id>", "name": "<name>",
  "capacity": <capacity>}], "own": [{"id": "<id>", "room": "<id>",
  "start": "<start>", "end": "<end>", "title": "<title>"}], "busy":
  [{"room": "<id>", "start": "<start>", "end": "<end>"}]}`, one object
  per item of `rooms`, `own` and `busy`, in their order.

## Book

`POST /api/bookings` with `{"room": "<id>", "start":
"2026-12-16T10:00", "end": "2026-12-16T11:00", "title": "Team sync"}`
runs /bookings/operations/book.

- [unknown-room] 404, error `unknown-room`.
- [invalid] 422, error `invalid-slot`.
- [past] 409, error `past`.
- [taken] 409, error `taken`.
- [booked] 201 with `{"id": "<id>"}`, the id of `booking`.

## Cancel

`DELETE /api/bookings/<booking>` runs /bookings/operations/cancel.

- [unknown] 404, error `unknown`.
- [not-owner] 404, error `unknown`.
- [started] 409, error `started`.
- [cancelled] 204.

## Add room

`booking add-room <name> <capacity>` runs
/bookings/operations/add-room.

- [duplicate] Prints `A room named <name> exists.`, `<name>` being the
  name given; exit code 1.
- [added] Prints `Added <name>.`; exit code 0.

## Clean up

[nightly] Every day at 03:00 Europe/Paris, by a systemd timer. Runs
/bookings/operations/clean-up.

- [cleaned] Exit code 0.
