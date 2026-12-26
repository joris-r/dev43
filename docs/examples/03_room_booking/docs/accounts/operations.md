# Accounts: operations

Initial state:
- [empty] No user and no session.
- [new-visitor] A browser that keeps nothing for the software is a
  visitor with no `session`.

## Start session

Inputs:
- `visitor: /accounts/model/visitor`
- `user: /accounts/model/user`
- `now: /time/model/instant`

Cases:
- [started] Effect: a new session `<session>` of `user`, created at
  `now`, with a token no session has, and `visitor`'s `session` is
  `<session>`.

## Sign up

Inputs:
- `visitor: /accounts/model/visitor`
- `email: /accounts/model/email`
- `name: /accounts/model/name`
- `password: /accounts/model/password`
- `now: /time/model/instant`

Cases:
1. [outside] When not `office-email(email)`.
2. [taken] When a user has `email`.
3. [created] Otherwise:
   - Effect:
     - a new user `<user>`, with `email`, `name` and, as
       `password_hash`, any `<hash>` such that
       `matches(password, <hash>)`;
     - runs /accounts/operations/start-session with `visitor`,
       `<user>`, `now`.

## Log in

Inputs:
- `visitor: /accounts/model/visitor`
- `email: /accounts/model/email`
- `password: string`
- `now: /time/model/instant`

Definitions:
- [known] `known(email: /accounts/model/email, password: string, users: set of /accounts/model/user): boolean`:
  a user `<user>` of `users` has `email`, and
  `matches(password, <user>.password_hash)`.

Cases:
1. [rejected] When not `known(email, password, accounts.users)`.
2. [logged-in] Otherwise:
   - Effect: runs /accounts/operations/start-session with `visitor`,
     the user with `email`, `now`.

## Show account

Inputs:
- `visitor: /accounts/model/visitor`
- `now: /time/model/instant`

Cases:
1. [unauthenticated] When not `signed-in(visitor, now)`.
2. [shown] Otherwise:
   - Result:
     - `name: /accounts/model/name`, `visitor.session.user.name`;
     - `email: /accounts/model/email`, `visitor.session.user.email`.

## Log out

Inputs:
- `visitor: /accounts/model/visitor`
- `now: /time/model/instant`

Cases:
1. [unauthenticated] When not `signed-in(visitor, now)`.
2. [ended] Otherwise:
   - Effect:
     - `visitor.session` is deleted;
     - the `session` of every visitor that keeps it becomes `none`.

## Delete account

Inputs:
- `visitor: /accounts/model/visitor`
- `now: /time/model/instant`

Cases:
1. [unauthenticated] When not `signed-in(visitor, now)`.
2. [deleted] Otherwise:
   - Effect:
     - `visitor.session.user` and all their sessions are deleted;
     - the `session` of every visitor that keeps one of them becomes
       `none`.

## Clean up

Inputs:
- `now: /time/model/instant`

Cases:
- [cleaned] Effect:
  - every session `<session>` such that `expired(<session>, now)` is
    deleted;
  - the `session` of every visitor that keeps one of them becomes `none`.
