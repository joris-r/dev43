# Accounts: operations

Default part:
- /common/technical/server

Initial state:
- [empty] No user and no session.
- [new-browser] A browser keeps no token.

## Sign up

Inputs:
- `email: /accounts/model/email`
- `name: /accounts/model/name`
- `password: /accounts/model/password`
- `now: /common/model/instant`

Cases:
1. [outside] When not `office-email(email)`.
2. [taken] When a user has `email`.
3. [created] Otherwise:
   - Effect:
     - a new user `<user>`, with `email`, `name` and, as
       `password_hash`, any `<hash>` such that
       `matches(password, <hash>)`;
     - a new session `<session>` of `<user>`, created at `now`, with a
       token no session has.
   - Result: `token: string`, `<session>.token`.

## Log in

Inputs:
- `email: /accounts/model/email`
- `password: string`
- `now: /common/model/instant`

Definitions:
- [known] `known(email: /accounts/model/email, password: string, users: set of /accounts/model/user): boolean`:
  a user `<user>` of `users` has `email`, and
  `matches(password, <user>.password_hash)`.

Cases:
1. [rejected] When not `known(email, password, accounts.users)`.
2. [logged-in] Otherwise:
   - Effect: a new session `<session>` of the user with `email`, created
     at `now`, with a token no session has.
   - Result: `token: string`, `<session>.token`.

## Show account

Inputs:
- `session: optional /accounts/model/session`
- `now: /common/model/instant`

Cases:
1. [unauthenticated] When not `signed-in(session, now)`.
2. [shown] Otherwise:
   - Result:
     - `name: /accounts/model/name`, `session.user.name`;
     - `email: /accounts/model/email`, `session.user.email`.

## Log out

Inputs:
- `session: optional /accounts/model/session`
- `now: /common/model/instant`

Cases:
1. [unauthenticated] When not `signed-in(session, now)`.
2. [ended] Otherwise:
   - Effect: `session` is deleted.

## Delete account

Inputs:
- `session: optional /accounts/model/session`
- `now: /common/model/instant`

Cases:
1. [unauthenticated] When not `signed-in(session, now)`.
2. [deleted] Otherwise:
   - Effect: `session.user` and all their sessions are deleted.

## Clean up

Inputs:
- `now: /common/model/instant`

Cases:
- [cleaned] Effect: every session `<session>` such that
  `expired(<session>, now)` is deleted.

## Keep token

Part:
- /common/technical/browser

Inputs:
- `token: string`

Cases:
- [kept] Effect: `kept-session.token` is `token`.

## Forget token

Part:
- /common/technical/browser

Cases:
- [forgotten] Effect: `kept-session.token` is none.
