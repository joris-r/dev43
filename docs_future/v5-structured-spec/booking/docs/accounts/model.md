# Model

## Accounts

The state of the domain.

- `users: set of /accounts/model/user`
  - [user-id] No two users have the same id.
  - [email] No two users have the same email.
- `sessions: set of /accounts/model/session`
  - [token] No two sessions have the same token.
  - [owner] The user of each session is in `users`.

## User

A member of the staff who books rooms.

- `id: integer`
- `email: /accounts/model/email`
- `name: /accounts/model/name`
- `password: /accounts/model/password`

## Email

An email address.

- [input] Given as input: one `@`, at most 254 characters; stored
  trimmed and in lower case.

Definitions:
- [office] An office email: one ending in `@example.org`.

## Name

The name a user shows to others.

- [input] Given as input: 1 to 60 characters once trimmed; stored
  trimmed.

## Password

- [input] Given as input: 8 to 128 characters; stored as an Argon2id
  hash.

Definitions:
- [matches] A password matches a string when its hash verifies it.

## Session

A signed-in browser.

- `token: string`, 64 hexadecimal characters from 32 random bytes; the
  secret the browser holds.
- `user: /accounts/model/user`
- `created_at: /model/instant`

Definitions:
- [expired] A session is expired at an instant `t` when `t` is 7 days
  or more after its `created_at`.
