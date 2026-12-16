# Model

## Accounts

- `users: set of /accounts/model/user`, in the database.
- `sessions: set of /accounts/model/session`, in the database.
- `visitors: set of /accounts/model/visitor`, each kept by its own
  browser.

Invariants:
- [email] No two users have the same email.
- [token] No two sessions have the same token.

## User

A member of the staff who books rooms.

Entity:
- `email: /accounts/model/email`
- `name: /accounts/model/name`
- `password_hash: string`, the Argon2id hash of their password.

## Email

An email address.

- A `string`.

Invariants:
- [form] One `@`, at most 254 characters, trimmed, in lower case.

Definitions:
- [normal] The **normal form** of a string: the string trimmed and in
  lower case.
- [office] An **office email**: one ending in `@example.org`.

## Name

The name a user shows to others.

- A `string`.

Invariants:
- [form] 1 to 60 characters, trimmed.

Definitions:
- [normal] The **normal form** of a string: the string trimmed.

## Password

A secret a user chooses. Not stored: a user holds its hash.

- A `string`.

Invariants:
- [length] 8 to 128 characters.

Definitions:
- [hash] The **hash** of a password: its Argon2id hash.
- [matches] A string **matches** a hash when the hash verifies it.

## Session

A signed-in browser.

Entity:
- `token: string`, 64 hexadecimal characters from 32 random bytes;
  the secret the browser holds.
- `user: /accounts/model/user`
- `created_at: /time/model/instant`

Definitions:
- [expired] A session is **expired** at an instant `t` when `t` is 7
  days or more after its `created_at`.

## Visitor

A browser using the software.

Entity:
- `session: optional /accounts/model/session`, the session its
  browser keeps; absent while signed out.
