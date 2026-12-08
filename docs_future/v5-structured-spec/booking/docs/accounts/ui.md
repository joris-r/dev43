# UI

## General

- [session] An operation run from a page takes the browser's cookie
  `session` as `session`, absent if none, and the clock as `now`.
- [cookie] The cookie `session` is `HttpOnly`, `Secure`,
  `SameSite=Lax`, and lasts 7 days.
- [unauthenticated] On any page, for an action or on arrival: to Log
  in, entering, returning afterwards to the page left.

## Log in

At `/login`.

States:
1. [entering] No message.
2. [rejected] The message shown.

Shows, top to bottom:
1. [email] An email field.
2. [password] A password field.
3. [message] "Wrong email or password.", in rejected.
4. [buttons] "Log in", and a "Sign up" link.

Transitions:
- [check] In any state, "Log in" with the email field not an email:
  to rejected.
- [submit] In any state, "Log in" with an email: runs
  /accounts/operations/log-in with the fields, by its case:
  - [submit:rejected] To rejected, the password field emptied.
  - [submit:logged-in] The browser keeps `token` as its cookie
    `session`; to the page left, or else to Day, viewing.
- [signup] In any state, "Sign up": to Sign up, entering.

## Sign up

At `/signup`.

States:
1. [entering] No message.
2. [invalid] Some field is not of its type.
3. [outside] The office message shown.
4. [taken] The taken message shown.

Shows, top to bottom:
1. [fields] Email, name and password fields; in invalid, each field
   not of its type marked with what its type accepts.
2. [message] By state:
   - in outside, "Use your @example.org address.";
   - in taken, "This email already has an account. Log in instead.",
     with a "Log in" link.
3. [button] "Sign up".

Transitions:
- [check] In any state, "Sign up" with a field not of its type: to
  invalid.
- [submit] In any state, "Sign up" with every field of its type: runs
  /accounts/operations/sign-up with the fields, by its case:
  - [submit:outside] To outside.
  - [submit:taken] To taken.
  - [submit:created] The browser keeps `token` as its cookie
    `session`; to Day, viewing.
- [login] In taken, "Log in": to Log in, entering.

## Account

At `/account`.

States:
1. [viewing] No dialog open.
2. [confirming] The deletion dialog open.

Shows, top to bottom:
1. [identity] The user's name and email.
2. [buttons] "Log out", "Delete account".
3. [dialog] "Delete your account? This cannot be undone.", with
   "Delete" and "Keep", in confirming.

Transitions:
- [load] On arrival: runs /accounts/operations/show-account, by its
  case:
  - [load:shown] To viewing, showing `name` and `email`.
- [logout] In viewing, "Log out": runs /accounts/operations/log-out,
  by its case:
  - [logout:ended] The browser drops its cookie `session`; to Log in,
    entering.
- [ask] In viewing, "Delete account": to confirming.
- [keep] In confirming, "Keep": to viewing.
- [delete] In confirming, "Delete": runs
  /accounts/operations/delete-account, by its case:
  - [delete:deleted] The browser drops its cookie `session`; to Sign
    up, entering.
