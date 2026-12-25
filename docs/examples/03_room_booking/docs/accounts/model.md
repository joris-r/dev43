# Accounts: model

## Accounts

Fields:
- `users: set of /accounts/model/user`, in the database.
- `sessions: set of /accounts/model/session`, in the database.
- `visitors: set of /accounts/model/visitor`, each kept by its own
  browser.

Invariants:
- [email] No two users have the same email.
- [token] No two sessions have the same token.

## User

Meaning:
- A member of the staff who books rooms.

Entity:
- `email: /accounts/model/email`
- `name: /accounts/model/name`
- `password_hash: string`, the Argon2id hash of their password.

## Email

Meaning:
- An email address.

Subset of:
- `string`

Invariants:
- [form] One `@`, at most 254 characters, trimmed, in lower case.

Definitions:
- [normal-email] `normal-email(text: string): string`: `text` trimmed
  and in lower case.
- [office-email] `office-email(email: /accounts/model/email): boolean`:
  `email` ends in `@example.org`.

## Name

Meaning:
- The name a user shows to others.

Subset of:
- `string`

Invariants:
- [form] 1 to 60 characters, trimmed.

Definitions:
- [normal-name] `normal-name(text: string): string`: `text` trimmed.

## Password

Meaning:
- A secret a user chooses. Not stored: a user holds its hash.

Subset of:
- `string`

Invariants:
- [length] 8 to 128 characters.

Definitions:
- [matches] `matches(password: string, hash: string): boolean`: `hash`
  is an Argon2id hash of `password`.

## Session

Meaning:
- A signed-in browser.

Entity:
- `token: string`, 64 hexadecimal characters from 32 random bytes;
  the secret the browser holds.
- `user: /accounts/model/user`
- `created_at: /time/model/instant`

Definitions:
- [expired] `expired(session: /accounts/model/session, t: /time/model/instant): boolean`:
  `t` is 7 days or more after `session.created_at`.

## Visitor

Meaning:
- A browser using the software.

Entity:
- `session: optional /accounts/model/session`, the session its
  browser keeps; absent while signed out, and once it is deleted.

Definitions:
- [signed-in] `signed-in(visitor: /accounts/model/visitor, t: /time/model/instant): boolean`:
  `visitor` has a `session`, and not `expired(visitor.session, t)`.
