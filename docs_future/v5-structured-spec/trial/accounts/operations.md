# Operations

## General

- [header] An `Authorization` header is ignored.

## Signed-in request

Abstract.

Inputs:
- `session: optional string`, the cookie `session`; its user is the
  requesting user.

Cases:
1. [first] An operation with body inputs, its body not JSON: refused as
   /operations/general/malformed.
2. [unauthenticated] The cookie missing, or naming no session: refused,
   401, `Unauthorized`.
3. [expired] The cookie naming an expired session: refused, 401,
   `Unauthorized` (not testable).
4. [malformed] /operations/general/malformed applies.
5. [open] Otherwise: as the operation extending it says.

## Log in

HTTP: `POST /api/login` with `{"name": "demo", "password": "demo-password"}`.

Public.

Inputs:
- `name: string`
- `password: string`

Cases:
1. [malformed] /operations/general/malformed applies.
2. [accepted] Name of a user and their password:
   - a new session is stored:
     - with a token no session has;
     - for that user;
     - expiring 7 days after the login;
   - answers 204, setting the cookie
     `session=<token>; Path=/api; HttpOnly; Secure; SameSite=Strict; Max-Age=604800`.
3. [rejected] Name of no user, or a wrong password: refused, 401,
   `Invalid name or password`, setting no cookie.

## Log out

HTTP: `POST /api/logout`.

Extends /accounts/operations/signed-in-request.

Inputs: none.

Cases:
- [ended] The session is deleted:
  - its token then gets
    /accounts/operations/signed-in-request/unauthenticated;
  - the user's other sessions are kept;
  - answers 204, setting the cookie
    `session=; Path=/api; HttpOnly; Secure; SameSite=Strict; Max-Age=0`.

## Show session

HTTP: `GET /api/session`.

Extends /accounts/operations/signed-in-request.

Inputs: none.

Cases:
- [result] Answers 200 with the name of the requesting user:
  `{"name": "demo"}`.
