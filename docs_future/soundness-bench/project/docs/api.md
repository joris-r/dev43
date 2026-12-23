# Shed: api

Inputs:
- `caller`: the member whose token the header
  `Authorization: Bearer <token>` carries, or none.
- `today`: the date of the server's clock when the call arrives.

Statements:
- The HTTP calls answer in JSON; the commands run on the server.
- [malformed] A call with an input missing or not of its type: 422
  for an HTTP call, exit code 2 and its usage for a command; no
  operation runs.
- [error] An answer naming an error reads `{"error": "<error>"}`.

Answers:
- [anonymous] 401, error `signed-out`.

## Borrow

Call:
- `POST /tools/<tool>/borrow`

Runs:
- /operations/borrow

Answers:
- [unknown] 404, error `unknown`.
- [lent] 409, error `lent`.
- [limit] 409, error `limit`.
- [borrowed] 200 with `tool`: `{"name": "<name>", "due": "<due>"}`.

## Return

Call:
- `POST /tools/<tool>/return`

Runs:
- /operations/return

Answers:
- [unknown] 404, error `unknown`.
- [not-borrower] 403, error `not-yours`.
- [returned] 200 with `tool`: `{"name": "<name>"}`.

## Add tool

Call:
- `shed add-tool <name>`

Runs:
- /operations/add-tool

Answers:
- [unnamed] Exit code 1, `A tool needs a name.`
- [added] Exit code 0, the id of `tool`.

## Add member

Call:
- `shed add-member <name> <email>`

Runs:
- /members/operations/add-member

Answers:
- [unnamed] Exit code 1, `A member needs a name.`
- [taken] Exit code 1, `Email taken.`
- [added] Exit code 0, the token of `member`.

## Remove member

Call:
- `shed remove-member <email>`, `member` being the member with that
  email.

Runs:
- /members/operations/remove-member

Answers:
- [unknown] Exit code 1, `No such member.`
- [removed] Exit code 0, `Removed.`

## Remind

Trigger:
- [daily] Every day at 08:00.

Runs:
- /operations/remind

Answers:
- [listed] Exit code 0.
