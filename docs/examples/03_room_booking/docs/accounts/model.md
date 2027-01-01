# Accounts: model

## Accounts

Part:
- /common/technical/server

State:
- `users: set of /accounts/model/user`
- `sessions: set of /accounts/model/session`

Invariants:
- [email] No two users have the same email.
- [token] No two sessions have the same token.

## Kept session

What a browser keeps to stay signed in.

Part:
- /common/technical/browser

State:
- `token: optional string`, that of the session it was given, which may
  have ended since; none while signed out.

## User

A member of the staff who books rooms.

Entity:
- `email: /accounts/model/email`
- `name: /accounts/model/name`
- `password_hash: string`, the Argon2id hash of their password.

## Email

An email address.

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

The name a user shows to others.

Subset of:
- `string`

Invariants:
- [form] 1 to 60 characters, trimmed.

Definitions:
- [normal-name] `normal-name(text: string): string`: `text` trimmed.

## Password

A secret a user chooses. Not stored: a user holds its hash.

Subset of:
- `string`

Invariants:
- [length] 8 to 128 characters.

Definitions:
- [matches] `matches(password: string, hash: string): boolean`: `hash`
  is an Argon2id hash of `password`.

## Session

A signed-in browser.

Entity:
- `token: string`, 64 hexadecimal characters from 32 random bytes;
  the secret the browser holds.
- `user: /accounts/model/user`
- `created_at: /common/model/instant`

Definitions:
- [expired] `expired(session: /accounts/model/session, t: /common/model/instant): boolean`:
  `t` is 7 days or more after `session.created_at`.
- [signed-in] `signed-in(session: optional /accounts/model/session, t: /common/model/instant): boolean`:
  `session` is not none, and not `expired(session, t)`.
