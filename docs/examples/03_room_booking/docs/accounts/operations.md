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
1. [outside] When `email` is not an **office email**.
2. [taken] When a user has `email`.
3. [created] Otherwise:
   - Effect:
     - a new user `<user>`, with `email`, `name` and the **hash** of
       `password`;
     - runs /accounts/operations/start-session with `visitor`,
       `<user>`, `now`.

## Log in

Inputs:
- `visitor: /accounts/model/visitor`
- `email: /accounts/model/email`
- `password: string`
- `now: /time/model/instant`

Definitions:
- [known] **Known**: a user has `email`, and `password` **matches**
  their password hash.

Cases:
1. [rejected] When not **known**.
2. [logged-in] Otherwise:
   - Effect: runs /accounts/operations/start-session with `visitor`,
     the user with `email`, `now`.

## Signed-in request

Inputs:
- `visitor: /accounts/model/visitor`
- `now: /time/model/instant`

Definitions:
- [signed-in] **Signed in**: `visitor` has a `session`, not
  **expired** at `now`.
- [user] The **user**: the user of `visitor`'s `session`.

Cases:
1. [unauthenticated] When not **signed in**.
2. [other] Otherwise:
   - Effect: free.
   - Result: free.

## Show account

Extends:
- /accounts/operations/signed-in-request

Inputs:
- `visitor: /accounts/model/visitor`
- `now: /time/model/instant`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [shown] Otherwise:
   - Result:
     - `name: /accounts/model/name`, the **user**'s name;
     - `email: /accounts/model/email`, the **user**'s email.

## Log out

Extends:
- /accounts/operations/signed-in-request

Inputs:
- `visitor: /accounts/model/visitor`
- `now: /time/model/instant`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [ended] Otherwise:
   - Effect: `visitor`'s `session` is deleted.

## Delete account

Extends:
- /accounts/operations/signed-in-request

Inputs:
- `visitor: /accounts/model/visitor`
- `now: /time/model/instant`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [deleted] Otherwise:
   - Effect: the **user** and all their sessions are deleted.

## Clean up

Inputs:
- `now: /time/model/instant`

Cases:
- [cleaned] Effect: every session **expired** at `now` is deleted.
