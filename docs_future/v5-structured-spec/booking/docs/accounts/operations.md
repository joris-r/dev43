# Operations

## Initial state

- [empty] No user and no session.

## Sign up

Inputs:
- `email: /accounts/model/email`
- `name: /accounts/model/name`
- `password: /accounts/model/password`
- `now: /time/model/instant`

Cases:
1. [outside] When `email` is not an **office email**:
   - Change: skip.
   - Result: none.
2. [taken] When a user has `email`:
   - Change: skip.
   - Result: none.
3. [created] Otherwise:
   - Change:
     - a new user `<user>`, with `email`, `name` and the **hash** of `password`;
     - a new session `<session>` of `<user>`, created at `now`, with a
       token no session has.
   - Result: `token: string`, the token of `<session>`.

## Log in

Inputs:
- `email: /accounts/model/email`
- `password: string`
- `now: /time/model/instant`

Definitions:
- [known] **Known**: a user has `email`, and `password` **matches** their
  password hash.

Cases:
1. [rejected] When not **known**:
   - Change: skip.
   - Result: none.
2. [logged-in] Otherwise:
   - Change: a new session `<session>` of the user with `email`,
     created at `now`, with a token no session has.
   - Result: `token: string`, the token of `<session>`.

## Signed-in request

Inputs:
- `session: optional string`
- `now: /time/model/instant`

Definitions:
- [signed-in] **Signed in**: `session` is given, a session has that token,
  and it is not **expired** at `now`.
- [user] The **user**: the user of the session whose token is `session`.

Cases:
1. [unauthenticated] When not **signed in**:
   - Change: skip.
   - Result: none.
2. [other] Otherwise:
   - Change: free.
   - Result: free.

## Show account

Extends /accounts/operations/signed-in-request.

Inputs:
- `session: optional string`
- `now: /time/model/instant`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [shown] Otherwise:
   - Change: skip.
   - Result:
     - `name: /accounts/model/name`, the **user**'s name;
     - `email: /accounts/model/email`, the **user**'s email.

## Log out

Extends /accounts/operations/signed-in-request.

Inputs:
- `session: optional string`
- `now: /time/model/instant`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [ended] Otherwise:
   - Change: the session whose token is `session` is deleted.
   - Result: none.

## Delete account

Extends /accounts/operations/signed-in-request.

Inputs:
- `session: optional string`
- `now: /time/model/instant`

Cases:
1. [unauthenticated] /accounts/operations/signed-in-request/unauthenticated applies.
2. [deleted] Otherwise:
   - Change: the **user** and all their sessions are deleted.
   - Result: none.

## Clean up

Inputs:
- `now: /time/model/instant`

Cases:
1. [cleaned] Otherwise:
   - Change: every session **expired** at `now` is deleted.
   - Result: none.
